from __future__ import annotations

import asyncio
from dataclasses import dataclass

import httpx


@dataclass(frozen=True)
class FetchResult:
    url: str
    final_url: str
    status_code: int | None
    headers: dict[str, str]
    text: str
    blocked: bool
    error: str | None = None


class HttpClient:
    def __init__(self, timeout: float = 15.0, retries: int = 1, delay_seconds: float = 0.5):
        self.timeout = timeout
        self.retries = retries
        self.delay_seconds = delay_seconds
        self._client = httpx.AsyncClient(
            timeout=timeout,
            follow_redirects=True,
            headers={
                "User-Agent": "find-materials/0.1 (+local research scraper; respectful rate limited)",
                "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            },
        )

    async def fetch_text(self, url: str) -> FetchResult:
        last_error: str | None = None
        for attempt in range(self.retries + 1):
            if attempt:
                await asyncio.sleep(self.delay_seconds)
            try:
                response = await self._client.get(url)
                text = response.text
                return FetchResult(
                    url=url,
                    final_url=str(response.url),
                    status_code=response.status_code,
                    headers=dict(response.headers),
                    text=text,
                    blocked=_looks_blocked(response.status_code, text, response.headers),
                    error=None,
                )
            except httpx.HTTPError as exc:
                last_error = str(exc)
        return FetchResult(
            url=url,
            final_url=url,
            status_code=None,
            headers={},
            text="",
            blocked=False,
            error=last_error or "unknown http error",
        )

    async def aclose(self) -> None:
        await self._client.aclose()


def _looks_blocked(status_code: int, text: str, headers: httpx.Headers) -> bool:
    lower = text[:5000].lower()
    server = headers.get("server", "").lower()
    if status_code in {401, 403, 429, 503} and any(
        marker in lower for marker in ["captcha", "access denied", "forbidden", "bot", "cloudflare"]
    ):
        return True
    if "cf-mitigated" in headers or ("cloudflare" in server and "challenge" in lower):
        return True
    return False
