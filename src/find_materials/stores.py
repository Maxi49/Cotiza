from __future__ import annotations

from functools import lru_cache
from pathlib import Path

import yaml

from find_materials.models import Store

DEFAULT_STORES_PATH = Path(__file__).resolve().parents[2] / "data" / "stores.yml"


@lru_cache(maxsize=8)
def load_stores(path: str | Path = DEFAULT_STORES_PATH) -> list[Store]:
    with Path(path).open("r", encoding="utf-8") as handle:
        data = yaml.safe_load(handle) or []
    return [Store.model_validate(item) for item in data]


def get_store(store_id: str, stores: list[Store] | None = None) -> Store:
    for store in stores or load_stores():
        if store.id == store_id:
            return store
    raise KeyError(f"Unknown store_id: {store_id}")
