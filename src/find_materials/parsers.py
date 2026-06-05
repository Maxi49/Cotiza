from __future__ import annotations

import json
import re
from datetime import UTC, datetime
from urllib.parse import urljoin

from bs4 import BeautifulSoup, Tag

from find_materials.models import Product, StockStatus

PRICE_RE = re.compile(r"\$\s*(\d{1,3}(?:\.\d{3})*(?:,\d+)?|\d+(?:,\d+)?)")
SKU_RE = re.compile(r"\b(?:cod(?:igo)?|sku|referencia|ref\.)\s*:?\s*([A-Z0-9][A-Z0-9._/-]*)", re.I)
QUOTE_RE = re.compile(r"\b(contactanos|consult[aaáeé]|cotiz|whatsapp|presupuesto|asesor)\b", re.I)


def normalize_price(value: str | None) -> float | None:
    if not value:
        return None
    match = PRICE_RE.search(value.replace("\xa0", " "))
    if not match:
        return None
    normalized = match.group(1).replace(".", "").replace(",", ".")
    try:
        return float(normalized)
    except ValueError:
        return None


def normalize_sku(value: str | None) -> str | None:
    if not value:
        return None
    text = " ".join(value.split())
    match = SKU_RE.search(text)
    if match:
        return match.group(1).strip(" .:-")
    return text.strip(" .:-") or None


def normalize_stock(value: str | None) -> StockStatus:
    if not value:
        return "unknown"
    text = " ".join(value.lower().split())
    if "sin stock" in text or "agotado" in text or "no disponible" in text or "out of stock" in text:
        return "out_of_stock"
    if "en stock" in text or "disponible" in text or "in stock" in text or ("unidad" in text and "inmediata" in text):
        return "in_stock"
    if QUOTE_RE.search(text):
        return "quote_only"
    return "unknown"


def parse_listing(html: str, store_id: str, source_url: str, base_url: str) -> list[Product]:
    soup = BeautifulSoup(html, "html.parser")
    candidates = _find_product_candidates(soup)
    products: list[Product] = []

    for candidate in candidates:
        product = _parse_candidate(candidate, store_id, source_url, base_url)
        if product and not _is_duplicate(products, product):
            products.append(product)

    if products:
        return products

    fallback = _parse_candidate(soup, store_id, source_url, base_url)
    return [fallback] if fallback else []


def parse_contact_page(html: str, store_id: str, source_url: str) -> list[Product]:
    soup = BeautifulSoup(html, "html.parser")
    title = soup.find("h1") or soup.find("title")
    name = _clean_text(title.get_text(" ", strip=True) if title else store_id.replace("_", " ").title())
    return [
        Product(
            store_id=store_id,
            external_id=source_url,
            name=name,
            stock_status="quote_only",
            source_url=source_url,
            scraped_at=datetime.now(UTC),
        )
    ]


def _find_product_candidates(soup: BeautifulSoup) -> list[Tag]:
    # Specific platform selectors - tried first.  If any match, broad fallbacks are skipped.
    specific_selectors = [
        "article.product-miniature",              # PrestaShop
        ".oe_product",                             # Odoo
        ".js-item-product",                        # Tiendanube
        "li.product",                              # WooCommerce standard template
        "div.type-product",                        # WooCommerce (all themes)
        ".vtex-product-summary-2-x-container",     # VTEX HTML fallback
        "[data-product-id]",                       # Tiendanube / VTEX inline data
        "[data-sku]",                              # generic
    ]
    fallback_selectors = [
        ".product-item",
        ".product",
    ]

    found: list[Tag] = []
    for selector in specific_selectors:
        for tag in soup.select(selector):
            if isinstance(tag, Tag) and tag not in found:
                found.append(tag)

    if not found:
        for selector in fallback_selectors:
            for tag in soup.select(selector):
                if isinstance(tag, Tag) and tag not in found:
                    found.append(tag)

    return found


def _parse_candidate(candidate: Tag | BeautifulSoup, store_id: str, source_url: str, base_url: str) -> Product | None:
    text = _clean_text(candidate.get_text(" ", strip=True))
    name = _extract_name(candidate)
    variant = _extract_variant(candidate)
    price = _variant_price(variant) if variant else _extract_price(candidate, text)
    sku = _variant_sku(variant) if variant else _extract_sku(candidate, text)
    stock = _variant_stock_status(variant) if variant else (
        _stock_from_element_class(candidate) or normalize_stock(text)
    )
    _vqty = _variant_stock_quantity(variant)
    stock_quantity = _vqty if _vqty is not None else _extract_stock_quantity_from_text(candidate)
    currency = _extract_currency(candidate, text)
    link = _extract_link(candidate, source_url, base_url)
    product_link = _looks_like_product_link(link, source_url)
    image_url = _variant_image_url(variant) if variant else _extract_image(candidate, base_url)

    if not product_link and price is None:
        return None
    if not name:
        return None

    return Product(
        store_id=store_id,
        external_id=_extract_external_id(candidate) or link,
        name=name,
        sku=sku,
        price=price,
        currency=currency,
        stock_status=stock,
        stock_quantity=stock_quantity,
        image_url=image_url,
        source_url=link,
        scraped_at=datetime.now(UTC),
    )


