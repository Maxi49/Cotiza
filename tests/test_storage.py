from datetime import UTC, datetime

from find_materials.models import Product, ScrapeRun
from find_materials.storage import Database


def _make_product(**kwargs) -> Product:
    defaults = dict(
        store_id="test_store",
        external_id="ext-001",
        name="Cable 2.5mm",
        source_url="https://example.com/p/1",
    )
    return Product(**{**defaults, **kwargs})


def test_product_has_stable_id(tmp_path):
    db = Database(tmp_path / "test.sqlite")
    db.initialize()
    p = _make_product()
    assert p.id
    db.upsert_products([p])
    loaded = db.list_products()
    assert loaded[0].id == p.id


def test_upsert_preserves_id_on_conflict(tmp_path):
    db = Database(tmp_path / "test.sqlite")
    db.initialize()
    p = _make_product()
    original_id = p.id
    db.upsert_products([p])
    p2 = _make_product(name="Cable 2.5mm UPDATED")
    db.upsert_products([p2])
    loaded = db.list_products()
    assert loaded[0].id == original_id


def test_product_image_url_stored_and_loaded(tmp_path):
    db = Database(tmp_path / "test.sqlite")
    db.initialize()
    p = _make_product(image_url="https://example.com/img.jpg")
    db.upsert_products([p])
    loaded = db.list_products()
    assert loaded[0].image_url == "https://example.com/img.jpg"


def test_get_product_found(tmp_path):
    db = Database(tmp_path / "test.sqlite")
    db.initialize()
    p = _make_product()
    db.upsert_products([p])
    result = db.get_product(p.id)
    assert result is not None
    assert result.id == p.id


def test_get_product_not_found(tmp_path):
    db = Database(tmp_path / "test.sqlite")
    db.initialize()
    result = db.get_product("nonexistent-id")
    assert result is None


def test_database_upserts_products_and_filters_by_query(tmp_path):
    db = Database(tmp_path / "materials.sqlite")
    db.initialize()
    product = Product(
        store_id="polo_positivo",
        external_id="https://example.test/cable",
        name="Cable Unipolar 2.5mm",
        sku="CAB-25",
        brand=None,
        category="Cables",
        price=10100.5,
        currency="ARS",
        stock_status="in_stock",
        stock_quantity=None,
        source_url="https://example.test/cable",
        scraped_at=datetime.now(UTC),
    )

    db.upsert_products([product])
    product.price = 9999.0
    db.upsert_products([product])

    rows = db.list_products(query="unipolar", store_id="polo_positivo")
    assert len(rows) == 1
    assert rows[0].price == 9999.0


def test_database_persists_scrape_run(tmp_path):
    db = Database(tmp_path / "materials.sqlite")
    db.initialize()
    run = ScrapeRun(
        run_id="run-1",
        store_id="polo_positivo",
        status="completed",
        started_at=datetime.now(UTC),
        finished_at=datetime.now(UTC),
        product_count=3,
        warnings=["robots allowed public catalog"],
        errors=[],
    )

    db.save_run(run)

    assert db.get_run("run-1").product_count == 3
