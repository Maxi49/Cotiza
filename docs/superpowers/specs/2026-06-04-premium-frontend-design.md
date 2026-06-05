# Find Materials — Premium Frontend Redesign

**Date:** 2026-06-04  
**Status:** Approved  
**Stack:** Svelte + Vite (no framework changes)

---

## Overview

Redesign the Find Materials frontend from a plain table-based UI to a premium dark-mode SPA. The primary use case is search; store exploration is secondary. The redesign introduces animated transitions, skeleton loaders, a card/table toggle, a compare drawer, and a store catalog view — all within the existing Svelte + Vite stack. `api.js` is unchanged.

---

## Visual Design

### Color Palette

| Token | Value | Use |
|---|---|---|
| `--bg-base` | `#0a0f1e` | Hero background |
| `--bg-main` | `#0f1623` | Page background |
| `--bg-card` | `#161f2e` | Cards, table rows |
| `--border` | `#1e2d3d` | Subtle borders |
| `--accent` | `#14b8a6` | Teal — primary CTA, prices, active states |
| `--accent-hover` | `#0d9488` | Hover on accent elements |
| `--text-primary` | `#f1f5f9` | Headings, product names |
| `--text-secondary` | `#64748b` | Labels, metadata |

### Typography
- Font: Inter (already in project)
- Search input: 18px, prominent
- Product names: 14px bold
- Prices: 16px, accent color
- Labels: 12px, secondary color

### Animations
- All transitions: `150–250ms ease` — subtle, never flashy
- Svelte `fade` and `fly` transitions on results panel appearance
- Hover effects on cards: subtle `transform: translateY(-2px)` + border glow
- Skeleton shimmer: CSS `@keyframes` gradient sweep (no JS)

---

## Architecture

`App.svelte` becomes a thin state orchestrator. All UI lives in dedicated components.

### Component Tree

```
App.svelte                     ← global state, view routing
├── HeroSearch.svelte          ← hero + search input + store chips + stock filters
├── ResultsPanel.svelte        ← results header (count, sort, toggle) + conditional view
│   ├── ProductTable.svelte    ← dark table view
│   ├── ProductGrid.svelte     ← card grid view
│   ├── ProductCard.svelte     ← individual card (used by grid)
│   └── SkeletonLoader.svelte  ← shimmer placeholders (table or grid variant)
├── CompareDrawer.svelte       ← slide-in compare panel
├── StoresCatalog.svelte       ← store exploration grid
└── StockBadge.svelte          ← reusable stock status pill
```

### View Modes

Two top-level modes controlled by `currentView` in `App.svelte`:
- `"search"` — HeroSearch + ResultsPanel (default)
- `"catalog"` — StoresCatalog

Switching is animated with Svelte `fly` transition. "Explorar tiendas →" link in the nav triggers the switch.

### State (App.svelte)

```js
let currentView = 'search'      // 'search' | 'catalog'
let query = ''                   // debounced, 300ms
let selectedStores = []          // array of store IDs (multi-select chips)
let stockStatus = ''
let sortBy = 'price_asc'        // 'price_asc' | 'price_desc' | 'name_asc'
let viewMode = 'table'           // 'table' | 'grid'
let compareItems = []            // max 4 product objects
let loading = false
let products = []
let stores = []
let error = ''
```

---

## Components

### HeroSearch.svelte

- Full-width dark hero (`--bg-base`) with a centered radial glow (teal, very subtle, `opacity: 0.08`)
- Top nav bar: "Find Materials" wordmark (left) + "Explorar tiendas →" link (right)
- Headline: "Precios y stock de materiales"
- Large search input (full-width, max 640px, centered) — searches on input with 300ms debounce, no submit button required (Enter still works)
- Store chips below input: one chip per store, multi-select, active state in teal. If >5 stores visible, remaining collapse into "+N más" expandable
- Stock filter: three inline radio-style pill buttons (Con stock / Sin stock / Consultar / Todos)

### ResultsPanel.svelte