def _extract_name(candidate: Tag | BeautifulSoup) -> str | None:
    selectors = [
        ".product-title",                           # PrestaShop
        ".woocommerce-loop-product__title",          # WooCommerce standard
        "h3.wd-entities-title",                     # WooCommerce WoodMart theme
        ".o_wsale_products_item_title",              # Odoo
        ".js-item-name",                             # Tiendanube
        ".product-item-name",                        # Tiendanube alt
        ".product-name",                             # generic
        ".vtex-product-summary-2-x-productBrand",   # VTEX
        "h1",
        "h2",
        "h3",
        "a",
    ]
    for selector in selectors:
        tag = candidate.select_one(selector) if hasattr(candidate, "select_one") else None
        if tag:
            text = _clean_text(tag.get_text(" ", strip=True))
            if text and "$" not in text:
                return text
    return None


def _extract_price(candidate: Tag | BeautifulSoup, text: str) -> float | None:
    for selector in [".price", ".regular-price", ".product-price", "[class*=price]", "[class*=Price]"]:
        tag = candidate.select_one(selector) if hasattr(candidate, "select_one") else None
        if tag:
            price = normalize_price(tag.get_text(" ", strip=True))
            if price is not None and price > 0:
                return price
    return normalize_price(text)


def _extract_sku(candidate: Tag | BeautifulSoup, text: str) -> str | None:
    if isinstance(candidate, Tag):
        # Direct data attributes (Tiendanube, generic)
        for attr in ["data-sku", "data-product-id"]:
            if candidate.get(attr):
                return normalize_sku(str(candidate[attr]))

        # PrestaShop: .product-reference contains the reference code directly
        ref_el = candidate.select_one(".product-reference")
        if ref_el:
            ref_text = _clean_text(ref_el.get_text(" ", strip=True))
            for prefix in ("Referencia:", "Reference:", "Ref:", "REF:", "Referencia ", "Reference "):
                if ref_text.startswith(prefix):
                    ref_text = ref_text[len(prefix):].strip()
            if ref_text and not ref_text.startswith("http"):
                return normalize_sku(ref_text) or ref_text

        # Odoo: .sku_product text is "SKU XXXXX"
        sku_el = candidate.select_one(".sku_product")
        if sku_el:
            sku_text = _clean_text(sku_el.get_text(" ", strip=True))
            for prefix in ("SKU ", "Sku ", "sku "):
                if sku_text.startswith(prefix):
                    sku_text = sku_text[len(prefix):]
            if sku_text:
                return sku_text

        # Odoo manufacturer part number (.mpn inside .product_meta_item)
        mpn_el = candidate.select_one(".product_meta_item.mpn")
        if mpn_el:
            mpn = _clean_text(mpn_el.get_text(" ", strip=True))
            if mpn:
                return mpn

    return normalize_sku(text) if SKU_RE.search(text) else None


def _extract_external_id(candidate: Tag | BeautifulSoup) -> str | None:
    if isinstance(candidate, Tag):
        for attr in ["data-product-id", "data-id-product", "data-component-value", "data-sku", "data-id"]:
            if candidate.get(attr):
                return str(candidate[attr])
    return None


def _extract_variant(candidate: Tag | BeautifulSoup) -> dict[str, object] | None:
    if not isinstance(candidate, Tag) or not candidate.get("data-variants"):
        return None
    try:
        variants = json.loads(str(candidate["data-variants"]))
    except json.JSONDecodeError:
        return None
    if isinstance(variants, list) and variants and isinstance(variants[0], dict):
        return variants[0]
    return None


def _variant_price(variant: dict[str, object]) -> float | None:
    raw = variant.get("price_short") or variant.get("price_long")
    return normalize_price(str(raw)) if raw is not None else None


def _variant_sku(variant: dict[str, object]) -> str | None:
    sku = variant.get("sku")
    return str(sku).strip() if sku not in {None, ""} else None


def _variant_stock_quantity(variant: dict[str, object] | None) -> int | None:
    if not variant or variant.get("stock") is None:
        return None
    try:
        return int(variant["stock"])  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return None


def _variant_stock_status(variant: dict[str, object]) -> StockStatus:
    quantity = _variant_stock_quantity(variant)
    available = variant.get("available")
    if quantity is not None:
        return "in_stock" if quantity > 0 else "out_of_stock"
    if available is True:
        return "in_stock"
    if available is False:
        return "out_of_stock"
    return "unknown"


def _variant_image_url(variant: dict[str, object]) -> str | None:
    """Tiendanube stores image_url in the first variant's data-variants JSON."""
    raw = variant.get("image_url")
    if not raw:
        return None
    url = str(raw)
    if url.startswith("//"):
        url = "https:" + url
    return url


