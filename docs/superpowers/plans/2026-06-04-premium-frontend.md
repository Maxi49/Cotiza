# Find Materials — Premium Frontend Redesign Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Replace the basic table UI with a premium dark-mode Svelte 5 SPA featuring a hero search, card/table toggle, skeleton loaders, compare drawer, and store catalog.

**Architecture:** `App.svelte` becomes a thin state orchestrator (Svelte 5 runes). All UI lives in `web/src/components/`. Utility logic in `web/src/lib/`. `api.js` is NOT modified.

**Tech Stack:** Svelte 5 (runes syntax), Vite 8, Vitest, CSS custom properties only (no additional npm packages)

---

## File Map

### Created
- `web/src/lib/constants.js` — STORE_COLORS map keyed by store ID
- `web/src/lib/search.js` — debounce, multi-store fetch, client-side sort
- `web/src/components/StockBadge.svelte` — reusable stock status pill
- `web/src/components/SkeletonLoader.svelte` — shimmer placeholders (table + grid variants)
- `web/src/components/HeroSearch.svelte` — hero with search input, store chips, stock filters
- `web/src/components/ProductCard.svelte` — product card for grid view
- `web/src/components/ProductTable.svelte` — dark table view
- `web/src/components/ProductGrid.svelte` — card grid layout
- `web/src/components/ResultsPanel.svelte` — sort, toggle, compare bar, delegates to table/grid/skeleton
- `web/src/components/CompareDrawer.svelte` — slide-in side-by-side compare panel
- `web/src/components/StoresCatalog.svelte` — store exploration grid
- `web/src/lib/search.test.js` — unit tests for search utilities

### Modified
- `web/src/app.css` — dark CSS variables, minimal global reset
- `web/src/App.svelte` — refactored to thin orchestrator

---

## Task 1: Dark theme CSS variables

**Files:**
- Modify: `web/src/app.css`

- [ ] **Step 1: Replace app.css with dark theme**

Replace the entire content of `web/src/app.css` with:

```css
:root {
  --bg-base: #0a0f1e;
  --bg-main: #0f1623;
  --bg-card: #161f2e;
  --border: #1e2d3d;
  --accent: #14b8a6;
  --accent-hover: #0d9488;
  --text-primary: #f1f5f9;
  --text-secondary: #64748b;

  color-scheme: dark;
  font: 15px/1.5 Inter, ui-sans-serif, system-ui, -apple-system, sans-serif;
  font-synthesis: none;
  text-rendering: optimizeLegibility;
  -webkit-font-smoothing: antialiased;
}

*, *::before, *::after {
  box-sizing: border-box;
}

body {
  margin: 0;
  background: var(--bg-main);
  color: var(--text-primary);
}

button, input, select {
  font: inherit;
}

a {
  color: var(--accent);
  text-decoration: none;
}

a:hover {
  text-decoration: underline;
}
```

- [ ] **Step 2: Verify existing tests still pass**

```bash
cd web && npm test
```

Expected: all tests pass (they only test `api.js` which is unchanged).

- [ ] **Step 3: Commit**

```bash
git add web/src/app.css
git commit -m "feat: dark theme CSS variables"
```

---

## Task 2: Constants and search utilities

**Files:**
- Create: `web/src/lib/constants.js`
- Create: `web/src/lib/search.js`
- Create: `web/src/lib/search.test.js`

- [ ] **Step 1: Create `web/src/lib/constants.js`**

```js
export const STORE_COLORS = {
  polo_positivo: { bg: '#1e1b4b', border: '#4338ca', text: '#a5b4fc' },
  cruzzolin:     { bg: '#083344', border: '#0891b2', text: '#67e8f9' },
  electro_alem:  { bg: '#0c1a2e', border: '#2563eb', text: '#93c5fd' },
  electrocity:   { bg: '#2c0a03', border: '#c2410c', text: '#fdba74' },
  liesa:         { bg: '#2e1065', border: '#7c3aed', text: '#d8b4fe' },
  edificor:      { bg: '#052e16', border: '#16a34a', text: '#86efac' },
  darsie:        { bg: '#2d1b00', border: '#d97706', text: '#fcd34d' },
  ranco:         { bg: '#1c1917', border: '#78716c', text: '#d6d3d1' },
}

export const DEFAULT_STORE_COLOR = { bg: '#1a1f2e', border: '#334155', text: '#94a3b8' }
```

- [ ] **Step 2: Write failing tests for search utilities**

Create `web/src/lib/search.test.js`:

```js
import { describe, it, expect, vi } from 'vitest'
import { sortProducts, debounce } from './search.js'

describe('sortProducts', () => {
  const products = [
    { id: 1, name: 'Cable 2.5mm', price: 1380 },
    { id: 2, name: 'Porcelanato', price: 890 },
    { id: 3, name: 'Térmica', price: null },
    { id: 4, name: 'Artefacto', price: 2100 },
  ]

  it('sorts by price ascending, nulls last', () => {
    const result = sortProducts(products, 'price_asc')
    expect(result.map(p => p.price)).toEqual([890, 1380, 2100, null])
  })

  it('sorts by price descending, nulls last', () => {
    const result = sortProducts(products, 'price_desc')
    expect(result.map(p => p.price)).toEqual([2100, 1380, 890, null])
  })

  it('sorts by name ascending', () => {
    const result = sortProducts(products, 'name_asc')
    expect(result.map(p => p.name)).toEqual([
      'Artefacto', 'Cable 2.5mm', 'Porcelanato', 'Térmica',
    ])
  })

  it('returns original order for unknown sort key', () => {
    const result = sortProducts(products, 'unknown')
    expect(result.map(p => p.id)).toEqual([1, 2, 3, 4])
  })

  it('does not mutate the original array', () => {
    const original = [...products]
    sortProducts(products, 'price_asc')
    expect(products).toEqual(original)
  })
})

describe('debounce', () => {
  it('delays function execution', async () => {
    vi.useFakeTimers()
    const fn = vi.fn()
    const debounced = debounce(fn, 100)

    debounced()
    debounced()
    debounced()

    expect(fn).not.toHaveBeenCalled()
    vi.advanceTimersByTime(100)
    expect(fn).toHaveBeenCalledTimes(1)
    vi.useRealTimers()
  })
})
```

