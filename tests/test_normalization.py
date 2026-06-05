from find_materials.parsers import normalize_price, normalize_sku, normalize_stock


def test_normalize_argentine_price_text_to_float():
    assert normalize_price("$ 12.912,85") == 12912.85
    assert normalize_price("$1.234.567,00 m2") == 1234567.0


def test_normalize_missing_price_returns_none():
    assert normalize_price(None) is None
    assert normalize_price("Consultar precio") is None
    assert normalize_price("Pilas CR 2032") is None


def test_normalize_stock_from_spanish_labels():
    assert normalize_stock("En stock") == "in_stock"
    assert normalize_stock("Sin stock disponible") == "out_of_stock"
    assert normalize_stock("Contactanos para consultar") == "quote_only"
    assert normalize_stock("Entrega inmediata") == "unknown"


def test_normalize_sku_trims_known_prefixes():
    assert normalize_sku("COD: YX5004-4") == "YX5004-4"
    assert normalize_sku("SKU 5D00112") == "5D00112"
    assert normalize_sku("Categoria refrigeracion") == "Categoria refrigeracion"
    assert normalize_sku(None) is None
