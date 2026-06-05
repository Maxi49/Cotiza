from __future__ import annotations

from urllib.parse import urljoin

from pydantic import BaseModel

from find_materials.http_client import FetchResult, HttpClient
from find_materials.models import Store
from find_materials.stores import load_stores

SIGNAL_ORDER = [
    "cloudflare",
    "prestashop",
    "woocommerce",
    "tiendanube",
    "odoo",
    "recaptcha",
    "captcha",
    "stock",
    "en stock",
    "sin stock",
    "precio",
    "add_to_cart",
    "graphql",
    "vtex",
]


class ResponseDiagnostics(BaseModel):
    url: str
    final_url: str
    status_code: int | None
    content_type: str | None
    server: str | None
    blocked: bool
    error: str | None
    signals: list[str]
    body_bytes: int


class StoreDiagnostics(BaseModel):
    store_id: str
    name: str
    base_url: str
    platform: str
    scrape_mode: str
    robots: ResponseDiagnostics
    responses: list[ResponseDiagnostics]


async def diagnose_stores(
    stores: list[Store] | None = None,
    http_client: HttpClient | None = None,
) -> dict[str, StoreDiagnostics]:
    selected = stores or load_stores()
    client = http_client or HttpClient()
    close_client = http_client is None
    try:
        report: dict[str, StoreDiagnostics] = {}
        for store in selected:
            robots = await client.fetch_text(urljoin(store.base_url, "/robots.txt"))
            responses = []
            for url in store.seed_urls or [store.base_url]:
                responses.append(_to_diagnostics(await client.fetch_text(url)))
            report[store.id] = StoreDiagnostics(
                store_id=store.id,
                name=store.name,
                base_url=store.base_url,
                platform=store.platform,
                scrape_mode=store.scrape_mode,
                robots=_to_diagnostics(robots),
                responses=responses,
            )
        return report
    finally:
        if close_client:
            await client.aclose()


def detect_platform_signals(text: str, headers: dict[str, str]) -> list[str]:
    haystack = "\n".join([text[:100000], "\n".join(f"{key}: {value}" for key, value in headers.items())]).lower()
    found: list[str] = []
    for signal in SIGNAL_ORDER:
        if signal == "captcha" and "recaptcha" in found:
            continue
        if signal in haystack and signal not in found:
            found.append(signal)
    return found


def _to_diagnostics(result: FetchResult) -> ResponseDiagnostics:
    return ResponseDiagnostics(
        url=result.url,
        final_url=result.final_url,
        status_code=result.status_code,
        content_type=_get_header(result.headers, "content-type"),
        server=_get_header(result.headers, "server"),
        blocked=result.blocked,
        error=result.error,
        signals=detect_platform_signals(result.text, result.headers),
        body_bytes=len(result.text.encode("utf-8")),
    )


def _get_header(headers: dict[str, str], name: str) -> str | None:
    for key, value in headers.items():
        if key.lower() == name:
            return value
    return None