- [ ] **Step 3: Run tests — verify they fail**

```bash
cd web && npm test
```

Expected: FAIL — `Cannot find module './search.js'`

- [ ] **Step 4: Create `web/src/lib/search.js`**

```js
import { fetchProducts } from '../api.js'

export function debounce(fn, delay) {
  let timer
  return function (...args) {
    clearTimeout(timer)
    timer = setTimeout(() => fn(...args), delay)
  }
}

export async function multiStoreFetch({ query, selectedStores, stockStatus, limit = 10000 } = {}) {
  if (selectedStores.length <= 1) {
    return fetchProducts({ query, storeId: selectedStores[0] ?? '', stockStatus, limit })
  }

  const batches = await Promise.all(
    selectedStores.map(storeId => fetchProducts({ query, storeId, stockStatus, limit }))
  )

  const seen = new Set()
  const merged = []
  for (const batch of batches) {
    for (const product of batch) {
      if (!seen.has(product.id)) {
        seen.add(product.id)
        merged.push(product)
      }
    }
  }
  return merged
}

export function sortProducts(products, sortBy) {
  const sorted = [...products]
  if (sortBy === 'price_asc') {
    return sorted.sort((a, b) => {
      if (a.price === null) return 1
      if (b.price === null) return -1
      return a.price - b.price
    })
  }
  if (sortBy === 'price_desc') {
    return sorted.sort((a, b) => {
      if (a.price === null) return 1
      if (b.price === null) return -1
      return b.price - a.price
    })
  }
  if (sortBy === 'name_asc') {
    return sorted.sort((a, b) => a.name.localeCompare(b.name, 'es'))
  }
  return sorted
}
```

- [ ] **Step 5: Run tests — verify they pass**

```bash
cd web && npm test
```

Expected: all tests PASS.

- [ ] **Step 6: Commit**

```bash
git add web/src/lib/constants.js web/src/lib/search.js web/src/lib/search.test.js
git commit -m "feat: search utilities and store color constants"
```

---

## Task 3: StockBadge component

**Files:**
- Create: `web/src/components/StockBadge.svelte`

- [ ] **Step 1: Create `web/src/components/StockBadge.svelte`**

```svelte
<script>
  let { status = '' } = $props()

  const LABELS = {
    in_stock:     'Con stock',
    out_of_stock: 'Sin stock',
    unknown:      'Sin dato',
    quote_only:   'Consultar',
  }

  const label = $derived(LABELS[status] ?? status ?? 'Sin dato')
</script>

<span class="badge" data-status={status}>{label}</span>

<style>
  .badge {
    display: inline-flex;
    align-items: center;
    padding: 3px 10px;
    border-radius: 999px;
    font-size: 12px;
    font-weight: 700;
    white-space: nowrap;
    background: #1e293b;
    color: var(--text-secondary);
  }

  .badge[data-status="in_stock"] {
    background: #052e16;
    color: #86efac;
  }

  .badge[data-status="out_of_stock"] {
    background: #450a0a;
    color: #fca5a5;
  }

  .badge[data-status="quote_only"] {
    background: #2d1b00;
    color: #fcd34d;
  }
</style>
```

- [ ] **Step 2: Start dev server and verify the component renders**

```bash
cd web && npm run dev
```

Open http://localhost:5173 — the existing app should still load (StockBadge not wired yet, just confirm no errors).

- [ ] **Step 3: Commit**

```bash
git add web/src/components/StockBadge.svelte
git commit -m "feat: StockBadge component"
```

---

## Task 4: SkeletonLoader component

**Files:**
- Create: `web/src/components/SkeletonLoader.svelte`

- [ ] **Step 1: Create `web/src/components/SkeletonLoader.svelte`**

```svelte
<script>
  let { variant = 'table', count = 8 } = $props()
  const rows = $derived(Array.from({ length: count }))
</script>

{#if variant === 'table'}
  <div class="skeleton-table">
    {#each rows as _}
      <div class="sk-row">
        <div class="sk-block" style="width: 40%"></div>
        <div class="sk-block" style="width: 15%"></div>
        <div class="sk-block" style="width: 12%"></div>
        <div class="sk-block" style="width: 10%"></div>
      </div>
    {/each}
  </div>
{:else}
  <div class="skeleton-grid">
    {#each rows as _}
      <div class="sk-card">
        <div class="sk-block" style="width: 30%; height: 20px"></div>
        <div class="sk-block" style="width: 90%; height: 16px; margin-top: 12px"></div>
        <div class="sk-block" style="width: 70%; height: 16px"></div>
        <div class="sk-block" style="width: 35%; height: 28px; margin-top: 16px"></div>
        <div class="sk-block" style="width: 25%; height: 22px"></div>
      </div>
    {/each}
  </div>
{/if}

<style>
  @keyframes shimmer {
    0%   { background-position: -200% 0; }
    100% { background-position:  200% 0; }
  }

  .sk-block {
    height: 14px;
    border-radius: 6px;
    background: linear-gradient(
      90deg,
      var(--bg-card) 25%,
      #1e2d3d 50%,
      var(--bg-card) 75%
    );
    background-size: 200% 100%;
    animation: shimmer 1.4s ease infinite;
    margin-bottom: 6px;
  }

  .skeleton-table {
    padding: 0 16px;
  }

  .sk-row {
    display: flex;
    gap: 24px;
    padding: 14px 0;
    border-bottom: 1px solid var(--border);
    align-items: center;
  }

  .sk-row .sk-block {
    margin-bottom: 0;
    flex-shrink: 0;
  }

  .skeleton-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
    gap: 16px;
    padding: 20px;
  }

  .sk-card {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 18px;
    display: flex;
    flex-direction: column;
    gap: 0;
  }
</style>
```

- [ ] **Step 2: Commit**

```bash
git add web/src/components/SkeletonLoader.svelte
git commit -m "feat: SkeletonLoader with shimmer animation"
```

---

## Task 5: HeroSearch component

**Files:**
- Create: `web/src/components/HeroSearch.svelte`

- [ ] **Step 1: Create `web/src/components/HeroSearch.svelte`**

