from urllib.parse import urlparse

from find_materials.stores import load_stores


def test_store_ids_are_unique_and_seed_urls_are_absolute():
    stores = load_stores()
    ids = [store.id for store in stores]

    assert len(ids) == len(set(ids))
    for store in stores:
        assert store.seed_urls
        for url in store.seed_urls:
            parsed = urlparse(url)
            assert parsed.scheme in {"http", "https"}
            assert parsed.netloc


def test_store_config_uses_known_valid_darsie_revestimientos_category():
    darsie = next(store for store in load_stores() if store.id == "darsie")

    assert "https://www.darsie.com/216-pisos-y-revestimientos" in darsie.seed_urls
    assert "https://www.darsie.com/3-pisos-y-revestimientos" not in darsie.seed_urls


def test_store_config_uses_resolvable_electro_alem_domain():
    electro_alem = next(store for store in load_stores() if store.id == "electro_alem")

    assert electro_alem.base_url == "https://electroalem.com/"
    assert electro_alem.platform == "woocommerce"
    assert electro_alem.scrape_mode == "catalog"
    assert "https://electroalem.com/tienda/" in electro_alem.seed_urls


def test_store_config_uses_correct_electrocity_for_electricity():
    stores = load_stores()
    ids = {store.id for store in stores}
    electrocity = next(store for store in stores if store.id == "electrocity")

    assert "enzos_electricity" not in ids
    assert electrocity.name == "Electrocity"
    assert electrocity.base_url == "https://electrocity.com.ar/"
    assert electrocity.platform == "tiendanube"
    assert electrocity.seed_urls[0] == "https://electrocity.com.ar/productos/"
