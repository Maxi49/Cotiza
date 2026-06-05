# Frontend Redesign — Find Materials

**Date:** 2026-06-05  
**Status:** Approved  

---

## Overview

Complete frontend redesign of Find Materials from plain Svelte 5 + custom CSS to SvelteKit + shadcn-svelte + Tailwind CSS v4. The result is a premium, responsive marketplace-style UI targeting architects, mechanical engineers, and construction professionals who need to compare prices and stock across 10k+ products from 12+ stores.

---

## Architecture

### Stack changes

| Layer | Before | After |
|---|---|---|
| Framework | Vite + plain Svelte 5 | SvelteKit (adapter-static) |
| UI components | Custom CSS | shadcn-svelte |
| Styling | CSS variables + scoped styles | Tailwind CSS v4 |
| Routing | Single page (App.svelte) | File-based routing |
| Backend | FastAPI (unchanged) | FastAPI (unchanged) |

**SvelteKit adapter-static** is critical: it outputs plain static files just like the current Vite build, so the Python/FastAPI backend deployment doesn't change at all.

### What is reused without changes (logic only)

- `src/lib/search.js` — `multiStoreFetch`, `debounce`, `sortProducts`
- `src/lib/constants.js` — `STORE_COLORS`, `DEFAULT_STORE_COLOR`
- All business logic (compare, debounce, multiStoreFetch)

### What moves path but stays unchanged

- `src/api.js` → `src/lib/api.js` — SvelteKit requires shared modules to live under `src/lib/`. Logic identical, only the import path changes in consumers.

### What is rewritten

- All `.svelte` components → rebuilt with shadcn-svelte primitives
- `app.css` → Tailwind base + shadcn-svelte theme tokens
- `App.svelte` → replaced by SvelteKit layout + pages
- `vite.config.js` → `svelte.config.js` (SvelteKit)

---

## Visual Design

### Theme

- **Default:** Light (white/slate backgrounds, clean SaaS aesthetic)
- **Dark mode:** Full dark theme togglable via sun/moon button in navbar
- **Persistence:** User preference stored in `localStorage`; system preference (`prefers-color-scheme`) used as initial default
- **Transition:** `transition: background 200ms, color 200ms` on all theme-aware elements

### Color palette

| Token | Light | Dark |
|---|---|---|
| Background | `#f8fafc` | `#0a0f1e` |
| Surface (cards, nav) | `#ffffff` | `#111827` |
| Border | `#e2e8f0` | `#1f2937` |
| Text primary | `#0f172a` | `#f1f5f9` |
| Text secondary | `#64748b` | `#94a3b8` |
| Text muted | `#94a3b8` | `#475569` |
| Accent (brand blue) | `#2563eb` | `#3b82f6` |
| In stock | `#16a34a` | `#4ade80` |
| Out of stock | `#dc2626` | `#f87171` |
| Quote only | `#d97706` | `#fbbf24` |

Each store has its own accent color (defined in `STORE_COLORS`). Used for: top bar on cards, badge backgrounds, count text, filter pill active state.

### Typography

Inter (existing), kept as-is. No emoji anywhere in the UI — Lucide icons (bundled with shadcn-svelte) for all iconography.

### Responsiveness

Desktop-first. All layouts use CSS Grid with `auto-fill`/`minmax` columns that collapse gracefully on narrower viewports. Sidebar on `/buscar` collapses to a sheet/drawer on mobile. Navbar collapses to a hamburger menu on mobile.

---

## Pages & Routes

### Shared layout (`src/routes/+layout.svelte`)

- Sticky top navbar: logo, nav links (Inicio / Buscar / Tiendas), dark/light toggle button
- On `/buscar`: navbar includes an inline search bar with current query

---

### `/` — Landing

**Purpose:** Entry point. Converts visitors into searchers or store browsers.

**Sections:**
1. **Hero** — badge ("Precios actualizados en tiempo real"), h1 title, search bar (navigates to `/buscar?q=...`), stats (10k+ productos, 12 tiendas, ARS)
2. **Tiendas disponibles** — grid of 3 featured store cards + "Ver N tiendas más" card linking to `/tiendas`
3. **Categorías populares** — 6-column icon grid; clicking a category navigates to `/buscar?q={category}`
4. **Footer** — brand name, copyright, last updated note

---

### `/buscar` — Búsqueda global

**Purpose:** Core search experience. The most-used page for professionals.

**Layout:** Left sidebar (240px, sticky) + main content area.

**Sidebar:**
- Store checkboxes with color dot, store name, product count. Checked stores filter results.
- Stock filter pills: Todos / Con stock / Sin stock / Consultar precio
- Price range: min/max inputs

**Main area:**
- Results header: count + query label, sort select (price asc/desc, name A-Z), table/grid toggle
- **Table view (default):** columns — Producto (name + SKU), Tienda (colored badge), Precio, Stock (colored badge), Acciones (Ver → + Comparar checkbox)
- **Grid view:** product cards with image (if available), stock badge, name, SKU, price, Ver button
- Skeleton loaders during fetch
- Empty states: no filters active / no results

**Compare bar:** Fixed bottom floating bar when ≥1 product selected. Shows selected product names (truncated) + "Comparar N productos →" button (disabled until ≥2 selected). Opens compare drawer (Sheet component from shadcn-svelte).

**URL state:** `?q=`, `?store=`, `?stock=`, `?sort=` — synced bidirectionally so URLs are shareable.

---

### `/tiendas` — Directorio de tiendas

**Purpose:** Overview of all integrated stores.

**Layout:** Page header + 3-column card grid.