```svelte
<script>
  import { STORE_COLORS, DEFAULT_STORE_COLOR } from '../lib/constants.js'

  let {
    stores = [],
    query = '',
    selectedStores = [],
    stockStatus = '',
    onQueryChange,
    onStoreToggle,
    onStockChange,
    onViewCatalog,
  } = $props()

  let chipsExpanded = $state(false)
  const VISIBLE_CHIPS = 5

  const visibleStores = $derived(
    chipsExpanded ? stores : stores.slice(0, VISIBLE_CHIPS)
  )
  const hiddenCount = $derived(stores.length - VISIBLE_CHIPS)

  const STOCK_OPTIONS = [
    { value: '',              label: 'Todos' },
    { value: 'in_stock',     label: 'Con stock' },
    { value: 'out_of_stock', label: 'Sin stock' },
    { value: 'quote_only',   label: 'Consultar' },
  ]
</script>

<section class="hero">
  <nav class="nav">
    <span class="wordmark">Find Materials</span>
    <button class="nav-link" onclick={onViewCatalog}>Explorar tiendas →</button>
  </nav>

  <div class="hero-content">
    <h1>Precios y stock de materiales</h1>

    <div class="search-wrap">
      <svg class="search-icon" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="2" stroke="currentColor">
        <path stroke-linecap="round" stroke-linejoin="round" d="m21 21-5.197-5.197m0 0A7.5 7.5 0 1 0 5.196 5.196a7.5 7.5 0 0 0 10.607 10.607Z" />
      </svg>
      <input
        class="search-input"
        type="search"
        placeholder="Cable, porcelanato, térmica..."
        value={query}
        oninput={e => onQueryChange(e.target.value)}
      />
    </div>

    {#if stores.length > 0}
      <div class="chips">
        {#each visibleStores as store}
          {@const color = STORE_COLORS[store.id] ?? DEFAULT_STORE_COLOR}
          <button
            class="chip"
            class:active={selectedStores.includes(store.id)}
            style="--chip-bg: {color.bg}; --chip-border: {color.border}; --chip-text: {color.text}"
            onclick={() => onStoreToggle(store.id)}
          >
            {store.name}
          </button>
        {/each}
        {#if !chipsExpanded && hiddenCount > 0}
          <button class="chip chip-more" onclick={() => (chipsExpanded = true)}>
            +{hiddenCount} más
          </button>
        {/if}
      </div>
    {/if}

    <div class="stock-pills">
      {#each STOCK_OPTIONS as opt}
        <button
          class="stock-pill"
          class:active={stockStatus === opt.value}
          onclick={() => onStockChange(opt.value)}
        >
          {opt.label}
        </button>
      {/each}
    </div>
  </div>
</section>

<style>
  .hero {
    background: var(--bg-base);
    position: relative;
    overflow: hidden;
  }

  .hero::before {
    content: '';
    position: absolute;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
    width: 700px;
    height: 450px;
    background: radial-gradient(ellipse, rgba(20, 184, 166, 0.07) 0%, transparent 70%);
    pointer-events: none;
  }

  .nav {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 20px 32px;
    position: relative;
    z-index: 1;
  }

  .wordmark {
    color: var(--accent);
    font-size: 16px;
    font-weight: 800;
    letter-spacing: -0.02em;
  }

  .nav-link {
    background: none;
    border: none;
    color: var(--text-secondary);
    cursor: pointer;
    font-size: 14px;
    padding: 0;
    transition: color 150ms ease;
  }

  .nav-link:hover {
    color: var(--text-primary);
  }

  .hero-content {
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: 32px 32px 56px;
    position: relative;
    z-index: 1;
    gap: 20px;
  }

  h1 {
    margin: 0;
    color: var(--text-primary);
    font-size: clamp(22px, 4vw, 34px);
    font-weight: 800;
    letter-spacing: -0.03em;
    text-align: center;
  }

  .search-wrap {
    position: relative;
    width: min(640px, 100%);
  }

  .search-icon {
    position: absolute;
    left: 16px;
    top: 50%;
    transform: translateY(-50%);
    width: 20px;
    height: 20px;
    color: var(--text-secondary);
    pointer-events: none;
  }

  .search-input {
    width: 100%;
    height: 52px;
    padding: 0 16px 0 48px;
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 12px;
    color: var(--text-primary);
    font-size: 16px;
    transition: border-color 150ms ease, box-shadow 150ms ease;
  }

  .search-input:focus {
    outline: none;
    border-color: var(--accent);
    box-shadow: 0 0 0 3px rgba(20, 184, 166, 0.15);
  }

  .search-input::placeholder {
    color: var(--text-secondary);
  }

  .search-input::-webkit-search-cancel-button {
    filter: invert(0.5);
  }

  .chips {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    justify-content: center;
    width: min(720px, 100%);
  }

  .chip {
    padding: 6px 14px;
    border-radius: 999px;
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
    background: var(--bg-card);
    border: 1px solid var(--border);
    color: var(--text-secondary);
    transition: all 150ms ease;
  }

  .chip:hover {
    border-color: var(--accent);
    color: var(--text-primary);
  }

  .chip.active {
    background: var(--chip-bg, var(--bg-card));
    border-color: var(--chip-border, var(--accent));
    color: var(--chip-text, var(--accent));
  }

  .chip-more {
    border-style: dashed;
  }

  .stock-pills {
    display: flex;
    gap: 6px;
    flex-wrap: wrap;
    justify-content: center;
  }

  .stock-pill {
    padding: 5px 14px;
    border-radius: 999px;
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
    background: transparent;
    border: 1px solid var(--border);
    color: var(--text-secondary);
    transition: all 150ms ease;
  }

  .stock-pill:hover {
    color: var(--text-primary);
    border-color: var(--text-secondary);
  }

  .stock-pill.active {
    background: var(--accent);
    border-color: var(--accent);
    color: #0a0f1e;
    font-weight: 700;
  }

  @media (max-width: 600px) {
    .nav {
      padding: 16px 20px;
    }

    .hero-content {
      padding: 24px 20px 40px;
      gap: 16px;
    }
  }
</style>
```

- [ ] **Step 2: Commit**

```bash
git add web/src/components/HeroSearch.svelte
git commit -m "feat: HeroSearch component"
```

---

## Task 6: ProductCard component

**Files:**
- Create: `web/src/components/ProductCard.svelte`

- [ ] **Step 1: Create `web/src/components/ProductCard.svelte`**

