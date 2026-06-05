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
