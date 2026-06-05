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

<article class="card" transition:fade={{ duration: 150 }}>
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
