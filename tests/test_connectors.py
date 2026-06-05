import asyncio

from find_materials.connectors import ScraperOrchestrator
from find_materials.http_client import FetchResult
from find_materials.stores import Store


class FakeHttpClient:
    def __init__(self, html_by_url):
        self.html_by_url = html_by_url
        self.urls = []

    async def fetch_text(self, url):
        self.urls.append(url)
        body = self.html_by_url.get(url, "")
        return FetchResult(
            url=url,
            final_url=url,
            status_code=200,
            headers={"content-type": "text/html"},
            text=body,
            blocked=False,
            error=None,
        )


def test_orchestrator_scrapes_catalog_store_from_seed_urls():
    asyncio.run(_orchestrator_scrapes_catalog_store_from_seed_urls())


async def _orchestrator_scrapes_catalog_store_from_seed_urls():
    store = Store(
        id="electrocity",
        name="Electrocity",
        base_url="https://electrocity.com.ar/",
        platform="tiendanube",
        scrape_mode="catalog",
        enabled=True,
        seed_urls=["https://electrocity.com.ar/productos/"],
    )
    html = """
    <html><body>
      <li class="product">
        <a href="/productos/cable">Cable Taller 2x1</a>
        <span class="price">$ 1.250,00</span>
        <span>En stock</span>
      </li>
    </body></html>
    """
    scraper = ScraperOrchestrator(
        stores=[store],
        http_client=FakeHttpClient({store.seed_urls[0]: html}),
    )

    products, warnings = await scraper.scrape_store("electrocity")

    assert warnings == []
    assert len(products) == 1
    assert products[0].stock_status == "in_stock"


def test_orchestrator_marks_blocked_response_as_warning():
    asyncio.run(_orchestrator_marks_blocked_response_as_warning())


async def _orchestrator_marks_blocked_response_as_warning():
    store = Store(
        id="polo_positivo",
        name="Polo Positivo",
        base_url="https://polopositivo.ar/",
        platform="prestashop",
        scrape_mode="catalog",
        enabled=True,
        seed_urls=["https://polopositivo.ar/categoria"],
    )

    class BlockedClient(FakeHttpClient):
        async def fetch_text(self, url):
            return FetchResult(
                url=url,
                final_url=url,
                status_code=403,
                headers={},
                text="Access denied",
                blocked=True,
                error="blocked",
            )

    scraper = ScraperOrchestrator(stores=[store], http_client=BlockedClient({}))

    products, warnings = await scraper.scrape_store("polo_positivo")

    assert products == []
    assert warnings == ["polo_positivo returned blocked response 403 for https://polopositivo.ar/categoria"]
