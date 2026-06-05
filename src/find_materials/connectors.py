from __future__ import annotations

import asyncio
import json
import logging
from datetime import UTC, datetime

log = logging.getLogger(__name__)

from find_materials.http_client import FetchResult, HttpClient
from find_materials.models import Product, Store, StockStatus
from find_materials.parsers import parse_contact_page, parse_listing
from find_materials.stores import load_stores

_HTML_MAX_PAGES = 50  # safety cap per seed URL


class ScraperOrchestrator:
    def __init__(self, stores: list[Store] | None = None, http_client: HttpClient | None = None):
        self.stores = stores or load_stores()
        self.http_client = http_client or HttpClient()

    async def scrape_store(self, store_id: str) -> tuple[list[Product], list[str]]:
        store = self._get_store(store_id)
        if not store.enabled:
            return [], [f"{store.id} is disabled"]
        if store.platform == "vtex":
            return await self._scrape_vtex(store)
        return await self._scrape_html(store)

    async def scrape_all(self) -> dict[str, tuple[list[Product], list[str]]]:
        result: dict[str, tuple[list[Product], list[str]]] = {}
        for store in self.stores:
            if store.enabled:
                result[store.id] = await self.scrape_store(store.id)
        return result

    def _get_store(self, store_id: str) -> Store:
        for store in self.stores:
            if store.id == store_id:
                return store
        raise KeyError(f"Unknown store_id: {store_id}")

    # ------------------------------------------------------------------ VTEX
    async def _scrape_vtex(self, store: Store) -> tuple[list[Product], list[str]]:
        products: list[Product] = []
        warnings: list[str] = []
        from_idx = 0
        page_size = 50
        base = store.base_url.rstrip("/")

        while True:
            url = (
                f"{base}/api/catalog_system/pub/products/search"
                f"?_from={from_idx}&_to={from_idx + page_size - 1}"
            )
            result = await self.http_client.fetch_text(url)
            if result.error:
                warnings.append(f"{store.id} VTEX API error: {result.error}")
                break
            if result.status_code and result.status_code not in {200, 206}:
                warnings.append(f"{store.id} VTEX API returned {result.status_code} for {url}")
                break
            try:
                items = json.loads(result.text)
            except Exception as exc:
                warnings.append(f"{store.id} VTEX API invalid JSON: {exc}")
                break
            if not isinstance(items, list) or not items:
                break
            for raw in items:
                product = _vtex_product_from_api(raw, store.id, store.base_url)
                if product:
                    products.append(product)
            from_idx += page_size
            if len(items) < page_size:
                break
            await asyncio.sleep(0.3)

        if not products and not warnings:
            warnings.append(f"{store.id} VTEX API returned no products")
        return products, warnings

    # ------------------------------------------------------------------ HTML (all other platforms)
    async def _scrape_html(self, store: Store) -> tuple[list[Product], list[str]]:
        products: list[Product] = []
        warnings: list[str] = []
        seed_urls = store.seed_urls or [store.base_url]

        for seed_idx, seed_url in enumerate(seed_urls, 1):
            log.info("[%s] seed %d/%d: %s", store.id, seed_idx, len(seed_urls), seed_url)
            page = 1
            while page <= _HTML_MAX_PAGES:
                url = _page_url(store.platform, seed_url, page)
                result = await self.http_client.fetch_text(url)
                warning = _diagnose_fetch(store, url, result)
                if warning:
                    log.warning("[%s] %s", store.id, warning)
                    warnings.append(warning)
                    break

                # Pagination exhausted: server redirected away from the category URL
                if page > 1 and not result.final_url.rstrip("/").startswith(seed_url.rstrip("/")):
                    log.info("[%s] page %d redirected away (%s) — stopping", store.id, page, result.final_url)
                    break

                if store.scrape_mode == "quote_only":
                    parsed = parse_contact_page(result.text, store.id, result.final_url)
                    products.extend(_dedupe_products(parsed, products))
                    break

                parsed = parse_listing(result.text, store.id, result.final_url, store.base_url)
                if not parsed and _has_quote_signal(result.text):
                    parsed = parse_contact_page(result.text, store.id, result.final_url)
                    products.extend(_dedupe_products(parsed, products))
                    break

                new_products = _dedupe_products(parsed, products)
                log.info("[%s] page %d → %d new products (total: %d)", store.id, page, len(new_products), len(products) + len(new_products))
                if not new_products:
                    break  # no new products = end of pagination or empty page
                products.extend(new_products)
                page += 1
                if page <= _HTML_MAX_PAGES:
                    await asyncio.sleep(0.3)

        if not products and not warnings:
            warnings.append(f"{store.id} returned no products from configured seeds")
        log.info("[%s] scrape complete: %d products, %d warnings", store.id, len(products), len(warnings))
        return products, warnings