def _extract_image(candidate: Tag | BeautifulSoup, base_url: str) -> str | None:
    """Extract product image URL from listing card HTML.

    Priority order:
    1. Odoo: .oe_product_image img[src] (relative URL, needs urljoin)
    2. PrestaShop / WoodMart lazy: img[data-src] on product thumbnail
    3. WooCommerce standard: img.attachment-woocommerce_thumbnail[src]
    4. Any img[src] that looks like a product image (not brand logos/labels)
    """
    if not isinstance(candidate, Tag):
        return None

    # Odoo: primary product image wrapper
    odoo_img = candidate.select_one(".oe_product_image img")
    if odoo_img:
        src = odoo_img.get("src") or odoo_img.get("data-src")
        if src and not _is_placeholder_src(str(src)):
            return urljoin(base_url, str(src))

    # PrestaShop / lazy-loaded themes: first product thumbnail with data-src
    for selector in [".product-thumbnail img", ".product-thumbnail-first", "img.product-thumbnail-first"]:
        tag = candidate.select_one(selector)
        if tag:
            src = tag.get("data-src") or tag.get("data-full-size-image-url") or tag.get("src")
            if src and not _is_placeholder_src(str(src)):
                return urljoin(base_url, str(src))

    # WooCommerce standard thumbnail
    tag = candidate.select_one("img.attachment-woocommerce_thumbnail")
    if tag:
        src = tag.get("src") or tag.get("data-src")
        if src and not _is_placeholder_src(str(src)):
            return urljoin(base_url, str(src))

    # WooCommerce WoodMart theme: direct child img of product-image-link (not nested label imgs)
    tag = candidate.select_one(".product-image-link > img, .product-image > img")
    if tag:
        src = tag.get("data-src") or tag.get("src")
        if src and not _is_placeholder_src(str(src)):
            return urljoin(base_url, str(src))

    # Generic fallback: first img not inside a label/badge container
    for tag in candidate.find_all("img"):
        if _is_label_image(tag):
            continue
        src = tag.get("data-src") or tag.get("src")
        if src and not _is_placeholder_src(str(src)):
            return urljoin(base_url, str(src))

    return None


def _is_placeholder_src(src: str) -> bool:
    """True if src is a lazy-load placeholder (SVG data URI, blank.png, etc.)."""
    return (
        src.startswith("data:")
        or "blank.png" in src
        or src == "#"
        or not src.strip()
    )


def _is_label_image(tag: Tag) -> bool:
    """True if the img is inside a label/badge container, not the product photo."""
    node = tag.parent
    while node and isinstance(node, Tag):
        classes = set(node.get("class", []))
        if classes & {"product-labels", "product-badge", "product-flag", "label-with-img"}:
            return True
        node = node.parent
    return False


def _extract_stock_quantity_from_text(candidate: Tag | BeautifulSoup) -> int | None:
    """Extract numeric stock from Odoo's '.stock-product-info' text (e.g. '48unidades inmediatas')."""
    if not isinstance(candidate, Tag):
        return None
    stock_el = candidate.select_one(".stock-product-info")
    if stock_el:
        match = re.search(r"(\d+)\s*unidad", stock_el.get_text(strip=True).lower())
        if match:
            return int(match.group(1))
    return None


def _stock_from_element_class(candidate: Tag | BeautifulSoup) -> StockStatus | None:
    """Extract stock from WooCommerce/PrestaShop CSS class on the product element."""
    if not isinstance(candidate, Tag):
        return None
    classes = set(candidate.get("class", []))
    if "instock" in classes:
        return "in_stock"
    if "outofstock" in classes:
        return "out_of_stock"
    return None


def _extract_currency(candidate: Tag | BeautifulSoup, text: str) -> str:
    """Detect display currency from price element text (default ARS)."""
    for selector in ["[class*=price]", "[class*=Price]", ".price"]:
        tag = candidate.select_one(selector) if hasattr(candidate, "select_one") else None
        if tag:
            t = tag.get_text(" ", strip=True).replace("\xa0", " ").lower()
            if "us$" in t or "u$s" in t or "usd" in t:
                return "USD"
    lower = text.lower()
    if "us$" in lower or "u$s" in lower:
        return "USD"
    return "ARS"


def _extract_link(candidate: Tag | BeautifulSoup, source_url: str, base_url: str) -> str:
    if isinstance(candidate, Tag) and candidate.name == "a" and candidate.get("href"):
        return urljoin(base_url, str(candidate["href"]))
    tag = candidate.select_one("a[href]") if hasattr(candidate, "select_one") else None
    if tag and tag.get("href"):
        return urljoin(base_url, str(tag["href"]))
    return source_url


def _looks_like_product_link(link: str, source_url: str) -> bool:
    if link == source_url or link.endswith("/#") or "#" in link.rsplit("/", 1)[-1]:
        return False
    return any(
        marker in link.lower()
        for marker in ["/producto", "/productos", "/product", "/p/", "/shop/"]
    )


def _clean_text(value: str) -> str:
    return " ".join(value.replace("\xa0", " ").split())


def _is_duplicate(products: list[Product], product: Product) -> bool:
    return any(existing.source_url == product.source_url and existing.name == product.name for existing in products)