```svelte
<script>
  import { fade } from 'svelte/transition'
  import { STORE_COLORS, DEFAULT_STORE_COLOR } from '../lib/constants.js'
  import { formatMoney } from '../api.js'
  import StockBadge from './StockBadge.svelte'

  let { product, storesById = new Map(), compareItems = [], onCompare } = $props()

  const store = $derived(storesById.get(product.store_id))
  const storeName = $derived(store?.name ?? product.store_id)
  const storeColor = $derived(STORE_COLORS[product.store_id] ?? DEFAULT_STORE_COLOR)
  const isCompared = $derived(compareItems.some(p => p.id === product.id))
</script>

<article
  class="card"
  transition:fade={{ duration: 150 }}
>
  <div class="card-top">
    <span
      class="store-badge"
      style="background: {storeColor.bg}; border-color: {storeColor.border}; color: {storeColor.text}"
    >
      {storeName}
    </span>
    <StockBadge status={product.stock_status} />
  </div>

  <div class="card-body">
    <p class="product-name">{product.name}</p>
    {#if product.sku}
      <p class="sku">SKU {product.sku}</p>
    {/if}
  </div>

  <div class="card-footer">
    <span class="price">{formatMoney(product)}</span>
    <div class="card-actions">
      <a href={product.source_url} target="_blank" rel="noreferrer" class="btn-link">
        Ver →
      </a>
      <label class="compare-label">
        <input
          type="checkbox"
          checked={isCompared}
          onchange={() => onCompare(product)}
        />
        Comparar
      </label>
    </div>
  </div>
</article>

<style>
  .card {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 16px;
    display: flex;
    flex-direction: column;
    gap: 12px;
    transition: transform 150ms ease, box-shadow 150ms ease, border-color 150ms ease;
  }

  .card:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.4), 0 0 0 1px rgba(20, 184, 166, 0.15);
    border-color: rgba(20, 184, 166, 0.3);
  }

  .card-top {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    gap: 8px;
    flex-wrap: wrap;
  }

  .store-badge {
    display: inline-block;
    padding: 3px 10px;
    border-radius: 999px;
    font-size: 12px;
    font-weight: 700;
    border: 1px solid;
    white-space: nowrap;
  }

  .card-body {
    flex: 1;
  }

  .product-name {
    margin: 0;
    color: var(--text-primary);
    font-size: 14px;
    font-weight: 700;
    line-height: 1.4;
  }

  .sku {
    margin: 4px 0 0;
    color: var(--text-secondary);
    font-size: 12px;
  }

  .card-footer {
    display: flex;
    justify-content: space-between;
    align-items: center;
    gap: 8px;
    padding-top: 8px;
    border-top: 1px solid var(--border);
  }

  .price {
    font-size: 18px;
    font-weight: 800;
    color: var(--accent);
  }

  .card-actions {
    display: flex;
    align-items: center;
    gap: 12px;
  }

  .btn-link {
    font-size: 13px;
    font-weight: 700;
    color: var(--accent);
    white-space: nowrap;
  }

  .compare-label {
    display: flex;
    align-items: center;
    gap: 5px;
    font-size: 12px;
    color: var(--text-secondary);
    cursor: pointer;
    white-space: nowrap;
  }

  .compare-label input[type="checkbox"] {
    accent-color: var(--accent);
    cursor: pointer;
  }
</style>
```

- [ ] **Step 2: Commit**

```bash
git add web/src/components/ProductCard.svelte
git commit -m "feat: ProductCard component"
```

---

## Task 7: ProductTable component

**Files:**
- Create: `web/src/components/ProductTable.svelte`

- [ ] **Step 1: Create `web/src/components/ProductTable.svelte`**

```svelte
<script>
  import { STORE_COLORS, DEFAULT_STORE_COLOR } from '../lib/constants.js'
  import { formatMoney } from '../api.js'
  import StockBadge from './StockBadge.svelte'

  let { products = [], storesById = new Map(), compareItems = [], onCompare } = $props()
</script>

<div class="table-wrap">
  <table>
    <thead>
      <tr>
        <th>Producto</th>
        <th>Tienda</th>
        <th>Precio</th>
        <th>Stock</th>
        <th></th>
      </tr>
    </thead>
    <tbody>
      {#each products as product (product.id)}
        {@const store = storesById.get(product.store_id)}
        {@const color = STORE_COLORS[product.store_id] ?? DEFAULT_STORE_COLOR}
        {@const isCompared = compareItems.some(p => p.id === product.id)}
        <tr class:compared={isCompared}>
          <td class="td-product">
            <span class="product-name">{product.name}</span>
            {#if product.sku}
              <span class="sku">SKU {product.sku}</span>
            {/if}
          </td>
          <td>
            <span
              class="store-badge"
              style="background: {color.bg}; border-color: {color.border}; color: {color.text}"
            >
              {store?.name ?? product.store_id}
            </span>
          </td>
          <td class="td-price">{formatMoney(product)}</td>
          <td><StockBadge status={product.stock_status} /></td>
          <td class="td-actions">
            <a href={product.source_url} target="_blank" rel="noreferrer">Ver</a>
            <label class="compare-label">
              <input
                type="checkbox"
                checked={isCompared}
                onchange={() => onCompare(product)}
              />
            </label>
          </td>
        </tr>
      {/each}
    </tbody>
  </table>
</div>

<style>
  .table-wrap {
    overflow-x: auto;
  }

  table {
    width: 100%;
    border-collapse: collapse;
    min-width: 560px;
  }

  th {
    padding: 12px 16px;
    background: var(--bg-base);
    color: var(--text-secondary);
    font-size: 12px;
    font-weight: 700;
    text-transform: uppercase;
    letter-spacing: 0.06em;
    text-align: left;
    border-bottom: 1px solid var(--border);
    white-space: nowrap;
  }

  td {
    padding: 14px 16px;
    border-bottom: 1px solid var(--border);
    vertical-align: middle;
  }

  tr:last-child td {
    border-bottom: 0;
  }

  tr {
    transition: background 120ms ease;
  }

  tr:hover td {
    background: rgba(20, 184, 166, 0.04);
  }

  tr:hover td:first-child {
    box-shadow: inset 3px 0 0 var(--accent);
  }

  tr.compared td {
    background: rgba(20, 184, 166, 0.06);
  }

  .td-product {
    min-width: 220px;
  }

  .product-name {
    display: block;
    color: var(--text-primary);
    font-weight: 700;
    font-size: 14px;
    line-height: 1.4;
  }

  .sku {
    display: block;
    color: var(--text-secondary);
    font-size: 12px;
    margin-top: 2px;
  }

  .store-badge {
    display: inline-block;
    padding: 3px 10px;
    border-radius: 999px;
    font-size: 12px;
    font-weight: 700;
    border: 1px solid;
    white-space: nowrap;
  }

  .td-price {
    color: var(--accent);
    font-weight: 800;
    font-size: 15px;
    white-space: nowrap;
  }

  .td-actions {
    display: flex;
    align-items: center;
    gap: 12px;
    white-space: nowrap;
  }

  a {
    color: var(--accent);
    font-size: 13px;
    font-weight: 700;
  }

  .compare-label {
    cursor: pointer;
  }

  .compare-label input[type="checkbox"] {
    accent-color: var(--accent);
    width: 15px;
    height: 15px;
    cursor: pointer;
  }
</style>
```

