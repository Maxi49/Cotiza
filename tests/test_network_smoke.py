import os
import asyncio

import pytest

from find_materials.http_client import HttpClient
from find_materials.stores import load_stores


@pytest.mark.network
@pytest.mark.skipif(os.getenv("FIND_MATERIALS_NETWORK_TESTS") != "1", reason="network smoke disabled")
def test_configured_store_homepages_are_reachable_or_diagnosed():
    asyncio.run(_configured_store_homepages_are_reachable_or_diagnosed())


async def _configured_store_homepages_are_reachable_or_diagnosed():
    client = HttpClient()
    try:
        for store in load_stores():
            result = await client.fetch_text(store.base_url)
            assert result.status_code in {200, 301, 302, 403, 404} or result.error
    finally:
        await client.aclose()
