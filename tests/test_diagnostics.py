import asyncio

from find_materials.diagnostics import ResponseDiagnostics, diagnose_stores, detect_platform_signals
from find_materials.http_client import FetchResult
from find_materials.stores import Store


class FakeHttpClient:
    async def fetch_text(self, url):
        html = "<html><body>tiendanube en stock precio</body></html>"
        status = 200
        blocked = False
        if url.endswith("robots.txt"):
            html = "User-agent: *\nAllow: /\n"
        if "blocked" in url:
            html = "Access denied captcha"
            status = 403
            blocked = True
        return FetchResult(
            url=url,
            final_url=url,
            status_code=status,
            headers={"content-type": "text/html; charset=utf-8", "server": "nginx"},
            text=html,
            blocked=blocked,
            error=None,
        )


def test_detect_platform_signals_from_html_and_headers():
    signals = detect_platform_signals(
        "<html>vtex graphql recaptcha stock precio</html>",
        {"server": "cloudflare", "set-cookie": "PrestaShop-test=abc"},
    )

    assert signals == ["cloudflare", "prestashop", "recaptcha", "stock", "precio", "graphql", "vtex"]


def test_diagnose_stores_classifies_seed_responses_and_robots():
    stores = [
        Store(
            id="ok_store",
            name="OK Store",
            base_url="https://ok.test/",
            platform="woocommerce",
            scrape_mode="catalog",
            seed_urls=["https://ok.test/categoria"],
        ),
        Store(
            id="blocked_store",
            name="Blocked Store",
            base_url="https://blocked.test/",
            platform="unknown",
            scrape_mode="catalog",
            seed_urls=["https://blocked.test/categoria"],
        ),
    ]

    report = asyncio.run(diagnose_stores(stores, FakeHttpClient()))

    ok = report["ok_store"]
    assert ok.robots.status_code == 200
    assert ok.responses[0].blocked is False
    assert "tiendanube" in ok.responses[0].signals

    blocked = report["blocked_store"]
    assert blocked.responses[0].status_code == 403
    assert blocked.responses[0].blocked is True


def test_response_diagnostics_has_serializable_shape():
    item = ResponseDiagnostics(
        url="https://example.test/",
        final_url="https://example.test/",
        status_code=200,
        content_type="text/html",
        server="nginx",
        blocked=False,
        error=None,
        signals=["stock"],
        body_bytes=10,
    )

    assert item.model_dump()["signals"] == ["stock"]