- [ ] **Step 2: Commit**

```bash
git add web/src/components/ProductTable.svelte
git commit -m "feat: ProductTable dark component"
```

---

## Task 8: ProductGrid component

**Files:**
- Create: `web/src/components/ProductGrid.svelte`

- [ ] **Step 1: Create `web/src/components/ProductGrid.svelte`**

```svelte
<script>
  import ProductCard from './ProductCard.svelte'

  let { products = [], storesById = new Map(), compareItems = [], onCompare } = $props()
</script>

<div class="grid">
  {#each products as product (product.id)}
    <ProductCard
      {product}
      {storesById}
      {compareItems}
      {onCompare}
    />
  {/each}
</div>

<style>
  .grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
    gap: 16px;
    padding: 20px;
  }

  @media (max-width: 600px) {
    .grid {
      grid-template-columns: 1fr;
      padding: 16px;
    }
  }
</style>
```

- [ ] **Step 2: Commit**

```bash
git add web/src/components/ProductGrid.svelte
git commit -m "feat: ProductGrid component"
```

---

## Task 9: ResultsPanel component

**Files:**
- Create: `web/src/components/ResultsPanel.svelte`

- [ ] **Step 1: Create `web/src/components/ResultsPanel.svelte`**

```svelte
<script>
  import { fly } from 'svelte/transition'
  import { sortProducts } from '../lib/search.js'
  import { formatMoney } from '../api.js'
  import ProductTable from './ProductTable.svelte'
  import ProductGrid from './ProductGrid.svelte'
  import SkeletonLoader from './SkeletonLoader.svelte'

  let {
    products = [],
    storesById = new Map(),
    loading = false,
    error = '',
    compareItems = [],
    onCompare,
    onOpenDrawer,
  } = $props()

  let viewMode = $state('table')
  let sortBy = $state('price_asc')

  const sortedProducts = $derived(sortProducts(products, sortBy))

  const resultLabel = $derived(
    loading ? 'Buscando...' : `${products.length} producto${products.length === 1 ? '' : 's'}`
  )

  const SORT_OPTIONS = [
    { value: 'price_asc',  label: 'Precio: menor a mayor' },
    { value: 'price_desc', label: 'Precio: mayor a menor' },
    { value: 'name_asc',   label: 'Nombre A–Z' },
  ]
</script>

<div class="panel" in:fly={{ y: 24, duration: 200 }}>
  <div class="panel-header">
    <span class="result-label" aria-live="polite">{error || resultLabel}</span>

    <div class="panel-controls">
      <select bind:value={sortBy} class="sort-select" disabled={loading}>
        {#each SORT_OPTIONS as opt}
          <option value={opt.value}>{opt.label}</option>
        {/each}
      </select>

      <div class="view-toggle" role="group" aria-label="Vista">
        <button
          class="toggle-btn"
          class:active={viewMode === 'table'}
          onclick={() => (viewMode = 'table')}
          title="Vista tabla"
        >
          <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="2" stroke="currentColor" width="16" height="16">
            <path stroke-linecap="round" stroke-linejoin="round" d="M3.375 19.5h17.25m-17.25 0a1.125 1.125 0 0 1-1.125-1.125M3.375 19.5h7.5c.621 0 1.125-.504 1.125-1.125m-9.75 0V5.625m0 12.75v-1.5c0-.621.504-1.125 1.125-1.125m18.375 2.625V5.625m0 12.75c0 .621-.504 1.125-1.125 1.125m1.125-1.125v-1.5c0-.621-.504-1.125-1.125-1.125m0 3.75h-7.5A1.125 1.125 0 0 1 12 18.375m9.75-12.75c0-.621-.504-1.125-1.125-1.125H3.375c-.621 0-1.125.504-1.125 1.125m19.5 0v1.5c0 .621-.504 1.125-1.125 1.125M2.25 5.625v1.5c0 .621.504 1.125 1.125 1.125m0 0h17.25m-17.25 0c-.621 0-1.125.504-1.125 1.125v1.5c0 .621.504 1.125 1.125 1.125m17.25-3.75h1.5m-1.5 0c-.621 0-1.125.504-1.125 1.125v1.5c0 .621.504 1.125 1.125 1.125m-2.25 0c.621 0 1.125.504 1.125 1.125v1.5" />
          </svg>
        </button>
        <button
          class="toggle-btn"
          class:active={viewMode === 'grid'}
          onclick={() => (viewMode = 'grid')}
          title="Vista grilla"
        >
          <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="2" stroke="currentColor" width="16" height="16">
            <path stroke-linecap="round" stroke-linejoin="round" d="M3.75 6A2.25 2.25 0 0 1 6 3.75h2.25A2.25 2.25 0 0 1 10.5 6v2.25a2.25 2.25 0 0 1-2.25 2.25H6a2.25 2.25 0 0 1-2.25-2.25V6ZM3.75 15.75A2.25 2.25 0 0 1 6 13.5h2.25a2.25 2.25 0 0 1 2.25 2.25V18a2.25 2.25 0 0 1-2.25 2.25H6A2.25 2.25 0 0 1 3.75 18v-2.25ZM13.5 6a2.25 2.25 0 0 1 2.25-2.25H18A2.25 2.25 0 0 1 20.25 6v2.25A2.25 2.25 0 0 1 18 10.5h-2.25a2.25 2.25 0 0 1-2.25-2.25V6ZM13.5 15.75a2.25 2.25 0 0 1 2.25-2.25H18a2.25 2.25 0 0 1 2.25 2.25V18A2.25 2.25 0 0 1 18 20.25h-2.25A2.25 2.25 0 0 1 13.5 18v-2.25Z" />
          </svg>
        </button>
      </div>
    </div>
  </div>

  <div class="panel-body">
    {#if error}
      <div class="state error">{error}</div>
    {:else if loading}
      <SkeletonLoader variant={viewMode} count={viewMode === 'grid' ? 6 : 8} />
    {:else if sortedProducts.length === 0}
      <div class="state">No hay productos para esos filtros.</div>
    {:else if viewMode === 'table'}
      <ProductTable
        products={sortedProducts}
        {storesById}
        {compareItems}
        {onCompare}
      />
    {:else}
      <ProductGrid
        products={sortedProducts}
        {storesById}
        {compareItems}
        {onCompare}
      />
    {/if}
  </div>
</div>

{#if compareItems.length > 0}
  <div class="compare-bar" in:fly={{ y: 64, duration: 200 }}>
    <div class="compare-bar-items">
      {#each compareItems as item}
        <span class="compare-item">{item.name.slice(0, 24)}{item.name.length > 24 ? '…' : ''}</span>
      {/each}
    </div>
    <button class="compare-btn" onclick={onOpenDrawer} disabled={compareItems.length < 2}>
      Comparar {compareItems.length} productos →
    </button>
  </div>
{/if}

<style>
  .panel {
    width: min(1180px, calc(100% - 48px));
    margin: 0 auto;
    padding: 24px 0 120px;
  }

  .panel-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 12px;
    margin-bottom: 16px;
    flex-wrap: wrap;
  }

  .result-label {
    color: var(--text-secondary);
    font-size: 14px;
    font-weight: 600;
  }

  .panel-controls {
    display: flex;
    align-items: center;
    gap: 10px;
  }

  .sort-select {
    height: 36px;
    padding: 0 10px;
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 8px;
    color: var(--text-primary);
    font-size: 13px;
    cursor: pointer;
  }

  .sort-select:disabled {
    opacity: 0.5;
    cursor: wait;
  }

  .view-toggle {
    display: flex;
    border: 1px solid var(--border);
    border-radius: 8px;
    overflow: hidden;
  }

  .toggle-btn {
    width: 36px;
    height: 36px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: var(--bg-card);
    border: none;
    color: var(--text-secondary);
    cursor: pointer;
    transition: all 150ms ease;
  }

  .toggle-btn:first-child {
    border-right: 1px solid var(--border);
  }

  .toggle-btn:hover {
    color: var(--text-primary);
  }

  .toggle-btn.active {
    background: var(--accent);
    color: #0a0f1e;
  }

  .panel-body {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 12px;
    overflow: hidden;
  }

  .state {
    padding: 48px 16px;
    text-align: center;
    color: var(--text-secondary);
    font-size: 15px;
  }

  .error {
    color: #fca5a5;
  }

  .compare-bar {
    position: fixed;
    bottom: 24px;
    left: 50%;
    transform: translateX(-50%);
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 14px;
    padding: 12px 20px;
    display: flex;
    align-items: center;
    gap: 16px;
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.6);
    z-index: 100;
    max-width: calc(100vw - 40px);
  }

  .compare-bar-items {
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
  }

  .compare-item {
    font-size: 12px;
    color: var(--text-secondary);
    background: var(--bg-base);
    padding: 4px 10px;
    border-radius: 6px;
    border: 1px solid var(--border);
  }

  .compare-btn {
    white-space: nowrap;
    padding: 8px 18px;
    background: var(--accent);
    border: none;
    border-radius: 8px;
    color: #0a0f1e;
    font-weight: 700;
    font-size: 13px;
    cursor: pointer;
    transition: background 150ms ease;
  }

  .compare-btn:hover:not(:disabled) {
    background: var(--accent-hover);
  }

  .compare-btn:disabled {
    opacity: 0.5;
    cursor: default;
  }

  @media (max-width: 600px) {
    .panel {
      width: 100%;
      padding: 16px 0 120px;
    }
  }
</style>
```

