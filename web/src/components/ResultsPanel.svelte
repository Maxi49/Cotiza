<script>
  import { fly } from 'svelte/transition'
  import { sortProducts } from '../lib/search.js'
  import ProductTable from './ProductTable.svelte'
  import ProductGrid from './ProductGrid.svelte'
  import SkeletonLoader from './SkeletonLoader.svelte'

  let {
    products = [],
    storesById = new Map(),
    loading = false,
    error = '',
    hasFilters = false,
    compareItems = [],
    onCompare,
    onOpenDrawer,
  } = $props()

  let viewMode = $state('table')
  let sortBy = $state('price_asc')

  const sortedProducts = $derived(sortProducts(products, sortBy))

  const resultLabel = $derived(
    loading
      ? 'Buscando...'
      : !hasFilters
        ? ''
        : `${products.length} producto${products.length === 1 ? '' : 's'}`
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
    {:else if !hasFilters}
      <div class="state">Buscá un producto o seleccioná una tienda para ver resultados.</div>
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
      Comparar {compareItems.length} producto{compareItems.length === 1 ? '' : 's'} →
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
