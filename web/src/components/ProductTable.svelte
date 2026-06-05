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
            <div class="actions-inner">
            <a class="btn-ver" href={product.source_url} target="_blank" rel="noreferrer">
              Ver
              <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="2" stroke="currentColor" width="12" height="12">
                <path stroke-linecap="round" stroke-linejoin="round" d="M13.5 6H5.25A2.25 2.25 0 0 0 3 8.25v10.5A2.25 2.25 0 0 0 5.25 21h10.5A2.25 2.25 0 0 0 18 18.75V10.5m-10.5 6L21 3m0 0h-5.25M21 3v5.25" />
              </svg>
            </a>
            <button
              class="btn-compare"
              class:active={isCompared}
              onclick={() => onCompare(product)}
              title={isCompared ? 'Quitar de comparación' : 'Agregar a comparación'}
            >
              {#if isCompared}
                <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="2.5" stroke="currentColor" width="13" height="13">
                  <path stroke-linecap="round" stroke-linejoin="round" d="m4.5 12.75 6 6 9-13.5" />
                </svg>
              {:else}
                <svg xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="2.5" stroke="currentColor" width="13" height="13">
                  <path stroke-linecap="round" stroke-linejoin="round" d="M12 4.5v15m7.5-7.5h-15" />
                </svg>
              {/if}
            </button>
            </div>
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
    white-space: nowrap;
  }

  .actions-inner {
    display: flex;
    align-items: center;
    gap: 8px;
  }

  .btn-ver {
    display: inline-flex;
    align-items: center;
    gap: 4px;
    padding: 5px 10px;
    border: 1px solid var(--border);
    border-radius: 6px;
    background: transparent;
    color: var(--text-primary);
    font-size: 12px;
    font-weight: 600;
    text-decoration: none;
    transition: all 120ms ease;
  }

  .btn-ver:hover {
    border-color: var(--accent);
    color: var(--accent);
    background: rgba(20, 184, 166, 0.08);
  }

  .btn-compare {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    width: 28px;
    height: 28px;
    border: 1px solid var(--border);
    border-radius: 6px;
    background: transparent;
    color: var(--text-secondary);
    cursor: pointer;
    transition: all 120ms ease;
    flex-shrink: 0;
  }

  .btn-compare:hover {
    border-color: var(--accent);
    color: var(--accent);
    background: rgba(20, 184, 166, 0.08);
  }

  .btn-compare.active {
    border-color: var(--accent);
    background: var(--accent);
    color: #0a0f1e;
  }
</style>