- [ ] **Step 2: Commit**

```bash
git add web/src/components/ResultsPanel.svelte
git commit -m "feat: ResultsPanel with sort, toggle, and compare bar"
```

---

## Task 10: CompareDrawer component

**Files:**
- Create: `web/src/components/CompareDrawer.svelte`

- [ ] **Step 1: Create `web/src/components/CompareDrawer.svelte`**

```svelte
<script>
  import { fly, fade } from 'svelte/transition'
  import { formatMoney } from '../api.js'
  import { STORE_COLORS, DEFAULT_STORE_COLOR } from '../lib/constants.js'
  import StockBadge from './StockBadge.svelte'

  let { items = [], storesById = new Map(), onClose, onRemove } = $props()

  const lowestPrice = $derived(
    items.reduce((min, p) => {
      if (p.price === null) return min
      if (min === null) return p.price
      return p.price < min ? p.price : min
    }, null)
  )
</script>

<!-- svelte-ignore a11y_click_events_have_key_events a11y_no_static_element_interactions -->
<div class="backdrop" transition:fade={{ duration: 200 }} onclick={onClose}></div>

<aside class="drawer" transition:fly={{ x: '100%', duration: 250, opacity: 1 }}>
  <div class="drawer-header">
    <h2>Comparar productos</h2>
    <button class="close-btn" onclick={onClose} aria-label="Cerrar">
      <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="2.5" stroke="currentColor" width="20" height="20">
        <path stroke-linecap="round" stroke-linejoin="round" d="M6 18 18 6M6 6l12 12" />
      </svg>
    </button>
  </div>

  <div class="compare-grid" style="--cols: {items.length}">
    {#each items as product (product.id)}
      {@const store = storesById.get(product.store_id)}
      {@const color = STORE_COLORS[product.store_id] ?? DEFAULT_STORE_COLOR}
      {@const isBest = product.price !== null && product.price === lowestPrice}
      <div class="compare-col" class:best={isBest}>
        {#if isBest}
          <div class="best-badge">Mejor precio</div>
        {:else}
          <div class="best-placeholder"></div>
        {/if}

        <button class="remove-btn" onclick={() => onRemove(product)} title="Quitar">✕</button>

        <p class="compare-name">{product.name}</p>

        <span
          class="store-badge"
          style="background: {color.bg}; border-color: {color.border}; color: {color.text}"
        >
          {store?.name ?? product.store_id}
        </span>

        <p class="compare-price" class:best-price={isBest}>{formatMoney(product)}</p>

        <StockBadge status={product.stock_status} />

        <a
          href={product.source_url}
          target="_blank"
          rel="noreferrer"
          class="compare-link"
        >
          Ver en tienda →
        </a>
      </div>
    {/each}
  </div>
</aside>

<style>
  .backdrop {
    position: fixed;
    inset: 0;
    background: rgba(0, 0, 0, 0.6);
    z-index: 200;
  }

  .drawer {
    position: fixed;
    top: 0;
    right: 0;
    bottom: 0;
    width: min(80vw, 860px);
    background: var(--bg-card);
    border-left: 1px solid var(--border);
    z-index: 201;
    overflow-y: auto;
    display: flex;
    flex-direction: column;
  }

  .drawer-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 24px 28px 20px;
    border-bottom: 1px solid var(--border);
    position: sticky;
    top: 0;
    background: var(--bg-card);
    z-index: 1;
  }

  h2 {
    margin: 0;
    font-size: 18px;
    font-weight: 800;
    color: var(--text-primary);
  }

  .close-btn {
    background: none;
    border: none;
    color: var(--text-secondary);
    cursor: pointer;
    padding: 4px;
    border-radius: 6px;
    transition: color 150ms ease;
  }

  .close-btn:hover {
    color: var(--text-primary);
  }

  .compare-grid {
    display: grid;
    grid-template-columns: repeat(var(--cols, 2), 1fr);
    gap: 1px;
    background: var(--border);
    flex: 1;
  }

  .compare-col {
    background: var(--bg-card);
    padding: 24px 20px;
    display: flex;
    flex-direction: column;
    gap: 12px;
    position: relative;
  }

  .compare-col.best {
    background: rgba(20, 184, 166, 0.04);
  }

  .best-badge {
    display: inline-block;
    padding: 4px 10px;
    background: var(--accent);
    color: #0a0f1e;
    border-radius: 999px;
    font-size: 12px;
    font-weight: 700;
    align-self: flex-start;
  }

  .best-placeholder {
    height: 26px;
  }

  .remove-btn {
    position: absolute;
    top: 12px;
    right: 12px;
    background: none;
    border: none;
    color: var(--text-secondary);
    cursor: pointer;
    font-size: 12px;
    padding: 4px;
    border-radius: 4px;
    transition: color 150ms ease;
  }

  .remove-btn:hover {
    color: var(--text-primary);
  }

  .compare-name {
    margin: 0;
    color: var(--text-primary);
    font-weight: 700;
    font-size: 14px;
    line-height: 1.4;
  }

  .store-badge {
    display: inline-block;
    padding: 3px 10px;
    border-radius: 999px;
    font-size: 12px;
    font-weight: 700;
    border: 1px solid;
    align-self: flex-start;
  }

  .compare-price {
    margin: 0;
    font-size: 22px;
    font-weight: 800;
    color: var(--text-secondary);
  }

  .compare-price.best-price {
    color: var(--accent);
  }

  .compare-link {
    font-size: 13px;
    font-weight: 700;
    color: var(--accent);
    margin-top: auto;
  }

  @media (max-width: 600px) {
    .drawer {
      width: 100vw;
    }

    .compare-grid {
      grid-template-columns: 1fr;
    }
  }
</style>
```

