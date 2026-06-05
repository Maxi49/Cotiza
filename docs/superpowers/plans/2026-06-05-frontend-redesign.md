# Frontend Redesign Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Migrate the frontend from plain Vite + Svelte 5 to SvelteKit + shadcn-svelte + Tailwind CSS v4, delivering a premium marketplace UI with 5 pages: `/`, `/buscar`, `/tiendas`, `/tiendas/[id]`, `/producto/[id]`.

**Architecture:** SvelteKit with `@sveltejs/adapter-static` outputs the same static files as the current Vite build, so the FastAPI backend deployment is completely unchanged. All business logic (`search.js`, `api.js`, `constants.js`) is reused or moved path-only. Shadcn-svelte provides component primitives; all custom components are built on top.

**Tech Stack:** SvelteKit 2, Svelte 5, shadcn-svelte, Tailwind CSS v4 (`@tailwindcss/vite`), Lucide icons, Vitest, pytest.

---

## File Map

### Backend (modified)
- `src/find_materials/models.py` — add `id`, `image_url` to `Product`; add `logo_url` to `Store`
- `src/find_materials/storage.py` — add `id`, `image_url` columns; update `_product_row`, `_product_from_row`; add `get_product()`
- `src/find_materials/api.py` — add `GET /products/{product_id}` endpoint
- `data/stores.yml` — add `logo_url` field per store
- `tests/test_storage.py` — test new columns and `get_product()`
- `tests/test_api.py` — test new endpoint

### Frontend (scaffold — replaces Vite config)
- `web/package.json` — add SvelteKit, Tailwind, shadcn-svelte deps
- `web/svelte.config.js` — SvelteKit + adapter-static config
- `web/vite.config.js` — replace with sveltekit() + tailwindcss() plugins
- `web/src/app.html` — SvelteKit HTML shell with theme script
- `web/src/app.css` — Tailwind base + shadcn-svelte CSS variables

### Shared lib (moved / created)
- `web/src/lib/api.js` — moved from `src/api.js`; remove `id: p.external_id` mapping hack
- `web/src/lib/search.js` — update import to `$lib/api.js`
- `web/src/lib/constants.js` — unchanged, already at correct path
- `web/src/lib/theme.js` — theme init helper (read/write localStorage + data-theme)

### Shared components
- `web/src/lib/components/ThemeToggle.svelte` — sun/moon button
- `web/src/lib/components/StockBadge.svelte` — colored stock status pill
- `web/src/lib/components/StoreBadge.svelte` — colored store pill
- `web/src/lib/components/ImageWithFallback.svelte` — `<img>` with placeholder fallback

### Layout
- `web/src/routes/+layout.svelte` — sticky navbar, footer, theme initialization
- `web/src/routes/+layout.js` — `export const prerender = true`

### Pages
- `web/src/routes/+page.svelte` — landing `/`
- `web/src/routes/buscar/+page.svelte` — search `/buscar`
- `web/src/routes/tiendas/+page.svelte` — store directory `/tiendas`
- `web/src/routes/tiendas/[id]/+page.svelte` — store vitrina `/tiendas/[id]`
- `web/src/routes/producto/[id]/+page.svelte` — product detail `/producto/[id]`

### Store components
- `web/src/lib/components/StoreCard.svelte` — card for store directory
- `web/src/lib/components/ProductCard.svelte` — grid card with image + fallback
- `web/src/lib/components/ProductRow.svelte` — table row for search page
- `web/src/lib/components/CompareBar.svelte` — fixed-bottom compare tray
- `web/src/lib/components/CompareDrawer.svelte` — Sheet with comparison table

### Static assets
- `web/static/logos/` — directory for store logo PNG files (empty; logos added manually)

### Tests
- `web/src/lib/api.test.js` — moved from `src/api.test.js`; updated import path

---

## Task 1: Backend — Product.id and image_url

**Files:**
- Modify: `src/find_materials/models.py`
- Modify: `src/find_materials/storage.py`
- Test: `tests/test_storage.py`

- [ ] **Step 1: Write failing tests**

```python
# tests/test_storage.py — add to existing or create new describe block
import sqlite3
from find_materials.models import Product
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
    assert p.id  # non-empty UUID string
    db.upsert_products([p])
    loaded = db.list_products()
    assert loaded[0].id == p.id


def test_upsert_preserves_id_on_conflict(tmp_path):
    db = Database(tmp_path / "test.sqlite")
    db.initialize()
    p = _make_product()
    original_id = p.id
    db.upsert_products([p])
    # Upsert again same source_url — id must not change
    p2 = _make_product(name="Cable 2.5mm UPDATED")
    p2.id = "should-be-ignored"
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
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
cd /path/to/find-materials
pytest tests/test_storage.py -k "test_product_has_stable_id or test_upsert_preserves or test_product_image or test_get_product" -v
```

Expected: FAIL — `Product` has no `id` or `image_url` fields; `Database` has no `get_product`.

- [ ] **Step 3: Add fields to Product model**

In `src/find_materials/models.py`, replace the `Product` class:

```python
from uuid import uuid4

class Product(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid4()))
    store_id: str
    external_id: str | None = None
    name: str
    sku: str | None = None
    brand: str | None = None
    category: str | None = None
    price: float | None = None
    currency: str = "ARS"
    stock_status: StockStatus = "unknown"
    stock_quantity: int | None = None
    image_url: str | None = None
    source_url: str
    scraped_at: datetime = Field(default_factory=lambda: datetime.now(UTC))
```

- [ ] **Step 4: Update storage.py — schema, helpers, get_product**

Replace `initialize` SQL, `_product_row`, `_product_from_row`, and add `get_product` in `src/find_materials/storage.py`:

```python
# In Database.initialize(), replace the products CREATE TABLE:
conn.executescript(
    """
    CREATE TABLE IF NOT EXISTS products (
        id TEXT NOT NULL,
        store_id TEXT NOT NULL,
        external_id TEXT,
        name TEXT NOT NULL,
        sku TEXT,
        brand TEXT,
        category TEXT,
        price REAL,
        currency TEXT NOT NULL,
        stock_status TEXT NOT NULL,
        stock_quantity INTEGER,
        image_url TEXT,
        source_url TEXT NOT NULL,
        scraped_at TEXT NOT NULL,
        PRIMARY KEY (store_id, source_url)
    );

    CREATE TABLE IF NOT EXISTS scrape_runs (
        run_id TEXT PRIMARY KEY,
        store_id TEXT NOT NULL,
        status TEXT NOT NULL,
        started_at TEXT NOT NULL,
        finished_at TEXT,
        product_count INTEGER NOT NULL,
        warnings TEXT NOT NULL,
        errors TEXT NOT NULL
    );
    """
)
```

```python
# In Database.upsert_products(), replace the SQL and params:
conn.executemany(
    """
    INSERT INTO products (
        id, store_id, external_id, name, sku, brand, category, price,
        currency, stock_status, stock_quantity, image_url, source_url, scraped_at
    )
    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ON CONFLICT(store_id, source_url) DO UPDATE SET
        external_id=excluded.external_id,
        name=excluded.name,
        sku=excluded.sku,
        brand=excluded.brand,
        category=excluded.category,
        price=excluded.price,
        currency=excluded.currency,
        stock_status=excluded.stock_status,
        stock_quantity=excluded.stock_quantity,
        image_url=excluded.image_url,
        scraped_at=excluded.scraped_at
    """,
    [_product_row(product) for product in products],
)
```

```python
# Add method to Database class:
def get_product(self, product_id: str) -> Product | None:
    with self._connect() as conn:
        row = conn.execute(
            "SELECT * FROM products WHERE id = ?", (product_id,)
        ).fetchone()
    return _product_from_row(row) if row else None
```

```python
# Replace _product_row helper:
def _product_row(product: Product) -> tuple[object, ...]:
    return (
        product.id,
        product.store_id,
        product.external_id,
        product.name,
        product.sku,
        product.brand,
        product.category,
        product.price,
        product.currency,
        product.stock_status,
        product.stock_quantity,
        product.image_url,
        product.source_url,
        product.scraped_at.isoformat(),
    )
```

```python
# Replace _product_from_row helper:
def _product_from_row(row: sqlite3.Row) -> Product:
    return Product(
        id=row["id"],
        store_id=row["store_id"],
        external_id=row["external_id"],
        name=row["name"],
        sku=row["sku"],
        brand=row["brand"],
        category=row["category"],
        price=row["price"],
        currency=row["currency"],
        stock_status=row["stock_status"],
        stock_quantity=row["stock_quantity"],
        image_url=row["image_url"],
        source_url=row["source_url"],
        scraped_at=datetime.fromisoformat(row["scraped_at"]),
    )
```

- [ ] **Step 5: Run tests to verify they pass**

```bash
pytest tests/test_storage.py -k "test_product_has_stable_id or test_upsert_preserves or test_product_image or test_get_product" -v
```

Expected: all PASS.

- [ ] **Step 6: Run full test suite to check for regressions**

```bash
pytest -v
```

Expected: all existing tests still PASS.

- [ ] **Step 7: Commit**

```bash
git add src/find_materials/models.py src/find_materials/storage.py tests/test_storage.py
git commit -m "feat: add Product.id (UUID), image_url, and get_product() to storage"
```

---

## Task 2: Backend — GET /products/{product_id} endpoint + Store.logo_url

**Files:**
- Modify: `src/find_materials/models.py`
- Modify: `src/find_materials/api.py`
- Modify: `data/stores.yml`
- Test: `tests/test_api.py`

- [ ] **Step 1: Write failing test**

```python
# tests/test_api.py — add to existing file or create
from fastapi.testclient import TestClient
from find_materials.api import create_app
from find_materials.models import Product


def test_get_product_by_id(tmp_path):
    app = create_app(database_path=tmp_path / "test.sqlite")
    client = TestClient(app)
    # Insert a product via upsert
    from find_materials.storage import Database
    db = Database(tmp_path / "test.sqlite")
    p = Product(store_id="s1", name="Test", source_url="https://x.com/p")
    db.upsert_products([p])
    response = client.get(f"/products/{p.id}")
    assert response.status_code == 200
    assert response.json()["id"] == p.id


def test_get_product_not_found(tmp_path):
    app = create_app(database_path=tmp_path / "test.sqlite")
    client = TestClient(app)
    response = client.get("/products/nonexistent-id")
    assert response.status_code == 404
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest tests/test_api.py -k "test_get_product" -v
```

Expected: FAIL — endpoint doesn't exist.

- [ ] **Step 3: Add logo_url to Store model**

In `src/find_materials/models.py`, update `Store`:

```python
class Store(BaseModel):
    id: str
    name: str
    base_url: str
    platform: str
    scrape_mode: Literal["catalog", "quote_only"]
    enabled: bool = True
    logo_url: str | None = None
    seed_urls: list[str] = Field(default_factory=list)
```

- [ ] **Step 4: Add endpoint to api.py**

In `src/find_materials/api.py`, add after the existing `GET /products` endpoint:

