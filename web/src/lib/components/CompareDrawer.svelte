<script>
  import { formatMoney } from '$lib/api.js'
  import StockBadge from './StockBadge.svelte'

  let { items, onClose } = $props()
</script>

<div
  onclick={onClose}
  style="position:fixed;inset:0;background:rgba(0,0,0,0.4);z-index:90;backdrop-filter:blur(2px)"
></div>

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