- [ ] **Step 2: Commit**

```bash
git add web/src/components/CompareDrawer.svelte
git commit -m "feat: CompareDrawer slide-in panel"
```

---

## Task 11: StoresCatalog component

**Files:**
- Create: `web/src/components/StoresCatalog.svelte`

- [ ] **Step 1: Create `web/src/components/StoresCatalog.svelte`**

```svelte
<script>
  import { fade } from 'svelte/transition'
  import { STORE_COLORS, DEFAULT_STORE_COLOR } from '../lib/constants.js'

  let { stores = [], onSelectStore, onBack } = $props()

  const PLATFORM_LABELS = {
    prestashop:  'PrestaShop',
    woocommerce: 'WooCommerce',
    tiendanube:  'Tienda Nube',
    wordpress:   'WordPress',
    odoo:        'Odoo',
    vtex:        'VTEX',
  }
</script>

<div class="catalog" in:fade={{ duration: 150 }}>
  <div class="catalog-header">
    <button class="back-btn" onclick={onBack}>← Volver</button>
    <div>
      <p class="eyebrow">Find Materials</p>
      <h1>Explorar tiendas</h1>
    </div>
  </div>

  <div class="stores-grid">
    {#each stores as store}
      {@const color = STORE_COLORS[store.id] ?? DEFAULT_STORE_COLOR}
      <article
        class="store-card"
        style="--sc-border: {color.border}; --sc-bg: {color.bg}; --sc-text: {color.text}"
      >
        <div class="store-card-top">
          <span class="store-name">{store.name}</span>
          {#if store.platform}
            <span class="platform-tag">{PLATFORM_LABELS[store.platform] ?? store.platform}</span>
          {/if}
        </div>
        <div class="store-card-footer">
          <a href={store.base_url} target="_blank" rel="noreferrer" class="store-url">
            {store.base_url?.replace(/^https?:\/\//, '').replace(/\/$/, '')}
          </a>
          <button class="explore-btn" onclick={() => onSelectStore(store.id)}>
            Explorar →
          </button>
        </div>
      </article>
    {/each}
  </div>
</div>

<style>
  .catalog {
    width: min(1180px, calc(100% - 48px));
    margin: 0 auto;
    padding: 32px 0;
  }

  .catalog-header {
    margin-bottom: 32px;
  }

  .back-btn {
    background: none;
    border: none;
    color: var(--text-secondary);
    cursor: pointer;
    font-size: 14px;
    font-weight: 600;
    padding: 0;
    margin-bottom: 16px;
    transition: color 150ms ease;
  }

  .back-btn:hover {
    color: var(--text-primary);
  }

  .eyebrow {
    margin: 0 0 4px;
    color: var(--accent);
    font-size: 12px;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.08em;
  }

  h1 {
    margin: 0;
    color: var(--text-primary);
    font-size: 28px;
    font-weight: 800;
    letter-spacing: -0.02em;
  }

  .stores-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
    gap: 16px;
  }

  .store-card {
    background: var(--bg-card);
    border: 1px solid var(--sc-border, var(--border));
    border-radius: 12px;
    padding: 20px;
    display: flex;
    flex-direction: column;
    gap: 16px;
    transition: transform 150ms ease, box-shadow 150ms ease;
  }

  .store-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.4);
  }

  .store-card-top {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 8px;
  }

  .store-name {
    font-size: 17px;
    font-weight: 800;
    color: var(--sc-text, var(--text-primary));
  }

  .platform-tag {
    font-size: 11px;
    font-weight: 700;
    color: var(--text-secondary);
    background: var(--bg-base);
    padding: 3px 8px;
    border-radius: 6px;
    border: 1px solid var(--border);
    white-space: nowrap;
  }

  .store-card-footer {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    padding-top: 12px;
    border-top: 1px solid var(--border);
  }

  .store-url {
    font-size: 12px;
    color: var(--text-secondary);
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
    max-width: 160px;
  }

  .store-url:hover {
    color: var(--text-primary);
  }

  .explore-btn {
    padding: 7px 16px;
    background: var(--sc-bg, var(--bg-base));
    border: 1px solid var(--sc-border, var(--border));
    border-radius: 8px;
    color: var(--sc-text, var(--accent));
    font-size: 13px;
    font-weight: 700;
    cursor: pointer;
    white-space: nowrap;
    transition: all 150ms ease;
  }

  .explore-btn:hover {
    filter: brightness(1.2);
  }

  @media (max-width: 600px) {
    .catalog {
      width: calc(100% - 32px);
    }
  }
</style>
```