# ------------------------------------------------------------------ VTEX product mapping

def _vtex_product_from_api(raw: dict, store_id: str, base_url: str) -> Product | None:
    name = raw.get("productName") or raw.get("productTitle")
    if not name:
        return None

    product_id = str(raw.get("productId", "")) or None
    brand = raw.get("brand") or None
    categories: list[str] = raw.get("categories", [])
    category = categories[0].strip("/").split("/")[-1] if categories else None
    link_text = raw.get("linkText", "")
    source_url = f"{base_url.rstrip('/')}/{link_text}/p" if link_text else base_url

    items: list[dict] = raw.get("items", [])
    sku: str | None = None
    price: float | None = None
    stock_status: StockStatus = "unknown"
    stock_quantity: int | None = None

    image_url: str | None = None
    if items:
        item = items[0]
        ref_ids: list[dict] = item.get("referenceId", [])
        sku = ref_ids[0].get("Value") if ref_ids else item.get("itemId")

        images: list[dict] = item.get("images", [])
        if images:
            image_url = images[0].get("imageUrl") or None

        sellers: list[dict] = item.get("sellers", [])
        if sellers:
            offer: dict = sellers[0].get("commertialOffer", {})
            raw_price = offer.get("Price") or offer.get("ListPrice")
            if raw_price and float(raw_price) > 0:
                price = float(raw_price)
            quantity = offer.get("AvailableQuantity")
            is_available = offer.get("IsAvailable")
            if isinstance(quantity, (int, float)):
                stock_quantity = int(quantity)
            if is_available is True:
                stock_status = "in_stock"
            elif is_available is False or (stock_quantity is not None and stock_quantity == 0):
                stock_status = "out_of_stock"

    return Product(
        store_id=store_id,
        external_id=product_id,
        name=name,
        sku=sku or None,
        brand=brand,
        category=category,
        price=price,
        stock_status=stock_status,
        stock_quantity=stock_quantity,
        image_url=image_url,
        source_url=source_url,
        scraped_at=datetime.now(UTC),
    )


# ------------------------------------------------------------------ Helpers

def _page_url(platform: str, seed_url: str, page: int) -> str:
    """Build the URL for a given page number (1-indexed)."""
    if platform == "odoo":
        base = seed_url.split("?")[0].rstrip("/")
        if page == 1:
            return f"{base}?ppg=96"
        return f"{base}?ppg=96&page={page}"
    if page == 1:
        return seed_url
    if platform == "prestashop":
        base = seed_url.split("?")[0]
        return f"{base}?page={page}"
    if platform == "woocommerce":
        return f"{seed_url.rstrip('/')}/page/{page}/"
    if platform == "tiendanube":
        sep = "&" if "?" in seed_url else "?"
        return f"{seed_url}{sep}page={page}"
    return seed_url  # wordpress / unknown: no pagination


def _diagnose_fetch(store: Store, url: str, result: FetchResult) -> str | None:
    if result.blocked:
        return f"{store.id} returned blocked response {result.status_code} for {url}"
    if result.error:
        return f"{store.id} fetch failed for {url}: {result.error}"
    if result.status_code and result.status_code >= 400:
        return f"{store.id} returned HTTP {result.status_code} for {url}"
    return None


def _has_quote_signal(html: str) -> bool:
    text = html.lower()
    return any(marker in text for marker in ["whatsapp", "contactanos", "cotiz", "presupuesto"])


def _dedupe_products(parsed: list[Product], existing: list[Product]) -> list[Product]:
    seen = {(product.store_id, product.source_url, product.name) for product in existing}
    unique: list[Product] = []
    for product in parsed:
        key = (product.store_id, product.source_url, product.name)
        if key not in seen:
            unique.append(product)
            seen.add(key)
    return unique
