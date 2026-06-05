from find_materials.parsers import parse_contact_page, parse_listing


PRESTASHOP_LISTING = """
<html><body>
  <article class="product-miniature">
    <a class="product-thumbnail" href="https://example.test/prod/cable-1"></a>
    <h2 class="product-title"><a href="https://example.test/prod/cable-1">Cable Unipolar 2.5mm</a></h2>
    <span class="regular-price">$ 10.100,50</span>
    <span class="product-reference">COD: CAB-25</span>
    <span class="product-availability">En stock</span>
  </article>
</body></html>
"""


UNKNOWN_STOCK_LISTING = """
<html><body>
  <div class="product">
    <a href="/p/wallpanel">REVESTIMIENTO MURA EPS WALLPANEL</a>
    <span class="price">$ 13.828,50</span>
    <span>COD: YX5004-4</span>
  </div>
</body></html>
"""


QUOTE_ONLY_PAGE = """
<html><body>
  <h1>Cruzzolin Materiales Electricos</h1>
  <a href="https://wa.me/5491111111111">Cotizá por WhatsApp</a>
  <p>Un asesor comercial responderá tu consulta.</p>
</body></html>
"""


def test_parse_listing_extracts_product_price_sku_and_in_stock():
    products = parse_listing(
        PRESTASHOP_LISTING,
        store_id="polo_positivo",
        source_url="https://example.test/category",
        base_url="https://example.test/",
    )

    assert len(products) == 1
    product = products[0]
    assert product.name == "Cable Unipolar 2.5mm"
    assert product.price == 10100.50
    assert product.sku == "CAB-25"
    assert product.stock_status == "in_stock"
    assert product.source_url == "https://example.test/prod/cable-1"


def test_parse_listing_without_stock_uses_unknown():
    products = parse_listing(
        UNKNOWN_STOCK_LISTING,
        store_id="edificor",
        source_url="https://example.test/coleccion-mura",
        base_url="https://example.test/",
    )

    assert len(products) == 1
    assert products[0].name == "REVESTIMIENTO MURA EPS WALLPANEL"
    assert products[0].stock_status == "unknown"
    assert products[0].sku == "YX5004-4"


def test_parse_contact_page_creates_quote_only_placeholder():
    products = parse_contact_page(
        QUOTE_ONLY_PAGE,
        store_id="cruzzolin",
        source_url="https://cruzzolin.com.ar/",
    )

    assert len(products) == 1
    assert products[0].name == "Cruzzolin Materiales Electricos"
    assert products[0].stock_status == "quote_only"
    assert products[0].source_url == "https://cruzzolin.com.ar/"


def test_parse_listing_ignores_navigation_that_looks_like_product_class():
    html = """
    <html><body>
      <nav class="product">
        <a href="#">CABLES</a>
        <span>Hace tu consulta! 3524 431237</span>
        <span>REFRIGERACION</span>
      </nav>
    </body></html>
    """

    products = parse_listing(
        html,
        store_id="electrocity",
        source_url="https://electrocity.com.ar/productos/",
        base_url="https://electrocity.com.ar/",
    )

    assert products == []


def test_parse_listing_accepts_product_link_without_visible_price():
    html = """
    <html><body>
      <li class="product">
        <a href="/producto/cinta-para-refrigeracion">Cinta Para Refrigeración</a>
      </li>
    </body></html>
    """

    products = parse_listing(
        html,
        store_id="electrocity",
        source_url="https://electrocity.com.ar/productos/",
        base_url="https://electrocity.com.ar/",
    )

    assert len(products) == 1
    assert products[0].name == "Cinta Para Refrigeración"
    assert products[0].price is None
    assert products[0].stock_status == "unknown"


def test_parse_listing_reads_tiendanube_variants_stock_price_and_sku():
    html = """
    <html><body>
      <div class="js-item-product product-item" data-product-id="287961392"
           data-variants='[{"price_short":"$5.458,00","stock":17,"sku":"01MAC06050","available":true}]'>
        <a class="product-item-link" href="https://electrocity.com.ar/productos/llave-armada-color-negro-milan/">
          <div class="js-item-name product-item-name">Llave Armada Color Negro Milán</div>
          <span class="js-price-display product-item-price">$5.458,00</span>
        </a>
      </div>
    </body></html>
    """

    products = parse_listing(
        html,
        store_id="electrocity",
        source_url="https://electrocity.com.ar/productos/",
        base_url="https://electrocity.com.ar/",
    )

    assert len(products) == 1
    assert products[0].name == "Llave Armada Color Negro Milán"
    assert products[0].external_id == "287961392"
    assert products[0].sku == "01MAC06050"
    assert products[0].price == 5458.0
    assert products[0].stock_status == "in_stock"
    assert products[0].stock_quantity == 17


def test_parse_listing_reads_tiendanube_out_of_stock_variant():
    html = """
    <html><body>
      <div class="js-item-product product-item" data-product-id="287830541"
           data-variants='[{"price_short":"$7.367,00","stock":0,"sku":"01MAC06004","available":false}]'>
        <a class="product-item-link" href="https://electrocity.com.ar/productos/llave-armada-3-teclas/">
          <div class="js-item-name product-item-name">Llave Armada 3 Teclas</div>
        </a>
      </div>
    </body></html>
    """

    products = parse_listing(
        html,
        store_id="electrocity",
        source_url="https://electrocity.com.ar/productos/",
        base_url="https://electrocity.com.ar/",
    )

    assert products[0].stock_status == "out_of_stock"
    assert products[0].stock_quantity == 0