**Store card:**
- Colored top bar (store accent color)
- Logo: `<img src={store.logo_url} alt={store.name}>` with fallback to styled initials box
- Store name + category description
- Stats: product count, % in stock, last scraped date
- Footer: platform badge (Shopify / WooCommerce / Catálogo), "Ver tienda →" link to `/tiendas/[id]`

---

### `/tiendas/[id]` — Vitrina de tienda

**Purpose:** Dedicated page for a single store. Premium feel with store branding.

**Store header:**
- Colored accent bar (4px top border, store color)
- Logo (real image, same fallback as above)
- Store name + "Verificada" badge
- Description text
- Stats: products, categories, % in stock, last updated
- "Visitar tienda" external link button + platform label

**Product area:**
- Search input filtered to this store's products
- Stock filter pills (styled with store's accent color when active)
- Sort select + results count
- **Grid view with images** (default for store vitrina):
  - Square `1:1` image with `object-fit: cover`, subtle zoom on hover
  - Stock badge overlaid top-left of image (semi-transparent backdrop)
  - Fallback: placeholder box with image icon when `image_url` is null
  - Card body: product name, SKU
  - Card footer: price + "Ver →" button
  - Top accent line (store color) appears on hover

---

### `/producto/[id]` — Detalle de producto

**Purpose:** Full product view with cross-store price comparison.

**Layout:** Breadcrumb + 2-column grid (image left, info right) + full-width "other stores" section below.

**Image column:**
- Large square image (`object-fit: cover`, `border-radius: 16px`)
- Store name overlay badge (bottom-left, with store color dot)
- Placeholder icon if no image

**Info column:**
- Badges: stock status, store name (colored), category
- Product title (h1) + SKU + brand
- Price block: large price, currency label, "Actualizado hoy a las HH:MM"
- Actions: "Ver en {store}" primary button (external link) + "Comparar" secondary button

**Other stores section:**
- Grid of rows: store dot + name, price, stock badge
- "Más barato" green badge on the cheapest option
- Clicking a row navigates to that store's product URL

---

## Data Model Changes

### `Product` (add field)

```python
image_url: str | None = None
```

Scrapers that support it should capture the main product image URL. Stores without image support leave this as `None`. The UI handles `None` gracefully with a placeholder.

### `Store` (add field)

```python
logo_url: str | None = None
```

Set in `stores.yml` per store. Points to a file in `web/static/logos/{store_id}.png` (preferred) or an external URL. When `None`, the UI renders a styled initials box using the store's accent color.

### `stores.yml` (add per-store entry)

```yaml
- id: sodimac
  name: Sodimac
  logo_url: /logos/sodimac.png
  # ... rest of config
```

### `Product` — add `id` field

```python
id: str = Field(default_factory=lambda: str(uuid4()))
```

The `/producto/[id]` route needs a stable unique identifier per product. Add `id` as a UUID generated on upsert and stored in the database. Also add a new API endpoint:

```
GET /products/{product_id}  →  Product
```

Returns 404 if not found.

### "Same product in other stores" matching

The "Este producto en otras tiendas" section on `/producto/[id]` matches by **exact SKU** when available, falling back to **exact name match** (case-insensitive). This is done client-side by filtering the full product list already in memory — no new API endpoint needed.

### API (`/products` endpoint)

Add `image_url` and `id` to the `Product` response model.

---

## Component Map (shadcn-svelte)

| UI element | shadcn-svelte component |
|---|---|
| Buttons | `Button` |
| Search inputs, filters | `Input` |
| Store/stock badges | `Badge` |
| Store checkboxes | `Checkbox` |
| Sort dropdown | `Select` |
| Product table | `Table` |
| Compare drawer | `Sheet` |
| Loading states | `Skeleton` |
| Page tabs | `Tabs` |
| Dropdown menus | `DropdownMenu` |
| Tooltips | `Tooltip` |
| Separators | `Separator` |

Custom components (not from shadcn-svelte):
- `StoreCard` — store directory card
- `ProductCard` — grid product card with image
- `ProductRow` — table row
- `StockBadge` — colored stock status pill
- `StoreBadge` — colored store pill
- `CompareBar` — fixed bottom compare tray
- `ThemeToggle` — sun/moon button with localStorage persistence
- `ImageWithFallback` — `<img>` with graceful placeholder fallback

---

## Dark / Light Mode Implementation

```svelte
<!-- ThemeToggle.svelte -->
<script>
  let dark = $state(
    localStorage.getItem('theme') === 'dark' ||
    (!localStorage.getItem('theme') && window.matchMedia('(prefers-color-scheme: dark)').matches)
  )
  $effect(() => {
    document.documentElement.setAttribute('data-theme', dark ? 'dark' : 'light')
    localStorage.setItem('theme', dark ? 'dark' : 'light')
  })
</script>
```

shadcn-svelte's theme tokens map to CSS custom properties on `[data-theme="dark"]`. No extra configuration needed beyond the standard shadcn-svelte dark mode setup.

---

## URL State (Búsqueda)

Search page syncs filters to URL query params using SvelteKit's `$page.url.searchParams` and `goto()`. This makes search results shareable and browser-back-navigable.

| Filter | Param |
|---|---|
| Query text | `?q=` |
| Selected stores | `?store=sodimac&store=ferriplast` (repeatable) |
| Stock status | `?stock=in_stock` |
| Sort | `?sort=price_asc` |
| View mode | `?view=grid` |

---

## Out of Scope

- Authentication / user accounts
- Favorites / saved searches
- Price history / alerts
- Pagination (current 10k limit kept as-is)
- Server-side rendering (adapter-static only)
