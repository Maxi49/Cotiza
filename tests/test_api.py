from pathlib import Path
import asyncio

import httpx

from find_materials.api import create_app
from find_materials.models import Product


class FakeScraper:
    def __init__(self):
        self.calls = []

    async def scrape_store(self, store_id):
        self.calls.append(store_id)
        return [
            Product(
                store_id=store_id,
                external_id=f"https://example.test/{store_id}/item",
                name="Cable Unipolar 2.5mm",
                sku="CAB-25",
                brand=None,
                category=None,
                price=100.0,
                currency="ARS",
                stock_status="in_stock",
                stock_quantity=None,
                source_url=f"https://example.test/{store_id}/item",
            )
        ], []


def test_api_scrape_store_and_list_products(tmp_path: Path):
    asyncio.run(_api_scrape_store_and_list_products(tmp_path))


async def _api_scrape_store_and_list_products(tmp_path: Path):
    app = create_app(database_path=tmp_path / "api.sqlite", scraper=FakeScraper())
    transport = httpx.ASGITransport(app=app)

    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        health = await client.get("/health")
        assert health.json() == {"status": "ok"}

        scrape = await client.post("/scrape/polo_positivo")
        assert scrape.status_code == 200
        payload = scrape.json()
        assert payload["store_id"] == "polo_positivo"
        assert payload["status"] == "completed"
        assert payload["product_count"] == 1

        products = await client.get("/products", params={"query": "cable"})
        assert products.status_code == 200
        assert products.json()[0]["sku"] == "CAB-25"

        run = await client.get(f"/runs/{payload['run_id']}")
        assert run.status_code == 200
        assert run.json()["run_id"] == payload["run_id"]


def test_api_lists_configured_stores(tmp_path: Path):
    asyncio.run(_api_lists_configured_stores(tmp_path))


async def _api_lists_configured_stores(tmp_path: Path):
    app = create_app(database_path=tmp_path / "api.sqlite", scraper=FakeScraper())
    transport = httpx.ASGITransport(app=app)

    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        stores = await client.get("/stores")

    ids = {store["id"] for store in stores.json()}
    assert {"polo_positivo", "electrocity", "electro_alem"}.issubset(ids)


def test_get_product_by_id(tmp_path: Path):
    asyncio.run(_get_product_by_id(tmp_path))


async def _get_product_by_id(tmp_path: Path):
    from find_materials.storage import Database
    db_path = tmp_path / "test.sqlite"
    app = create_app(database_path=db_path, scraper=FakeScraper())
    db = Database(db_path)
    p = Product(store_id="s1", name="Test", source_url="https://x.com/p")
    db.upsert_products([p])
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get(f"/products/{p.id}")
    assert response.status_code == 200
    assert response.json()["id"] == p.id


def test_get_product_not_found_returns_404(tmp_path: Path):
    asyncio.run(_get_product_not_found_returns_404(tmp_path))


async def _get_product_not_found_returns_404(tmp_path: Path):
    app = create_app(database_path=tmp_path / "test.sqlite", scraper=FakeScraper())
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.get("/products/nonexistent-id")
    assert response.status_code == 404


def test_api_allows_local_svelte_dev_origin(tmp_path: Path):
    asyncio.run(_api_allows_local_svelte_dev_origin(tmp_path))


async def _api_allows_local_svelte_dev_origin(tmp_path: Path):
    app = create_app(database_path=tmp_path / "api.sqlite", scraper=FakeScraper())
    transport = httpx.ASGITransport(app=app)

    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        response = await client.options(
            "/products",
            headers={
                "Origin": "http://127.0.0.1:5173",
                "Access-Control-Request-Method": "GET",
            },
        )

    assert response.status_code == 200
    assert response.headers["access-control-allow-origin"] == "http://127.0.0.1:5173"