```python
@app.get("/products/{product_id}", response_model=Product)
async def get_product(product_id: str) -> Product:
    product = db.get_product(product_id)
    if not product:
        raise HTTPException(status_code=404, detail="product not found")
    return product
```

- [ ] **Step 5: Add logo_url to stores.yml**

Replace `data/stores.yml` content (add `logo_url` line after each `name:` line, matching the store's id):

```yaml
- id: polo_positivo
  name: Polo Positivo
  logo_url: /logos/polo_positivo.png
  base_url: https://polopositivo.ar/
  platform: prestashop
  scrape_mode: catalog
  enabled: true
  seed_urls:
    - https://polopositivo.ar/105-UNIPOLAR-CATEGORIA-5----------------------------------------
    - https://polopositivo.ar/213-UNIPOLAR-CATEGORIA-4----------------------------------------
- id: cruzzolin
  name: Cruzzolin
  logo_url: /logos/cruzzolin.png
  base_url: https://tienda.cruzzolin.com.ar/
  platform: woocommerce
  scrape_mode: catalog
  enabled: true
  seed_urls:
    - https://tienda.cruzzolin.com.ar/categoria/conductores-electricos/
    - https://tienda.cruzzolin.com.ar/categoria/interruptores-proteccion/
    - https://tienda.cruzzolin.com.ar/categoria/herramientas/
    - https://tienda.cruzzolin.com.ar/categoria/canalizacion/
    - https://tienda.cruzzolin.com.ar/categoria/iluminacion/
    - https://tienda.cruzzolin.com.ar/categoria/smart_home/
    - https://tienda.cruzzolin.com.ar/categoria/aislacion/
    - https://tienda.cruzzolin.com.ar/categoria/automatismo/
    - https://tienda.cruzzolin.com.ar/categoria/cajas/
    - https://tienda.cruzzolin.com.ar/categoria/conexionado/
    - https://tienda.cruzzolin.com.ar/categoria/energia/
    - https://tienda.cruzzolin.com.ar/categoria/gabinetes/
    - https://tienda.cruzzolin.com.ar/categoria/conmutadoras/
    - https://tienda.cruzzolin.com.ar/categoria/mando-senalizacion/
    - https://tienda.cruzzolin.com.ar/categoria/residencial/
    - https://tienda.cruzzolin.com.ar/categoria/motores/
- id: electro_alem
  name: Electro Alem
  logo_url: /logos/electro_alem.png
  base_url: https://electroalem.com/
  platform: woocommerce
  scrape_mode: catalog
  enabled: true
  seed_urls:
    - https://electroalem.com/tienda/
    - https://electroalem.com/categoria-producto/electricidad-cordoba/
    - https://electroalem.com/categoria-producto/industria-electroalem/
    - https://electroalem.com/categoria-producto/conectividad-electroalem/
- id: electrocity
  name: Electrocity
  logo_url: /logos/electrocity.png
  base_url: https://electrocity.com.ar/
  platform: tiendanube
  scrape_mode: catalog
  enabled: true
  seed_urls:
    - https://electrocity.com.ar/productos/
    - https://electrocity.com.ar/llaves-de-luz/
    - https://electrocity.com.ar/herramientas/
    - https://electrocity.com.ar/iluminacion/
- id: liesa
  name: LIESA
  logo_url: /logos/liesa.png
  base_url: https://liesa.com.ar/
  platform: odoo
  scrape_mode: catalog
  enabled: true
  seed_urls:
    - https://liesa.com.ar/shop
    - https://liesa.com.ar/shop/category/automatizacion-7418
    - https://liesa.com.ar/shop/category/proteccion-y-maniobra-7419
- id: edificor
  name: Edificor
  logo_url: /logos/edificor.png
  base_url: https://www.edificor.com.ar/
  platform: vtex
  scrape_mode: catalog
  enabled: true
  seed_urls:
    - https://www.edificor.com.ar/coleccion-mura
    - https://www.edificor.com.ar/edificor
- id: darsie
  name: Darsie
  logo_url: /logos/darsie.png
  base_url: https://www.darsie.com/
  platform: prestashop
  scrape_mode: catalog
  enabled: true
  seed_urls:
    - https://www.darsie.com/productos-rebajados
    - https://www.darsie.com/216-pisos-y-revestimientos
- id: ranco
  name: Ranco
  logo_url: /logos/ranco.png
  base_url: https://www.ranco.com.ar/
  platform: prestashop
  scrape_mode: catalog
  enabled: true
  seed_urls:
    - https://www.ranco.com.ar/225-ba%C3%B1o
    - https://www.ranco.com.ar/233-cocina
    - https://www.ranco.com.ar/267-lavadero-exterior
    - https://www.ranco.com.ar/363-material-grueso
    - https://www.ranco.com.ar/327-pisos-y-revestimientos
    - https://www.ranco.com.ar/318-terminacion-decoracion
```

- [ ] **Step 6: Run tests to verify they pass**

```bash
pytest tests/test_api.py -k "test_get_product" -v
```

Expected: all PASS.

- [ ] **Step 7: Commit**

```bash
git add src/find_materials/models.py src/find_materials/api.py data/stores.yml tests/test_api.py
git commit -m "feat: add GET /products/{id} endpoint, Store.logo_url, Product.image_url in API"
```

---

## Task 3: SvelteKit Scaffold

**Files:**
- Modify: `web/package.json`
- Create: `web/svelte.config.js`
- Modify: `web/vite.config.js`
- Create: `web/src/app.html`
- Create: `web/src/app.css`
- Create: `web/src/routes/+layout.js`

> This task replaces the Vite-only setup with SvelteKit. The existing `web/src/App.svelte`, `web/src/main.js`, and `web/index.html` will be replaced by SvelteKit's file-based routing and `app.html`. Delete them after the scaffold is verified.

- [ ] **Step 1: Install dependencies**

```bash
cd web
npm install --save-dev @sveltejs/kit @sveltejs/adapter-static tailwindcss @tailwindcss/vite
npm install bits-ui clsx tailwind-merge svelte-sonner
```

- [ ] **Step 2: Create svelte.config.js**

```js
// web/svelte.config.js
import adapter from '@sveltejs/adapter-static'
import { vitePreprocess } from '@sveltejs/kit/vite'

export default {
  preprocess: vitePreprocess(),
  kit: {
    adapter: adapter({
      pages: 'dist',
      assets: 'dist',
      fallback: 'index.html',
    }),
  },
}
```

- [ ] **Step 3: Replace vite.config.js**

```js
// web/vite.config.js
import { sveltekit } from '@sveltejs/kit/vite'
import tailwindcss from '@tailwindcss/vite'
import { defineConfig } from 'vite'

export default defineConfig({
  plugins: [sveltekit(), tailwindcss()],
  server: {
    proxy: {
      '/products': 'http://127.0.0.1:8000',
      '/stores': 'http://127.0.0.1:8000',
      '/health': 'http://127.0.0.1:8000',
    },
  },
})
```

- [ ] **Step 4: Create app.html**

```html
<!-- web/src/app.html -->
<!doctype html>
<html lang="es" data-theme="light">
  <head>
    <meta charset="utf-8" />
    <link rel="icon" href="%sveltekit.assets%/favicon.png" />
    <meta name="viewport" content="width=device-width, initial-scale=1" />
    <meta name="description" content="Comparador de precios y stock para materiales eléctricos y de construcción" />
    <script>
      try {
        const stored = localStorage.getItem('theme')
        const prefersDark = window.matchMedia('(prefers-color-scheme: dark)').matches
        document.documentElement.setAttribute('data-theme', stored || (prefersDark ? 'dark' : 'light'))
      } catch {}
    </script>
    %sveltekit.head%
  </head>
  <body data-sveltekit-preload-data="hover">
    <div style="display: contents">%sveltekit.body%</div>
  </body>
</html>
```

- [ ] **Step 5: Create app.css**

```css
/* web/src/app.css */
@import 'tailwindcss';

:root {
  --bg: #f8fafc;
  --surface: #ffffff;
  --border: #e2e8f0;
  --text: #0f172a;
  --text-secondary: #64748b;
  --text-muted: #94a3b8;
  --accent: #2563eb;
  --accent-hover: #1d4ed8;
  --stock-in: #16a34a;
  --stock-out: #dc2626;
  --stock-quote: #d97706;
}

[data-theme='dark'] {
  --bg: #0a0f1e;
  --surface: #111827;
  --border: #1f2937;
  --text: #f1f5f9;
  --text-secondary: #94a3b8;
  --text-muted: #475569;
  --accent: #3b82f6;
  --accent-hover: #2563eb;
  --stock-in: #4ade80;
  --stock-out: #f87171;
  --stock-quote: #fbbf24;
}

*, *::before, *::after {
  box-sizing: border-box;
}

html, body {
  margin: 0;
  padding: 0;
  min-height: 100vh;
  background: var(--bg);
  color: var(--text);
  font-family: Inter, system-ui, sans-serif;
  transition: background 200ms, color 200ms;
}

body {
  display: flex;
  flex-direction: column;
}
```

- [ ] **Step 6: Create +layout.js (static prerender)**

```js
// web/src/routes/+layout.js
export const prerender = true
```

- [ ] **Step 7: Delete old Vite entry points**

```bash
rm web/src/App.svelte web/src/main.js web/index.html 2>/dev/null; echo "done"
```

- [ ] **Step 8: Verify SvelteKit dev server starts**

```bash
cd web && npm run dev
```

Expected: server starts at `http://localhost:5173`. A 404 is fine at this point — it means SvelteKit is running but no routes exist yet.

- [ ] **Step 9: Create static logos directory**

```bash
mkdir -p web/static/logos
```

- [ ] **Step 10: Update package.json scripts for SvelteKit**

In `web/package.json`, update scripts:

```json
{
  "name": "web",
  "private": true,
  "version": "0.0.0",
  "type": "module",
  "scripts": {
    "dev": "vite dev",
    "build": "vite build",
    "preview": "vite preview",
    "test": "vitest run"
  },
  "devDependencies": {
    "@sveltejs/kit": "^2.0.0",
    "@sveltejs/adapter-static": "^3.0.0",
    "@sveltejs/vite-plugin-svelte": "^7.1.2",
    "@tailwindcss/vite": "^4.0.0",
    "svelte": "^5.55.5",
    "tailwindcss": "^4.0.0",
    "vite": "^8.0.12",
    "vitest": "^4.1.8"
  },
  "dependencies": {
    "bits-ui": "^1.0.0",
    "clsx": "^2.0.0",
    "tailwind-merge": "^2.0.0"
  }
}
```

- [ ] **Step 11: Commit**

```bash
git add web/package.json web/svelte.config.js web/vite.config.js web/src/app.html web/src/app.css web/src/routes/+layout.js web/static/logos/
git commit -m "feat: scaffold SvelteKit with adapter-static and Tailwind CSS v4"
```

---

## Task 4: Shared lib — api.js, search.js, theme.js

**Files:**
- Create: `web/src/lib/api.js` (moved from `web/src/api.js`)
- Modify: `web/src/lib/search.js` (update import)
- Create: `web/src/lib/theme.js`
- Create: `web/src/lib/api.test.js` (moved from `web/src/api.test.js`)

- [ ] **Step 1: Move api.js to lib/api.js and remove the id mapping hack**

```js
// web/src/lib/api.js
const API_BASE = import.meta.env.VITE_API_BASE_URL || ''

export function buildProductsUrl({ query = '', storeId = '', stockStatus = '', limit = 200 } = {}) {
  const params = new URLSearchParams()
  const trimmedQuery = (query || '').trim()
  if (trimmedQuery) params.set('query', trimmedQuery)
  if (storeId) params.set('store_id', storeId)
  if (stockStatus) params.set('stock_status', stockStatus)
  params.set('limit', String(limit))
  return `${API_BASE}/products?${params}`
}

export async function fetchStores() {
  const response = await fetch(`${API_BASE}/stores`)
  if (!response.ok) throw new Error(`No se pudieron cargar las tiendas (${response.status})`)
  return response.json()
}

export async function fetchProducts(filters) {
  const response = await fetch(buildProductsUrl(filters))
  if (!response.ok) throw new Error(`No se pudieron cargar los productos (${response.status})`)
  return response.json()
}

export async function fetchProduct(productId) {
  const response = await fetch(`${API_BASE}/products/${productId}`)
  if (!response.ok) return null
  return response.json()
}

export function formatMoney(product) {
  if (product.price === null || product.price === undefined) return 'Consultar'
  return new Intl.NumberFormat('es-AR', {
    style: 'currency',
    currency: product.currency || 'ARS',
    maximumFractionDigits: 0,
  }).format(product.price)
}

export function stockLabel(status) {
  return (
    {
      in_stock: 'Con stock',
      out_of_stock: 'Sin stock',
      unknown: 'Sin dato',
      quote_only: 'Consultar',
    }[status] || status || 'Sin dato'
  )
}
```

- [ ] **Step 2: Update import in search.js**

In `web/src/lib/search.js`, change line 1:

```js
import { fetchProducts } from '$lib/api.js'
```

- [ ] **Step 3: Create theme.js**

```js
// web/src/lib/theme.js
export function getStoredTheme() {
  if (typeof localStorage === 'undefined') return 'light'
  const stored = localStorage.getItem('theme')
  if (stored) return stored
  if (typeof window !== 'undefined' && window.matchMedia('(prefers-color-scheme: dark)').matches) {
    return 'dark'
  }
  return 'light'
}

export function applyTheme(theme) {
  document.documentElement.setAttribute('data-theme', theme)
  localStorage.setItem('theme', theme)
}
```

- [ ] **Step 4: Move and update api.test.js**

```js
// web/src/lib/api.test.js
import { describe, expect, it } from 'vitest'
import { buildProductsUrl, formatMoney, stockLabel } from '$lib/api.js'

describe('api helpers', () => {
  it('builds a products URL with only active filters', () => {
    const url = buildProductsUrl({
      query: ' cable ',
      storeId: 'electrocity',
      stockStatus: '',
      limit: 50,
    })
    expect(url.toString()).toBe('/products?query=cable&store_id=electrocity&limit=50')
  })

  it('formats ARS price', () => {
    expect(formatMoney({ price: 2703, currency: 'ARS' })).toBe('$ 2.703')
  })

  it('returns Consultar for null price', () => {
    expect(formatMoney({ price: null, currency: 'ARS' })).toBe('Consultar')
  })

  it('maps stock statuses to Spanish labels', () => {
    expect(stockLabel('quote_only')).toBe('Consultar')
    expect(stockLabel('in_stock')).toBe('Con stock')
    expect(stockLabel('out_of_stock')).toBe('Sin stock')
    expect(stockLabel('unknown')).toBe('Sin dato')
  })
})
```

> Note: The URL assertion no longer includes `http://127.0.0.1:8000` because `API_BASE` is empty in the test environment. The old test expected the full URL because `VITE_API_BASE_URL` was set in the old Vite config. In SvelteKit tests the env var is not set, so the URL starts with `/products`.

- [ ] **Step 5: Delete old files**

```bash
rm web/src/api.js web/src/api.test.js
```

- [ ] **Step 6: Run tests**

```bash
cd web && npm test
```

Expected: all tests PASS.

- [ ] **Step 7: Commit**

```bash
git add web/src/lib/api.js web/src/lib/search.js web/src/lib/theme.js web/src/lib/api.test.js
git rm web/src/api.js web/src/api.test.js
git commit -m "refactor: move api.js to lib/, add fetchProduct, add theme.js"
```

---

## Task 5: Shared Components

**Files:**
- Create: `web/src/lib/components/ThemeToggle.svelte`
- Create: `web/src/lib/components/StockBadge.svelte`
- Create: `web/src/lib/components/StoreBadge.svelte`
- Create: `web/src/lib/components/ImageWithFallback.svelte`

These components have no tests (they are presentational). They are verified visually in later tasks.

- [ ] **Step 1: Create ThemeToggle.svelte**

```svelte
<!-- web/src/lib/components/ThemeToggle.svelte -->
<script>
  import { onMount } from 'svelte'
  import { getStoredTheme, applyTheme } from '$lib/theme.js'

  let dark = $state(false)

  onMount(() => {
    dark = getStoredTheme() === 'dark'
  })

  function toggle() {
    dark = !dark
    applyTheme(dark ? 'dark' : 'light')
  }
</script>

<button
  onclick={toggle}
  aria-label={dark ? 'Cambiar a modo claro' : 'Cambiar a modo oscuro'}
  style="background:none;border:none;cursor:pointer;padding:8px;border-radius:8px;display:flex;align-items:center;color:var(--text-secondary)"
>
  {#if dark}
    <!-- Sun icon -->
    <svg width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
      <circle cx="12" cy="12" r="4"/>
      <path stroke-linecap="round" d="M12 2v2M12 20v2M4.22 4.22l1.42 1.42M18.36 18.36l1.42 1.42M2 12h2M20 12h2M4.22 19.78l1.42-1.42M18.36 5.64l1.42-1.42"/>
    </svg>
  {:else}
    <!-- Moon icon -->
    <svg width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
      <path stroke-linecap="round" stroke-linejoin="round" d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/>
    </svg>
  {/if}
</button>
```

- [ ] **Step 2: Create StockBadge.svelte**

```svelte
<!-- web/src/lib/components/StockBadge.svelte -->
<script>
  let { status } = $props()

  const config = {
    in_stock: { label: 'Con stock', color: 'var(--stock-in)' },
    out_of_stock: { label: 'Sin stock', color: 'var(--stock-out)' },
    quote_only: { label: 'Consultar', color: 'var(--stock-quote)' },
    unknown: { label: 'Sin dato', color: 'var(--text-muted)' },
  }

  const { label, color } = config[status] ?? config.unknown
</script>

<span style="
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 3px 10px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 600;
  color: {color};
  background: color-mix(in srgb, {color} 12%, transparent);
  border: 1px solid color-mix(in srgb, {color} 30%, transparent);
  white-space: nowrap;
">
  <span style="width:6px;height:6px;border-radius:50%;background:{color};flex-shrink:0"></span>
  {label}
</span>
```

- [ ] **Step 3: Create StoreBadge.svelte**

```svelte
<!-- web/src/lib/components/StoreBadge.svelte -->
<script>
  import { STORE_COLORS, DEFAULT_STORE_COLOR } from '$lib/constants.js'

  let { storeId, storeName } = $props()

  const colors = STORE_COLORS[storeId] ?? DEFAULT_STORE_COLOR
</script>

<span style="
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 3px 10px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 600;
  color: {colors.text};
  background: {colors.bg};
  border: 1px solid {colors.border};
  white-space: nowrap;
">
  <span style="width:6px;height:6px;border-radius:50%;background:{colors.border};flex-shrink:0"></span>
  {storeName}
</span>
```

- [ ] **Step 4: Create ImageWithFallback.svelte**

```svelte
<!-- web/src/lib/components/ImageWithFallback.svelte -->
<script>
  let { src = null, alt = '', style = '' } = $props()
  let failed = $state(false)
</script>

{#if src && !failed}
  <img
    {src}
    {alt}
    {style}
    onerror={() => (failed = true)}
  />
{:else}
  <div
    {style}
    style:display="flex"
    style:align-items="center"
    style:justify-content="center"
    style:background="var(--border)"
    style:color="var(--text-muted)"
  >
    <!-- Image placeholder icon -->
    <svg width="32" height="32" fill="none" stroke="currentColor" stroke-width="1.5" viewBox="0 0 24 24">
      <rect x="3" y="3" width="18" height="18" rx="2" ry="2"/>
      <circle cx="8.5" cy="8.5" r="1.5"/>
      <polyline points="21 15 16 10 5 21"/>
    </svg>
  </div>
{/if}
```

- [ ] **Step 5: Commit**

```bash
git add web/src/lib/components/
git commit -m "feat: add ThemeToggle, StockBadge, StoreBadge, ImageWithFallback components"
```

---

## Task 6: Layout — Navbar and Footer

**Files:**
- Create: `web/src/routes/+layout.svelte`

- [ ] **Step 1: Create +layout.svelte**

```svelte
<!-- web/src/routes/+layout.svelte -->
<script>
  import '../app.css'
  import { page } from '$app/stores'
  import ThemeToggle from '$lib/components/ThemeToggle.svelte'

  let { children } = $props()

  const navLinks = [
    { href: '/', label: 'Inicio' },
    { href: '/buscar', label: 'Buscar' },
    { href: '/tiendas', label: 'Tiendas' },
  ]
</script>

<div style="min-height:100vh;display:flex;flex-direction:column">
  <header style="
    position: sticky; top: 0; z-index: 50;
    background: var(--surface);
    border-bottom: 1px solid var(--border);
    backdrop-filter: blur(8px);
  ">
    <nav style="
      max-width: 1280px; margin: 0 auto;
      padding: 0 24px;
      height: 60px;
      display: flex; align-items: center; gap: 32px;
    ">
      <a href="/" style="text-decoration:none;display:flex;align-items:center;gap:8px">
        <span style="
          width:32px;height:32px;border-radius:8px;
          background:var(--accent);
          display:flex;align-items:center;justify-content:center;
          flex-shrink:0;
        ">
          <svg width="18" height="18" fill="none" stroke="white" stroke-width="2" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" d="M21 21l-6-6m2-5a7 7 0 1 1-14 0 7 7 0 0 1 14 0z"/>
          </svg>
        </span>
        <span style="font-weight:800;font-size:16px;color:var(--text)">Find Materials</span>
      </a>

      <div style="display:flex;align-items:center;gap:4px;flex:1">
        {#each navLinks as link}
          <a
            href={link.href}
            style="
              padding: 6px 14px; border-radius: 8px;
              font-size: 14px; font-weight: 500;
              text-decoration: none;
              color: {$page.url.pathname === link.href ? 'var(--accent)' : 'var(--text-secondary)'};
              background: {$page.url.pathname === link.href ? 'color-mix(in srgb, var(--accent) 10%, transparent)' : 'transparent'};
              transition: background 150ms, color 150ms;
            "
          >
            {link.label}
          </a>
        {/each}
      </div>

      <ThemeToggle />
    </nav>
  </header>

  <main style="flex:1">
    {@render children()}
  </main>

  <footer style="
    border-top: 1px solid var(--border);
    background: var(--surface);
    padding: 24px;
    text-align: center;
    color: var(--text-muted);
    font-size: 13px;
    margin-top: auto;
  ">
    <p style="margin:0">Find Materials &copy; {new Date().getFullYear()} &mdash; Comparador de precios para profesionales</p>
  </footer>
</div>
```

- [ ] **Step 2: Verify layout renders**

```bash
cd web && npm run dev
```

Open `http://localhost:5173`. Expected: navbar with logo, three nav links, theme toggle, footer at bottom.

- [ ] **Step 3: Commit**

```bash
git add web/src/routes/+layout.svelte
git commit -m "feat: add shared layout with sticky navbar and footer"
```

---

## Task 7: Landing Page (/)

**Files:**
- Create: `web/src/routes/+page.svelte`

- [ ] **Step 1: Create landing page**

```svelte
<!-- web/src/routes/+page.svelte -->
<script>
  import { goto } from '$app/navigation'
  import { fetchStores } from '$lib/api.js'
  import { STORE_COLORS, DEFAULT_STORE_COLOR } from '$lib/constants.js'

  let query = $state('')
  let stores = $state([])

  async function loadStores() {
    try { stores = await fetchStores() } catch {}
  }

  $effect(() => { loadStores() })

  function handleSearch(e) {
    e.preventDefault()
    if (query.trim()) goto(`/buscar?q=${encodeURIComponent(query.trim())}`)
  }

  const categories = [
    { label: 'Cables', q: 'cable' },
    { label: 'Iluminación', q: 'lampara' },
    { label: 'Herramientas', q: 'herramienta' },
    { label: 'Pisos', q: 'piso' },
    { label: 'Interruptores', q: 'interruptor' },
    { label: 'Caños', q: 'caño' },
  ]

  const featuredStores = $derived(stores.slice(0, 3))
  const remainingCount = $derived(Math.max(0, stores.length - 3))
</script>

<svelte:head>
  <title>Find Materials — Comparador de precios</title>
</svelte:head>

<div style="max-width:1280px;margin:0 auto;padding:0 24px">

  <!-- Hero -->
  <section style="text-align:center;padding:80px 0 60px">
    <div style="
      display:inline-flex;align-items:center;gap:8px;
      padding:6px 16px;border-radius:999px;
      background:color-mix(in srgb,var(--accent) 10%,transparent);
      color:var(--accent);font-size:13px;font-weight:600;
      margin-bottom:24px;
    ">
      <span style="width:7px;height:7px;border-radius:50%;background:var(--accent);animation:pulse 2s infinite"></span>
      Precios actualizados en tiempo real
    </div>

    <h1 style="font-size:clamp(2rem,5vw,3.5rem);font-weight:900;line-height:1.15;color:var(--text);margin:0 0 20px">
      Compará precios de materiales<br>en todas las tiendas
    </h1>
    <p style="font-size:18px;color:var(--text-secondary);margin:0 0 40px;max-width:560px;margin-left:auto;margin-right:auto">
      10k+ productos. 8 tiendas. Un solo lugar.
    </p>

    <form onsubmit={handleSearch} style="display:flex;gap:12px;max-width:600px;margin:0 auto">
      <input
        bind:value={query}
        placeholder="Buscá cable, interruptor, cerámica..."
        style="
          flex:1;padding:14px 20px;border-radius:12px;
          border:2px solid var(--border);background:var(--surface);
          color:var(--text);font-size:16px;outline:none;
          transition:border-color 150ms;
        "
        onfocus="this.style.borderColor='var(--accent)'"
        onblur="this.style.borderColor='var(--border)'"
      />
      <button
        type="submit"
        style="
          padding:14px 28px;border-radius:12px;
          background:var(--accent);color:white;
          border:none;font-size:15px;font-weight:700;cursor:pointer;
          white-space:nowrap;transition:background 150ms;
        "
        onmouseenter="this.style.background='var(--accent-hover)'"
        onmouseleave="this.style.background='var(--accent)'"
      >
        Buscar
      </button>
    </form>

    <div style="display:flex;justify-content:center;gap:40px;margin-top:48px">
      {#each [['10k+','Productos'],['8','Tiendas'],['ARS','Moneda']] as [val, label]}
        <div style="text-align:center">
          <div style="font-size:28px;font-weight:900;color:var(--text)">{val}</div>
          <div style="font-size:13px;color:var(--text-muted)">{label}</div>
        </div>
      {/each}
    </div>
  </section>

  <!-- Tiendas disponibles -->
  {#if stores.length > 0}
    <section style="padding:40px 0">
      <h2 style="font-size:22px;font-weight:800;color:var(--text);margin:0 0 24px">Tiendas disponibles</h2>
      <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(220px,1fr));gap:16px">
        {#each featuredStores as store}
          {@const colors = STORE_COLORS[store.id] ?? DEFAULT_STORE_COLOR}
          <a href="/tiendas/{store.id}" style="
            display:block;text-decoration:none;
            background:var(--surface);border:1.5px solid var(--border);
            border-radius:14px;overflow:hidden;
            transition:box-shadow 150ms,transform 150ms;
          "
          onmouseenter="this.style.boxShadow='0 4px 24px color-mix(in srgb,var(--accent) 15%,transparent)';this.style.transform='translateY(-2px)'"
          onmouseleave="this.style.boxShadow='none';this.style.transform='none'"
          >
            <div style="height:4px;background:{colors.border}"></div>
            <div style="padding:20px">
              <div style="font-size:16px;font-weight:800;color:var(--text);margin-bottom:4px">{store.name}</div>
              <div style="font-size:12px;color:var(--text-muted);text-transform:capitalize">{store.platform}</div>
            </div>
          </a>
        {/each}

        {#if remainingCount > 0}
          <a href="/tiendas" style="
            display:flex;align-items:center;justify-content:center;
            text-decoration:none;
            background:var(--surface);border:1.5px dashed var(--border);
            border-radius:14px;padding:20px;
            font-size:14px;font-weight:600;color:var(--accent);
          ">
            Ver {remainingCount} tiendas más →
          </a>
        {/if}
      </div>
    </section>
  {/if}

  <!-- Categorías populares -->
  <section style="padding:40px 0 80px">
    <h2 style="font-size:22px;font-weight:800;color:var(--text);margin:0 0 24px">Categorías populares</h2>
    <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(140px,1fr));gap:12px">
      {#each categories as cat}
        <a href="/buscar?q={cat.q}" style="
          display:flex;flex-direction:column;align-items:center;justify-content:center;
          gap:8px;padding:20px 12px;
          text-decoration:none;
          background:var(--surface);border:1.5px solid var(--border);border-radius:14px;
          color:var(--text-secondary);font-size:14px;font-weight:600;
          transition:border-color 150ms,color 150ms;
        "
        onmouseenter="this.style.borderColor='var(--accent)';this.style.color='var(--accent)'"
        onmouseleave="this.style.borderColor='var(--border)';this.style.color='var(--text-secondary)'"
        >
          <svg width="24" height="24" fill="none" stroke="currentColor" stroke-width="1.7" viewBox="0 0 24 24">
            <rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/>
            <rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/>
          </svg>
          {cat.label}
        </a>
      {/each}
    </div>
  </section>
</div>

<style>
  @keyframes pulse {
    0%, 100% { opacity: 1 }
    50% { opacity: 0.4 }
  }
</style>
```

- [ ] **Step 2: Verify in browser**

```bash
cd web && npm run dev
```

Open `http://localhost:5173`. Check: hero renders, search bar works (navigates to `/buscar?q=...`), store cards appear, categories navigate to `/buscar?q=...`.

- [ ] **Step 3: Commit**

```bash
git add web/src/routes/+page.svelte
git commit -m "feat: add landing page with hero, store grid, and category shortcuts"
```

---

## Task 8: Search Page (/buscar)

**Files:**
- Create: `web/src/routes/buscar/+page.svelte`
- Create: `web/src/lib/components/ProductRow.svelte`
- Create: `web/src/lib/components/ProductCard.svelte`

- [ ] **Step 1: Create ProductRow.svelte**

```svelte
<!-- web/src/lib/components/ProductRow.svelte -->
<script>
  import StockBadge from './StockBadge.svelte'
  import StoreBadge from './StoreBadge.svelte'
  import { formatMoney } from '$lib/api.js'

  let { product, onCompareToggle, compareSelected } = $props()
</script>

<tr style="border-bottom:1px solid var(--border)">
  <td style="padding:12px 16px;max-width:320px">
    <div style="font-size:14px;font-weight:600;color:var(--text);line-height:1.3">{product.name}</div>
    {#if product.sku}
      <div style="font-size:12px;color:var(--text-muted);margin-top:2px">SKU: {product.sku}</div>
    {/if}
  </td>
  <td style="padding:12px 16px;white-space:nowrap">
    <StoreBadge storeId={product.store_id} storeName={product.store_id} />
  </td>
  <td style="padding:12px 16px;white-space:nowrap;font-size:15px;font-weight:700;color:var(--text)">
    {formatMoney(product)}
  </td>
  <td style="padding:12px 16px">
    <StockBadge status={product.stock_status} />
  </td>
  <td style="padding:12px 16px;white-space:nowrap">
    <div style="display:flex;align-items:center;gap:10px">
      <a
        href="/producto/{product.id}"
        style="padding:6px 14px;border-radius:8px;font-size:13px;font-weight:600;text-decoration:none;background:var(--accent);color:white"
      >
        Ver →
      </a>
      <input
        type="checkbox"
        checked={compareSelected}
        onchange={() => onCompareToggle(product)}
        style="width:16px;height:16px;cursor:pointer;accent-color:var(--accent)"
      />
    </div>
  </td>
</tr>
```

- [ ] **Step 2: Create ProductCard.svelte**

```svelte
<!-- web/src/lib/components/ProductCard.svelte -->
<script>
  import StockBadge from './StockBadge.svelte'
  import ImageWithFallback from './ImageWithFallback.svelte'
  import { formatMoney } from '$lib/api.js'

  let { product } = $props()
</script>

<div style="
  background:var(--surface);border:1.5px solid var(--border);
  border-radius:14px;overflow:hidden;
  transition:box-shadow 150ms,transform 150ms;
"
onmouseenter="this.style.boxShadow='0 4px 20px rgba(0,0,0,0.08)';this.style.transform='translateY(-2px)'"
onmouseleave="this.style.boxShadow='none';this.style.transform='none'"
>
  <div style="position:relative;aspect-ratio:1/1;overflow:hidden">
    <ImageWithFallback
      src={product.image_url}
      alt={product.name}
      style="width:100%;height:100%;object-fit:cover;transition:transform 300ms"
    />
    <div style="position:absolute;top:8px;left:8px">
      <StockBadge status={product.stock_status} />
    </div>
  </div>

  <div style="padding:14px">
    <div style="font-size:14px;font-weight:600;color:var(--text);line-height:1.3;margin-bottom:4px;
      display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden">
      {product.name}
    </div>
    {#if product.sku}
      <div style="font-size:11px;color:var(--text-muted);margin-bottom:10px">SKU: {product.sku}</div>
    {/if}
    <div style="display:flex;align-items:center;justify-content:space-between">
      <span style="font-size:16px;font-weight:800;color:var(--text)">{formatMoney(product)}</span>
      <a
        href="/producto/{product.id}"
        style="padding:6px 14px;border-radius:8px;font-size:13px;font-weight:600;text-decoration:none;background:var(--accent);color:white"
      >
        Ver →
      </a>
    </div>
  </div>
</div>
```

- [ ] **Step 3: Create search page**

```svelte
<!-- web/src/routes/buscar/+page.svelte -->
<script>
  import { page } from '$app/stores'
  import { goto } from '$app/navigation'
  import { onMount } from 'svelte'
  import { fetchStores } from '$lib/api.js'
  import { multiStoreFetch, sortProducts, debounce } from '$lib/search.js'
  import { STORE_COLORS, DEFAULT_STORE_COLOR } from '$lib/constants.js'
  import StockBadge from '$lib/components/StockBadge.svelte'
  import StoreBadge from '$lib/components/StoreBadge.svelte'
  import ProductRow from '$lib/components/ProductRow.svelte'
  import ProductCard from '$lib/components/ProductCard.svelte'
  import CompareBar from '$lib/components/CompareBar.svelte'

  let stores = $state([])
  let products = $state([])
  let loading = $state(false)
  let view = $state('table')
  let compareItems = $state([])

  // URL-synced filters
  let query = $state($page.url.searchParams.get('q') || '')
  let selectedStores = $state($page.url.searchParams.getAll('store'))
  let stockStatus = $state($page.url.searchParams.get('stock') || '')
  let sortBy = $state($page.url.searchParams.get('sort') || '')

  function syncUrl() {
    const params = new URLSearchParams()
    if (query) params.set('q', query)
    selectedStores.forEach(s => params.append('store', s))
    if (stockStatus) params.set('stock', stockStatus)
    if (sortBy) params.set('sort', sortBy)
    if (view !== 'table') params.set('view', view)
    goto(`/buscar?${params}`, { replaceState: true, noScroll: true })
  }

  async function runSearch() {
    loading = true
    try {
      const stores_to_query = selectedStores.length > 0 ? selectedStores : stores.map(s => s.id)
      products = await multiStoreFetch({ query, selectedStores: stores_to_query, stockStatus })
    } catch (e) {
      products = []
    } finally {
      loading = false
    }
  }

  const debouncedSearch = debounce(() => { syncUrl(); runSearch() }, 300)

  onMount(async () => {
    stores = await fetchStores()
    if (selectedStores.length === 0) selectedStores = stores.map(s => s.id)
    await runSearch()
  })

  $effect(() => {
    query; selectedStores; stockStatus; sortBy
    debouncedSearch()
  })

  const sorted = $derived(sortProducts(products, sortBy))

  function toggleStore(id) {
    selectedStores = selectedStores.includes(id)
      ? selectedStores.filter(s => s !== id)
      : [...selectedStores, id]
  }

  function toggleCompare(product) {
    compareItems = compareItems.find(p => p.id === product.id)
      ? compareItems.filter(p => p.id !== product.id)
      : [...compareItems, product]
  }

  function clearCompare() { compareItems = [] }
</script>

<svelte:head>
  <title>Buscar — Find Materials</title>
</svelte:head>

<div style="max-width:1280px;margin:0 auto;padding:24px;display:flex;gap:28px;align-items:flex-start">

  <!-- Sidebar -->
  <aside style="
    width:240px;flex-shrink:0;position:sticky;top:80px;
    background:var(--surface);border:1.5px solid var(--border);
    border-radius:14px;padding:20px;
  ">
    <h3 style="margin:0 0 16px;font-size:14px;font-weight:700;color:var(--text)">Tiendas</h3>
    {#each stores as store}
      {@const colors = STORE_COLORS[store.id] ?? DEFAULT_STORE_COLOR}
      <label style="display:flex;align-items:center;gap:10px;margin-bottom:10px;cursor:pointer">
        <input
          type="checkbox"
          checked={selectedStores.includes(store.id)}
          onchange={() => toggleStore(store.id)}
          style="accent-color:{colors.border};width:15px;height:15px"
        />
        <span style="width:8px;height:8px;border-radius:50%;background:{colors.border};flex-shrink:0"></span>
        <span style="font-size:13px;color:var(--text);font-weight:500">{store.name}</span>
      </label>
    {/each}

    <hr style="border:none;border-top:1px solid var(--border);margin:16px 0" />

    <h3 style="margin:0 0 12px;font-size:14px;font-weight:700;color:var(--text)">Stock</h3>
    {#each [['','Todos'],['in_stock','Con stock'],['out_of_stock','Sin stock'],['quote_only','Consultar']] as [val, label]}
      <button
        onclick={() => stockStatus = val}
        style="
          display:block;width:100%;text-align:left;
          padding:7px 12px;border-radius:8px;border:none;cursor:pointer;
          font-size:13px;font-weight:500;margin-bottom:4px;
          background:{stockStatus === val ? 'color-mix(in srgb,var(--accent) 12%,transparent)' : 'transparent'};
          color:{stockStatus === val ? 'var(--accent)' : 'var(--text-secondary)'};
        "
      >
        {label}
      </button>
    {/each}
  </aside>

  <!-- Main content -->
  <div style="flex:1;min-width:0">

    <!-- Search bar -->
    <div style="margin-bottom:20px">
      <input
        bind:value={query}
        placeholder="Buscá cable, interruptor, cerámica..."
        style="
          width:100%;padding:12px 18px;border-radius:10px;
          border:2px solid var(--border);background:var(--surface);
          color:var(--text);font-size:15px;outline:none;box-sizing:border-box;
          transition:border-color 150ms;
        "
        onfocus="this.style.borderColor='var(--accent)'"
        onblur="this.style.borderColor='var(--border)'"
      />
    </div>

    <!-- Results header -->
    <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:16px;flex-wrap:wrap;gap:12px">
      <div style="font-size:14px;color:var(--text-secondary)">
        {#if loading}
          Buscando...
        {:else}
          <strong style="color:var(--text)">{sorted.length}</strong> resultados
          {#if query}<span> para "<strong style="color:var(--text)">{query}</strong>"</span>{/if}
        {/if}
      </div>
      <div style="display:flex;align-items:center;gap:12px">
        <select
          bind:value={sortBy}
          style="padding:7px 12px;border-radius:8px;border:1.5px solid var(--border);background:var(--surface);color:var(--text);font-size:13px;cursor:pointer"
        >
          <option value="">Más reciente</option>
          <option value="price_asc">Precio: menor a mayor</option>
          <option value="price_desc">Precio: mayor a menor</option>
          <option value="name_asc">Nombre A-Z</option>
        </select>

        <div style="display:flex;border:1.5px solid var(--border);border-radius:8px;overflow:hidden">
          {#each [['table','tabla'],['grid','grilla']] as [v, label]}
            <button
              onclick={() => view = v}
              style="
                padding:7px 12px;border:none;cursor:pointer;font-size:13px;font-weight:500;
                background:{view === v ? 'var(--accent)' : 'var(--surface)'};
                color:{view === v ? 'white' : 'var(--text-secondary)'};
              "
            >
              {label}
            </button>
          {/each}
        </div>
      </div>
    </div>

    <!-- Results -->
    {#if loading}
      <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:16px">
        {#each Array(8) as _}
          <div style="height:260px;background:var(--border);border-radius:14px;animation:shimmer 1.5s infinite alternate"></div>
        {/each}
      </div>
    {:else if sorted.length === 0}
      <div style="text-align:center;padding:80px 0;color:var(--text-muted)">
        <svg width="48" height="48" fill="none" stroke="currentColor" stroke-width="1.5" viewBox="0 0 24 24" style="margin:0 auto 16px;display:block">
          <path stroke-linecap="round" stroke-linejoin="round" d="M21 21l-6-6m2-5a7 7 0 1 1-14 0 7 7 0 0 1 14 0z"/>
        </svg>
        <p style="margin:0;font-size:16px">Sin resultados para esa búsqueda</p>
      </div>
    {:else if view === 'table'}
      <div style="background:var(--surface);border:1.5px solid var(--border);border-radius:14px;overflow:hidden">
        <table style="width:100%;border-collapse:collapse">
          <thead>
            <tr style="border-bottom:1.5px solid var(--border);background:var(--bg)">
              {#each ['Producto','Tienda','Precio','Stock','Acciones'] as col}
                <th style="padding:12px 16px;text-align:left;font-size:12px;font-weight:700;color:var(--text-secondary);text-transform:uppercase;letter-spacing:0.5px">{col}</th>
              {/each}
            </tr>
          </thead>
          <tbody>
            {#each sorted as product (product.id)}
              <ProductRow
                {product}
                onCompareToggle={toggleCompare}
                compareSelected={!!compareItems.find(p => p.id === product.id)}
              />
            {/each}
          </tbody>
        </table>
      </div>
    {:else}
      <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:16px">
        {#each sorted as product (product.id)}
          <ProductCard {product} />
        {/each}
      </div>
    {/if}
  </div>
</div>

{#if compareItems.length > 0}
  <CompareBar items={compareItems} onClear={clearCompare} />
{/if}

<style>
  @keyframes shimmer {
    from { opacity: 0.5 }
    to { opacity: 1 }
  }
</style>
```

- [ ] **Step 4: Verify in browser**

Open `http://localhost:5173/buscar`. Check: sidebar filters work, URL updates on filter change, table and grid views toggle, skeleton loaders appear on load, empty state renders when no results.

- [ ] **Step 5: Commit**

```bash
git add web/src/routes/buscar/+page.svelte web/src/lib/components/ProductRow.svelte web/src/lib/components/ProductCard.svelte
git commit -m "feat: add search page with sidebar filters, table/grid view, URL state"
```

---

## Task 9: Compare Bar and Drawer

**Files:**
- Create: `web/src/lib/components/CompareBar.svelte`
- Create: `web/src/lib/components/CompareDrawer.svelte`

- [ ] **Step 1: Create CompareDrawer.svelte**

```svelte
<!-- web/src/lib/components/CompareDrawer.svelte -->
<script>
  import { formatMoney } from '$lib/api.js'
  import StockBadge from './StockBadge.svelte'

  let { items, onClose } = $props()
</script>

<!-- Backdrop -->
<div
  onclick={onClose}
  style="position:fixed;inset:0;background:rgba(0,0,0,0.4);z-index:90;backdrop-filter:blur(2px)"
></div>

<!-- Drawer -->
<div style="
  position:fixed;right:0;top:0;bottom:0;width:min(560px,100vw);
  background:var(--surface);border-left:1.5px solid var(--border);
  z-index:91;overflow-y:auto;padding:28px;
  display:flex;flex-direction:column;gap:20px;
">
  <div style="display:flex;justify-content:space-between;align-items:center">
    <h2 style="margin:0;font-size:20px;font-weight:800;color:var(--text)">Comparar productos</h2>
    <button
      onclick={onClose}
      style="background:none;border:none;cursor:pointer;color:var(--text-muted);padding:4px"
    >
      <svg width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
        <line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/>
      </svg>
    </button>
  </div>

  {#each items as product}
    <div style="background:var(--bg);border:1.5px solid var(--border);border-radius:12px;padding:16px">
      <div style="font-size:15px;font-weight:700;color:var(--text);margin-bottom:8px">{product.name}</div>
      <div style="display:flex;align-items:center;justify-content:space-between">
        <span style="font-size:20px;font-weight:900;color:var(--text)">{formatMoney(product)}</span>
        <StockBadge status={product.stock_status} />
      </div>
      {#if product.sku}
        <div style="font-size:12px;color:var(--text-muted);margin-top:6px">SKU: {product.sku}</div>
      {/if}
      <a
        href={product.source_url}
        target="_blank"
        rel="noopener"
        style="display:inline-block;margin-top:10px;font-size:13px;font-weight:600;color:var(--accent);text-decoration:none"
      >
        Ver en tienda →
      </a>
    </div>
  {/each}
</div>
```

- [ ] **Step 2: Create CompareBar.svelte**

```svelte
<!-- web/src/lib/components/CompareBar.svelte -->
<script>
  import CompareDrawer from './CompareDrawer.svelte'

  let { items, onClear } = $props()
  let drawerOpen = $state(false)

  function openDrawer() { if (items.length >= 2) drawerOpen = true }
  function closeDrawer() { drawerOpen = false }
</script>

<div style="
  position:fixed;bottom:24px;left:50%;transform:translateX(-50%);
  z-index:80;display:flex;align-items:center;gap:12px;
  background:var(--text);color:var(--bg);
  padding:12px 20px;border-radius:16px;
  box-shadow:0 8px 32px rgba(0,0,0,0.25);
  font-size:14px;
">
  <span style="font-weight:700">{items.length} seleccionado{items.length !== 1 ? 's' : ''}</span>
  <span style="color:var(--text-muted);font-size:12px">
    {items.slice(0,2).map(p => p.name.slice(0,20)).join(', ')}{items.length > 2 ? '...' : ''}
  </span>
  <button
    onclick={openDrawer}
    disabled={items.length < 2}
    style="
      padding:8px 18px;border-radius:10px;border:none;cursor:{items.length < 2 ? 'not-allowed' : 'pointer'};
      background:var(--accent);color:white;font-size:13px;font-weight:700;
      opacity:{items.length < 2 ? '0.5' : '1'};
    "
  >
    Comparar {items.length} →
  </button>
  <button
    onclick={onClear}
    style="background:none;border:none;cursor:pointer;color:var(--text-muted);padding:4px"
  >
    <svg width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
      <line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/>
    </svg>
  </button>
</div>

{#if drawerOpen}
  <CompareDrawer {items} onClose={closeDrawer} />
{/if}
```

- [ ] **Step 3: Verify compare flow in browser**

Open `/buscar`, click compare checkboxes on 2+ products. Expected: floating bar appears at bottom, "Comparar N →" button becomes active, clicking it opens the drawer with product cards.

- [ ] **Step 4: Commit**

```bash
git add web/src/lib/components/CompareBar.svelte web/src/lib/components/CompareDrawer.svelte
git commit -m "feat: add compare bar and drawer for side-by-side product comparison"
```

---

## Task 10: Store Directory (/tiendas)

**Files:**
- Create: `web/src/routes/tiendas/+page.svelte`
- Create: `web/src/lib/components/StoreCard.svelte`

- [ ] **Step 1: Create StoreCard.svelte**

```svelte
<!-- web/src/lib/components/StoreCard.svelte -->
<script>
  import { STORE_COLORS, DEFAULT_STORE_COLOR } from '$lib/constants.js'

  let { store } = $props()

  const colors = STORE_COLORS[store.id] ?? DEFAULT_STORE_COLOR
  const initials = store.name.split(' ').map(w => w[0]).join('').slice(0, 2).toUpperCase()
  let logoFailed = $state(false)
</script>

<a href="/tiendas/{store.id}" style="display:block;text-decoration:none">
  <div style="
    background:var(--surface);border:1.5px solid var(--border);
    border-radius:14px;overflow:hidden;
    transition:box-shadow 150ms,transform 150ms;
  "
  onmouseenter="this.style.boxShadow='0 4px 24px rgba(0,0,0,0.08)';this.style.transform='translateY(-2px)'"
  onmouseleave="this.style.boxShadow='none';this.style.transform='none'"
  >
    <div style="height:4px;background:{colors.border}"></div>
    <div style="padding:20px">
      <div style="display:flex;align-items:center;gap:12px;margin-bottom:14px">
        <div style="
          width:48px;height:48px;border-radius:11px;
          background:{colors.bg};border:1.5px solid {colors.border};
          overflow:hidden;display:flex;align-items:center;justify-content:center;padding:6px;
          flex-shrink:0;
        ">
          {#if store.logo_url && !logoFailed}
            <img
              src={store.logo_url}
              alt={store.name}
              style="width:100%;height:100%;object-fit:contain;display:block"
              onerror={() => logoFailed = true}
            />
          {:else}
            <span style="font-size:13px;font-weight:900;color:{colors.text}">{initials}</span>
          {/if}
        </div>
        <div>
          <div style="font-size:16px;font-weight:800;color:var(--text)">{store.name}</div>
          <div style="font-size:12px;color:var(--text-muted);text-transform:capitalize">{store.platform}</div>
        </div>
      </div>
    </div>
    <div style="padding:12px 20px;border-top:1px solid var(--border);display:flex;justify-content:space-between;align-items:center;background:var(--bg)">
      <span style="
        font-size:11px;color:var(--text-muted);
        background:var(--border);padding:3px 9px;border-radius:999px;font-weight:600;
        text-transform:capitalize;
      ">{store.platform}</span>
      <span style="font-size:12px;font-weight:700;color:var(--accent)">Ver tienda →</span>
    </div>
  </div>
</a>
```

- [ ] **Step 2: Create store directory page**

```svelte
<!-- web/src/routes/tiendas/+page.svelte -->
<script>
  import { onMount } from 'svelte'
  import { fetchStores } from '$lib/api.js'
  import StoreCard from '$lib/components/StoreCard.svelte'

  let stores = $state([])

  onMount(async () => {
    try { stores = await fetchStores() } catch {}
  })
</script>

<svelte:head>
  <title>Tiendas — Find Materials</title>
</svelte:head>

<div style="max-width:1280px;margin:0 auto;padding:40px 24px">
  <div style="margin-bottom:32px">
    <h1 style="font-size:28px;font-weight:900;color:var(--text);margin:0 0 8px">Tiendas</h1>
    <p style="font-size:15px;color:var(--text-secondary);margin:0">{stores.length} tiendas integradas</p>
  </div>

  {#if stores.length === 0}
    <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:20px">
      {#each Array(6) as _}
        <div style="height:160px;background:var(--border);border-radius:14px;animation:shimmer 1.5s infinite alternate"></div>
      {/each}
    </div>
  {:else}
    <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:20px">
      {#each stores as store}
        <StoreCard {store} />
      {/each}
    </div>
  {/if}
</div>

<style>
  @keyframes shimmer {
    from { opacity: 0.5 }
    to { opacity: 1 }
  }
</style>
```

- [ ] **Step 3: Verify in browser**

Open `http://localhost:5173/tiendas`. Expected: grid of store cards with colored top bars, logos (or initials fallback), platform badges. Clicking a card navigates to `/tiendas/{id}`.

- [ ] **Step 4: Commit**

```bash
git add web/src/routes/tiendas/+page.svelte web/src/lib/components/StoreCard.svelte
git commit -m "feat: add store directory page with StoreCard grid"
```

---

## Task 11: Store Vitrina (/tiendas/[id])

**Files:**
- Create: `web/src/routes/tiendas/[id]/+page.svelte`

- [ ] **Step 1: Create store vitrina page**

```svelte
<!-- web/src/routes/tiendas/[id]/+page.svelte -->
<script>
  import { page } from '$app/stores'
  import { onMount } from 'svelte'
  import { fetchStores, fetchProducts, formatMoney } from '$lib/api.js'
  import { sortProducts } from '$lib/search.js'
  import { STORE_COLORS, DEFAULT_STORE_COLOR } from '$lib/constants.js'
  import StockBadge from '$lib/components/StockBadge.svelte'
  import ImageWithFallback from '$lib/components/ImageWithFallback.svelte'

  const storeId = $page.params.id
  let store = $state(null)
  let products = $state([])
  let loading = $state(true)
  let query = $state('')
  let stockStatus = $state('')
  let sortBy = $state('')
  let logoFailed = $state(false)

  const colors = $derived(store ? (STORE_COLORS[store.id] ?? DEFAULT_STORE_COLOR) : DEFAULT_STORE_COLOR)
  const initials = $derived(store ? store.name.split(' ').map(w => w[0]).join('').slice(0, 2).toUpperCase() : '')

  const filtered = $derived(
    sortProducts(
      products.filter(p => {
        const matchesQuery = !query || p.name.toLowerCase().includes(query.toLowerCase()) || (p.sku || '').toLowerCase().includes(query.toLowerCase())
        const matchesStock = !stockStatus || p.stock_status === stockStatus
        return matchesQuery && matchesStock
      }),
      sortBy
    )
  )

  onMount(async () => {
    try {
      const [stores, prods] = await Promise.all([
        fetchStores(),
        fetchProducts({ storeId, limit: 10000 }),
      ])
      store = stores.find(s => s.id === storeId) ?? null
      products = prods
    } catch {}
    loading = false
  })
</script>

<svelte:head>
  <title>{store?.name ?? storeId} — Find Materials</title>
</svelte:head>

<!-- Store header -->
{#if store}
  <div style="border-top:4px solid {colors.border};background:var(--surface);border-bottom:1.5px solid var(--border)">
    <div style="max-width:1280px;margin:0 auto;padding:32px 24px;display:flex;align-items:center;gap:24px;flex-wrap:wrap">
      <div style="
        width:72px;height:72px;border-radius:16px;
        background:{colors.bg};border:1.5px solid {colors.border};
        overflow:hidden;display:flex;align-items:center;justify-content:center;padding:8px;
        flex-shrink:0;
      ">
        {#if store.logo_url && !logoFailed}
          <img
            src={store.logo_url}
            alt={store.name}
            style="width:100%;height:100%;object-fit:contain"
            onerror={() => logoFailed = true}
          />
        {:else}
          <span style="font-size:20px;font-weight:900;color:{colors.text}">{initials}</span>
        {/if}
      </div>

      <div style="flex:1;min-width:200px">
        <div style="display:flex;align-items:center;gap:10px;margin-bottom:4px">
          <h1 style="margin:0;font-size:24px;font-weight:900;color:var(--text)">{store.name}</h1>
          <span style="
            padding:3px 10px;border-radius:999px;font-size:11px;font-weight:700;
            color:{colors.text};background:{colors.bg};border:1px solid {colors.border};
          ">Verificada</span>
        </div>
        <div style="font-size:14px;color:var(--text-secondary);text-transform:capitalize">{store.platform}</div>
      </div>

      <div style="display:flex;gap:28px">
        <div style="text-align:center">
          <div style="font-size:20px;font-weight:900;color:var(--text)">{products.length}</div>
          <div style="font-size:12px;color:var(--text-muted)">Productos</div>
        </div>
      </div>

      <a
        href={store.base_url}
        target="_blank"
        rel="noopener"
        style="
          padding:10px 22px;border-radius:10px;
          background:var(--accent);color:white;
          text-decoration:none;font-size:14px;font-weight:700;
        "
      >
        Visitar tienda →
      </a>
    </div>
  </div>
{/if}

<div style="max-width:1280px;margin:0 auto;padding:28px 24px">

  <!-- Filters bar -->
  <div style="display:flex;align-items:center;gap:12px;margin-bottom:24px;flex-wrap:wrap">
    <input
      bind:value={query}
      placeholder="Buscar en esta tienda..."
      style="
        flex:1;min-width:200px;max-width:400px;
        padding:10px 16px;border-radius:10px;
        border:1.5px solid var(--border);background:var(--surface);
        color:var(--text);font-size:14px;outline:none;
      "
      onfocus="this.style.borderColor='var(--accent)'"
      onblur="this.style.borderColor='var(--border)'"
    />

    {#each [['','Todos'],['in_stock','Con stock'],['out_of_stock','Sin stock'],['quote_only','Consultar']] as [val, label]}
      <button
        onclick={() => stockStatus = val}
        style="
          padding:8px 16px;border-radius:8px;border:1.5px solid {stockStatus === val ? colors.border : 'var(--border)'};
          background:{stockStatus === val ? colors.bg : 'var(--surface)'};
          color:{stockStatus === val ? colors.text : 'var(--text-secondary)'};
          font-size:13px;font-weight:600;cursor:pointer;
        "
      >
        {label}
      </button>
    {/each}

    <select
      bind:value={sortBy}
      style="padding:9px 12px;border-radius:8px;border:1.5px solid var(--border);background:var(--surface);color:var(--text);font-size:13px;cursor:pointer;margin-left:auto"
    >
      <option value="">Más reciente</option>
      <option value="price_asc">Precio: menor a mayor</option>
      <option value="price_desc">Precio: mayor a menor</option>
      <option value="name_asc">Nombre A-Z</option>
    </select>
  </div>

  <div style="font-size:14px;color:var(--text-muted);margin-bottom:20px">{filtered.length} productos</div>

  <!-- Product grid -->
  {#if loading}
    <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:16px">
      {#each Array(12) as _}
        <div style="height:280px;background:var(--border);border-radius:14px;animation:shimmer 1.5s infinite alternate"></div>
      {/each}
    </div>
  {:else if filtered.length === 0}
    <div style="text-align:center;padding:80px 0;color:var(--text-muted)">Sin resultados</div>
  {:else}
    <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:16px">
      {#each filtered as product (product.id)}
        <a href="/producto/{product.id}" style="display:block;text-decoration:none">
          <div style="
            background:var(--surface);border:1.5px solid var(--border);
            border-radius:14px;overflow:hidden;
            transition:box-shadow 150ms,transform 150ms,border-color 150ms;
          "
          onmouseenter="this.style.boxShadow='0 4px 20px rgba(0,0,0,0.08)';this.style.transform='translateY(-2px)';this.style.borderTopColor='{colors.border}'"
          onmouseleave="this.style.boxShadow='none';this.style.transform='none';this.style.borderTopColor='var(--border)'"
          >
            <div style="position:relative;aspect-ratio:1/1;overflow:hidden;background:var(--bg)">
              <ImageWithFallback
                src={product.image_url}
                alt={product.name}
                style="width:100%;height:100%;object-fit:cover;transition:transform 300ms"
              />
              <div style="position:absolute;top:8px;left:8px">
                <StockBadge status={product.stock_status} />
              </div>
            </div>
            <div style="padding:14px">
              <div style="font-size:13px;font-weight:600;color:var(--text);line-height:1.3;margin-bottom:4px;
                display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden">
                {product.name}
              </div>
              {#if product.sku}
                <div style="font-size:11px;color:var(--text-muted);margin-bottom:8px">SKU: {product.sku}</div>
              {/if}
              <div style="font-size:15px;font-weight:800;color:var(--text)">{formatMoney(product)}</div>
            </div>
          </div>
        </a>
      {/each}
    </div>
  {/if}
</div>

<style>
  @keyframes shimmer {
    from { opacity: 0.5 }
    to { opacity: 1 }
  }
</style>
```

- [ ] **Step 2: Verify in browser**

Open `http://localhost:5173/tiendas/cruzzolin` (or any valid store id). Expected: store header with logo/initials, colored accent bar, product grid with images, stock filter pills styled with store color.

- [ ] **Step 3: Commit**

```bash
git add web/src/routes/tiendas/[id]/+page.svelte
git commit -m "feat: add store vitrina page with product grid and store branding"
```

---

## Task 12: Product Detail (/producto/[id])

**Files:**
- Create: `web/src/routes/producto/[id]/+page.svelte`

- [ ] **Step 1: Create product detail page**

```svelte
<!-- web/src/routes/producto/[id]/+page.svelte -->
<script>
  import { page } from '$app/stores'
  import { onMount } from 'svelte'
  import { fetchProduct, fetchProducts, fetchStores, formatMoney } from '$lib/api.js'
  import { STORE_COLORS, DEFAULT_STORE_COLOR } from '$lib/constants.js'
  import StockBadge from '$lib/components/StockBadge.svelte'
  import StoreBadge from '$lib/components/StoreBadge.svelte'
  import ImageWithFallback from '$lib/components/ImageWithFallback.svelte'

  const productId = $page.params.id
  let product = $state(null)
  let stores = $state([])
  let otherListings = $state([])
  let loading = $state(true)

  const storeColors = $derived(product ? (STORE_COLORS[product.store_id] ?? DEFAULT_STORE_COLOR) : DEFAULT_STORE_COLOR)

  function findOtherListings(primary, allProducts) {
    if (!primary) return []
    return allProducts.filter(p => {
      if (p.id === primary.id) return false
      if (primary.sku && p.sku && primary.sku.toLowerCase() === p.sku.toLowerCase()) return true
      return p.name.toLowerCase() === primary.name.toLowerCase()
    })
  }

  const cheapest = $derived(
    otherListings.length > 0
      ? [...otherListings, product].filter(p => p.price !== null).sort((a, b) => a.price - b.price)[0]
      : null
  )

  onMount(async () => {
    try {
      const [p, storeList] = await Promise.all([fetchProduct(productId), fetchStores()])
      product = p
      stores = storeList
      if (p) {
        const allProducts = await fetchProducts({ query: p.name.split(' ').slice(0, 3).join(' '), limit: 200 })
        otherListings = findOtherListings(p, allProducts)
      }
    } catch {}
    loading = false
  })

  function storeName(storeId) {
    return stores.find(s => s.id === storeId)?.name ?? storeId
  }
</script>

<svelte:head>
  <title>{product?.name ?? 'Producto'} — Find Materials</title>
</svelte:head>

<div style="max-width:1280px;margin:0 auto;padding:24px">

  <!-- Breadcrumb -->
  <nav style="font-size:13px;color:var(--text-muted);margin-bottom:24px;display:flex;gap:8px;align-items:center">
    <a href="/" style="color:var(--text-muted);text-decoration:none">Inicio</a>
    <span>/</span>
    <a href="/buscar" style="color:var(--text-muted);text-decoration:none">Buscar</a>
    {#if product}
      <span>/</span>
      <a href="/tiendas/{product.store_id}" style="color:var(--text-muted);text-decoration:none">{storeName(product.store_id)}</a>
      <span>/</span>
      <span style="color:var(--text)">{product.name.slice(0, 50)}{product.name.length > 50 ? '...' : ''}</span>
    {/if}
  </nav>

  {#if loading}
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:40px">
      <div style="aspect-ratio:1/1;background:var(--border);border-radius:16px;animation:shimmer 1.5s infinite alternate"></div>
      <div style="display:flex;flex-direction:column;gap:16px">
        {#each [40, 24, 60, 80, 40] as h}
          <div style="height:{h}px;background:var(--border);border-radius:8px;animation:shimmer 1.5s infinite alternate"></div>
        {/each}
      </div>
    </div>
  {:else if !product}
    <div style="text-align:center;padding:80px 0;color:var(--text-muted)">
      <p>Producto no encontrado.</p>
      <a href="/buscar" style="color:var(--accent)">Volver a la búsqueda</a>
    </div>
  {:else}
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:40px;align-items:start">

      <!-- Image column -->
      <div style="position:relative">
        <div style="aspect-ratio:1/1;border-radius:16px;overflow:hidden;background:var(--surface);border:1.5px solid var(--border)">
          <ImageWithFallback
            src={product.image_url}
            alt={product.name}
            style="width:100%;height:100%;object-fit:cover"
          />
        </div>
        <div style="position:absolute;bottom:16px;left:16px">
          <StoreBadge storeId={product.store_id} storeName={storeName(product.store_id)} />
        </div>
      </div>

      <!-- Info column -->
      <div>
        <div style="display:flex;gap:8px;margin-bottom:16px;flex-wrap:wrap">
          <StockBadge status={product.stock_status} />
          <StoreBadge storeId={product.store_id} storeName={storeName(product.store_id)} />
          {#if product.category}
            <span style="padding:3px 10px;border-radius:999px;font-size:12px;font-weight:600;background:var(--border);color:var(--text-secondary)">{product.category}</span>
          {/if}
        </div>

        <h1 style="font-size:clamp(1.4rem,3vw,2rem);font-weight:900;color:var(--text);margin:0 0 8px;line-height:1.2">{product.name}</h1>

        {#if product.sku}
          <p style="font-size:13px;color:var(--text-muted);margin:0 0 4px">SKU: {product.sku}</p>
        {/if}
        {#if product.brand}
          <p style="font-size:13px;color:var(--text-secondary);margin:0 0 20px">Marca: <strong>{product.brand}</strong></p>
        {/if}

        <div style="margin:24px 0">
          <div style="font-size:36px;font-weight:900;color:var(--text)">{formatMoney(product)}</div>
          <div style="font-size:12px;color:var(--text-muted);margin-top:4px">
            Actualizado: {new Date(product.scraped_at).toLocaleString('es-AR')}
          </div>
        </div>

        <div style="display:flex;gap:12px;flex-wrap:wrap">
          <a
            href={product.source_url}
            target="_blank"
            rel="noopener"
            style="
              padding:12px 24px;border-radius:10px;
              background:var(--accent);color:white;
              text-decoration:none;font-size:14px;font-weight:700;
            "
          >
            Ver en {storeName(product.store_id)} →
          </a>
          <a
            href="/buscar?q={encodeURIComponent(product.name.split(' ').slice(0,4).join(' '))}"
            style="
              padding:12px 24px;border-radius:10px;
              border:1.5px solid var(--border);background:var(--surface);
              color:var(--text);text-decoration:none;font-size:14px;font-weight:600;
            "
          >
            Buscar similares
          </a>
        </div>
      </div>
    </div>

    <!-- Other stores section -->
    {#if otherListings.length > 0}
      <div style="margin-top:56px">
        <h2 style="font-size:20px;font-weight:800;color:var(--text);margin:0 0 20px">
          Este producto en otras tiendas
        </h2>
        <div style="background:var(--surface);border:1.5px solid var(--border);border-radius:14px;overflow:hidden">
          {#each otherListings as listing}
            {@const isLowest = cheapest && listing.id === cheapest.id && listing.price !== null}
            {@const colors = STORE_COLORS[listing.store_id] ?? DEFAULT_STORE_COLOR}
            <a
              href={listing.source_url}
              target="_blank"
              rel="noopener"
              style="
                display:flex;align-items:center;gap:16px;padding:16px 20px;
                text-decoration:none;border-bottom:1px solid var(--border);
                transition:background 150ms;
              "
              onmouseenter="this.style.background='var(--bg)'"
              onmouseleave="this.style.background='transparent'"
            >
              <span style="width:10px;height:10px;border-radius:50%;background:{colors.border};flex-shrink:0"></span>
              <span style="flex:1;font-size:14px;font-weight:600;color:var(--text)">{storeName(listing.store_id)}</span>
              {#if isLowest}
                <span style="
                  padding:2px 8px;border-radius:999px;font-size:11px;font-weight:700;
                  background:color-mix(in srgb,var(--stock-in) 15%,transparent);
                  color:var(--stock-in);
                ">Más barato</span>
              {/if}
              <span style="font-size:15px;font-weight:700;color:var(--text)">{formatMoney(listing)}</span>
              <StockBadge status={listing.stock_status} />
            </a>
          {/each}
        </div>
      </div>
    {/if}
  {/if}
</div>

<style>
  @keyframes shimmer {
    from { opacity: 0.5 }
    to { opacity: 1 }
  }

  @media (max-width: 640px) {
    div[style*="grid-template-columns:1fr 1fr"] {
      grid-template-columns: 1fr !important;
    }
  }
</style>
```

- [ ] **Step 2: Verify in browser**

Navigate to a product from `/buscar`. Expected: breadcrumb, 2-column layout, image with fallback, price block, "Ver en tienda" button, "other stores" section (if matches found).

- [ ] **Step 3: Commit**

```bash
git add web/src/routes/producto/[id]/+page.svelte
git commit -m "feat: add product detail page with cross-store price comparison"
```

---

## Task 13: Mobile Responsiveness

**Files:**
- Modify: `web/src/routes/+layout.svelte` — hamburger menu on small screens
- Modify: `web/src/routes/buscar/+page.svelte` — sidebar becomes sheet on mobile

- [ ] **Step 1: Add mobile navbar to layout**

In `web/src/routes/+layout.svelte`, add a mobile menu. Replace the `<header>` block with:

```svelte
<script>
  // ... existing imports
  let mobileMenuOpen = $state(false)
</script>

<header style="position:sticky;top:0;z-index:50;background:var(--surface);border-bottom:1px solid var(--border)">
  <nav style="max-width:1280px;margin:0 auto;padding:0 24px;height:60px;display:flex;align-items:center;gap:32px">
    <a href="/" style="text-decoration:none;display:flex;align-items:center;gap:8px">
      <span style="width:32px;height:32px;border-radius:8px;background:var(--accent);display:flex;align-items:center;justify-content:center;flex-shrink:0">
        <svg width="18" height="18" fill="none" stroke="white" stroke-width="2" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" d="M21 21l-6-6m2-5a7 7 0 1 1-14 0 7 7 0 0 1 14 0z"/>
        </svg>
      </span>
      <span style="font-weight:800;font-size:16px;color:var(--text)">Find Materials</span>
    </a>

    <!-- Desktop links -->
    <div class="desktop-nav" style="display:flex;align-items:center;gap:4px;flex:1">
      {#each navLinks as link}
        <a href={link.href} style="padding:6px 14px;border-radius:8px;font-size:14px;font-weight:500;text-decoration:none;
          color:{$page.url.pathname === link.href ? 'var(--accent)' : 'var(--text-secondary)'};
          background:{$page.url.pathname === link.href ? 'color-mix(in srgb,var(--accent) 10%,transparent)' : 'transparent'}">
          {link.label}
        </a>
      {/each}
    </div>

    <ThemeToggle />

    <!-- Mobile hamburger -->
    <button
      class="mobile-menu-btn"
      onclick={() => mobileMenuOpen = !mobileMenuOpen}
      style="display:none;background:none;border:none;cursor:pointer;padding:6px;color:var(--text-secondary)"
    >
      <svg width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
        {#if mobileMenuOpen}
          <line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/>
        {:else}
          <line x1="3" y1="6" x2="21" y2="6"/><line x1="3" y1="12" x2="21" y2="12"/><line x1="3" y1="18" x2="21" y2="18"/>
        {/if}
      </svg>
    </button>
  </nav>

  {#if mobileMenuOpen}
    <div class="mobile-nav" style="padding:12px 24px 16px;border-top:1px solid var(--border);background:var(--surface)">
      {#each navLinks as link}
        <a href={link.href} onclick={() => mobileMenuOpen = false}
          style="display:block;padding:10px 0;font-size:15px;font-weight:600;text-decoration:none;color:var(--text);border-bottom:1px solid var(--border)">
          {link.label}
        </a>
      {/each}
    </div>
  {/if}
</header>
```

Add to the layout's `<style>` block:

```css
<style>
  @media (max-width: 640px) {
    :global(.desktop-nav) { display: none !important; }
    :global(.mobile-menu-btn) { display: flex !important; }
  }
</style>
```

- [ ] **Step 2: Make search sidebar collapsible on mobile**

In `web/src/routes/buscar/+page.svelte`, wrap the sidebar:

At the top of `<script>`, add:

```js
let sidebarOpen = $state(false)
```

Replace the `<aside>` opening tag's outer `<div>` (the flex container) with:

```svelte
<!-- Mobile filter toggle -->
<button
  class="mobile-filter-btn"
  onclick={() => sidebarOpen = !sidebarOpen}
  style="display:none;padding:10px 20px;border-radius:10px;border:1.5px solid var(--border);background:var(--surface);color:var(--text);font-size:14px;font-weight:600;cursor:pointer;margin-bottom:16px;width:100%"
>
  {sidebarOpen ? 'Cerrar filtros' : 'Filtros'}
</button>
```

Wrap the sidebar `<aside>` with a conditional:

```svelte
<div class="sidebar-wrapper">
  <aside style="...existing styles...">
    ...existing sidebar content...
  </aside>
</div>
```

Add to the page's `<style>` block:

```css
<style>
  /* existing shimmer keyframes */
  @media (max-width: 768px) {
    :global(.mobile-filter-btn) { display: block !important; }
    :global(.sidebar-wrapper) { display: none; }
    :global(.sidebar-wrapper.open) { display: block; }
  }
</style>
```

Update the sidebar wrapper class in the template: `class="sidebar-wrapper {sidebarOpen ? 'open' : ''}"`.

- [ ] **Step 3: Test on mobile viewport**

In Chrome DevTools, set viewport to 375px width. Check:
- `/` — hero search bar stacks properly, category grid wraps to 2 columns
- `/buscar` — hamburger appears, filter button shows, sidebar hides behind toggle
- `/tiendas` — store cards wrap to single column
- `/tiendas/[id]` — header stacks vertically
- `/producto/[id]` — 2-column layout collapses to 1-column

- [ ] **Step 4: Commit**

```bash
git add web/src/routes/+layout.svelte web/src/routes/buscar/+page.svelte
git commit -m "feat: add mobile responsiveness — hamburger navbar, collapsible sidebar"
```

---

## Task 14: Build and Integration Test

- [ ] **Step 1: Run Python tests**

```bash
pytest -v
```

Expected: all PASS.

- [ ] **Step 2: Run frontend tests**

```bash
cd web && npm test
```

Expected: all PASS.

- [ ] **Step 3: Build static output**

```bash
cd web && npm run build
```

Expected: no errors. `web/dist/` directory created.

- [ ] **Step 4: Start backend and verify full flow**

```bash
# Terminal 1
uvicorn find_materials.api:app --reload
# Terminal 2
cd web && npm run dev
```

Verify:
1. `/` loads, search navigates to `/buscar?q=cable`
2. `/buscar` shows products from backend, filters update URL
3. `/tiendas` shows all stores
4. `/tiendas/cruzzolin` shows cruzzolin products
5. `/producto/{id}` loads a product by id (requires `GET /products/{id}` backend)

- [ ] **Step 5: Final commit**

```bash
git add -A
git commit -m "chore: verified full build and integration — frontend redesign complete"
```

---

## Database Migration Note

The existing `data/find_materials.sqlite` has the old schema (no `id` or `image_url` columns). Two options:

**Option A (recommended):** Delete the database file and re-run scrapers.

```bash
rm data/find_materials.sqlite
python -m find_materials.cli scrape-all
```

**Option B:** Run a one-time migration SQL:

```sql
ALTER TABLE products ADD COLUMN id TEXT;
ALTER TABLE products ADD COLUMN image_url TEXT;
UPDATE products SET id = lower(hex(randomblob(4)) || '-' || hex(randomblob(2)) || '-' || '4' || substr(hex(randomblob(2)),2) || '-' || substr('89ab',abs(random()) % 4 + 1, 1) || substr(hex(randomblob(2)),2) || '-' || hex(randomblob(6)));
```

Option A is preferred because it also ensures `id` values are proper UUIDs and `image_url` gets populated by current scrapers.

---

## Logo Files

After completing all tasks, add real store logo PNG files to `web/static/logos/`. File names must match each store's `id`:

```
web/static/logos/polo_positivo.png
web/static/logos/cruzzolin.png
web/static/logos/electro_alem.png
web/static/logos/electrocity.png
web/static/logos/liesa.png
web/static/logos/edificor.png
web/static/logos/darsie.png
web/static/logos/ranco.png
```

Until logos are added, the `StoreCard` and store vitrina will display the initials fallback — this is the intended behavior.