- Appears below the hero with a `fly` transition when results load
- Header row: "{N} productos encontrados" (left) + sort dropdown + table/grid toggle icons (right)
- Delegates rendering to `ProductTable`, `ProductGrid`, or `SkeletonLoader` based on `loading` + `viewMode`
- Empty state: centered message with subtle icon

### ProductTable.svelte

- Dark table, `--bg-card` background, `--border` row separators
- Columns: Producto | Tienda | Precio | Stock | [compare checkbox] | [link]
- Row hover: `--bg-card` brightens slightly + left teal accent border
- Tienda column: colored badge per store (each store gets a fixed hue, predefined in a `STORE_COLORS` map keyed by store ID — e.g. polo_positivo → indigo, electrocity → orange, liesa → violet, etc.)
- Precio: rendered in `--accent` color if available, "Consultar" in secondary if null
- No sticky header required (virtual scrolling out of scope)

### ProductGrid.svelte

- CSS grid: `repeat(auto-fill, minmax(260px, 1fr))`, gap 16px
- 3 columns desktop, 2 tablet, 1 mobile

### ProductCard.svelte

- `--bg-card` background, `--border` border, 12px border-radius
- Hover: `translateY(-2px)` + `box-shadow` with teal glow
- Layout: store badge (top-left) | stock pill (top-right) | product name (bold) | SKU (muted) | price (large, accent) | "Ver →" link + "Comparar" checkbox (bottom row)
- Transition: `fade` on mount

### SkeletonLoader.svelte

- Accepts `variant: 'table' | 'grid'` and `count` props
- Table variant: 8 rows with shimmer blocks matching column widths
- Grid variant: 6 cards with shimmer blocks
- Shimmer: CSS `background: linear-gradient(90deg, var(--bg-card) 25%, #1e2d3d 50%, var(--bg-card) 75%)` animated with `background-size: 200%`

### CompareDrawer.svelte

- Triggered when `compareItems.length >= 2` + user clicks "Comparar" in the floating bar
- Slides in from right: `transform: translateX(100%)` → `translateX(0)`, `250ms ease`
- Width: 80vw desktop, 100vw mobile
- Backdrop overlay with `opacity: 0.5` dark
- Layout: one column per product (max 4), rows for: name, store badge, price (lowest marked "mejor precio" in teal), stock, link
- Close: ✕ button or click backdrop

### Floating Compare Bar

- Fixed bottom bar, appears with `fly y: 64` when `compareItems.length >= 1`
- Shows selected product thumbnails (name + store) + "Comparar →" button
- Max 4 items; 5th selection replaces oldest

### StoresCatalog.svelte

- Grid of store cards (2–3 col)
- Each card: store name, platform tag (WooCommerce / PrestaShop / etc.), store-specific accent color, "Explorar →" button
- Clicking a store sets `selectedStores = [store.id]`, switches to `"search"` view, and triggers a search showing all products for that store

### StockBadge.svelte

- Reusable pill component, accepts `status` prop
- Same color semantics as today (green/red/yellow/gray) but adapted to dark palette

---

## Search Behavior

- Debounce: 300ms on query text input only. Store chip clicks and stock filter changes trigger an immediate search (no debounce — they are explicit user actions, not continuous typing).
- Multi-store filter: `selectedStores` array is passed as multiple `store_id` params (API supports single `store_id` — if multiple stores selected, run parallel requests and merge client-side, deduplicated by product ID)
- Sort: client-side only (products already loaded), no re-fetch needed
- Limit: keep 10000 as today

---

## Responsive Breakpoints

| Breakpoint | Layout changes |
|---|---|
| < 600px | Grid 1 col, table goes card-stacked (existing mobile behavior kept), hero input full-width, chips wrap |
| 600–960px | Grid 2 col, table scrolls horizontally |
| > 960px | Grid 3 col, full table |

---

## What Does NOT Change

- `api.js` — zero modifications
- `main.js` — zero modifications
- `svelte.config.js`, `vite.config.js` — zero modifications
- Backend / Python code — untouched
- URL structure — no routing library added

---

## Out of Scope

- Authentication
- Virtual scrolling / pagination (keeping 10k limit as-is)
- Price history charts
- Dark/light toggle (dark only)
- Persisting user preferences across sessions