- [ ] **Step 2: Commit**

```bash
git add web/src/components/StoresCatalog.svelte
git commit -m "feat: StoresCatalog grid component"
```

---

## Task 12: Refactor App.svelte — wire everything together

**Files:**
- Modify: `web/src/App.svelte`

- [ ] **Step 1: Replace `web/src/App.svelte` with the orchestrator**

Replace the entire content with:

```svelte
<script>
  import { onMount } from 'svelte'
  import { fetchStores } from './api.js'
  import { multiStoreFetch, debounce } from './lib/search.js'
  import HeroSearch from './components/HeroSearch.svelte'
  import ResultsPanel from './components/ResultsPanel.svelte'
  import CompareDrawer from './components/CompareDrawer.svelte'
  import StoresCatalog from './components/StoresCatalog.svelte'

  let currentView = $state('search')
  let query = $state('')
  let selectedStores = $state([])
  let stockStatus = $state('')
  let products = $state([])
  let stores = $state([])
  let loading = $state(true)
  let error = $state('')
  let compareItems = $state([])
  let drawerOpen = $state(false)

  const storesById = $derived(new Map(stores.map(s => [s.id, s])))

  async function runSearch() {
    loading = true
    error = ''
    try {
      products = await multiStoreFetch({ query, selectedStores, stockStatus })
    } catch (err) {
      products = []
      error = err.message
    } finally {
      loading = false
    }
  }

  const debouncedSearch = debounce(runSearch, 300)

  function handleQueryChange(newQuery) {
    query = newQuery
    debouncedSearch()
  }

  function handleStoreToggle(storeId) {
    if (selectedStores.includes(storeId)) {
      selectedStores = selectedStores.filter(id => id !== storeId)
    } else {
      selectedStores = [...selectedStores, storeId]
    }
    runSearch()
  }

  function handleStockChange(status) {
    stockStatus = status
    runSearch()
  }

  function toggleCompare(product) {
    const idx = compareItems.findIndex(p => p.id === product.id)
    if (idx >= 0) {
      compareItems = compareItems.filter((_, i) => i !== idx)
    } else if (compareItems.length < 4) {
      compareItems = [...compareItems, product]
    } else {
      compareItems = [...compareItems.slice(1), product]
    }
  }

  function handleSelectStore(storeId) {
    selectedStores = [storeId]
    currentView = 'search'
    runSearch()
  }

  onMount(async () => {
    try {
      stores = await fetchStores()
    } catch (err) {
      error = err.message
    }
    await runSearch()
  })
</script>

{#if currentView === 'search'}
  <HeroSearch
    {stores}
    {query}
    {selectedStores}
    {stockStatus}
    onQueryChange={handleQueryChange}
    onStoreToggle={handleStoreToggle}
    onStockChange={handleStockChange}
    onViewCatalog={() => (currentView = 'catalog')}
  />
  <ResultsPanel
    {products}
    {storesById}
    {loading}
    {error}
    {compareItems}
    onCompare={toggleCompare}
    onOpenDrawer={() => (drawerOpen = true)}
  />
{:else}
  <StoresCatalog
    {stores}
    onSelectStore={handleSelectStore}
    onBack={() => (currentView = 'search')}
  />
{/if}

{#if drawerOpen}
  <CompareDrawer
    items={compareItems}
    {storesById}
    onClose={() => (drawerOpen = false)}
    onRemove={toggleCompare}
  />
{/if}
```

- [ ] **Step 2: Run the dev server and verify the full UI**

```bash
cd web && npm run dev
```

Open http://localhost:5173 and verify:
- Dark hero appears with search input and store chips
- Typing in search triggers debounced search (300ms delay)
- Clicking a store chip filters results to that store
- Clicking a stock pill filters by stock status
- Results show in table view by default; toggling to grid shows cards
- Sort dropdown changes product order
- Checking "Comparar" on products shows the floating bar at the bottom
- Clicking "Comparar N productos →" opens the slide-in drawer
- Clicking "Explorar tiendas →" shows the store catalog grid
- Clicking "Explorar →" on a store card navigates back to search filtered by that store

- [ ] **Step 3: Run tests — verify all pass**

```bash
cd web && npm test
```

Expected: all tests PASS.

- [ ] **Step 4: Commit**

```bash
git add web/src/App.svelte
git commit -m "feat: refactor App.svelte as thin orchestrator, complete premium frontend"
```
