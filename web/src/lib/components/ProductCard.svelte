<script>
  import StockBadge from './StockBadge.svelte'
  import ImageWithFallback from './ImageWithFallback.svelte'
  import { formatMoney } from '$lib/api.js'
  import { STORE_COLORS, DEFAULT_STORE_COLOR, STORE_NAMES } from '$lib/constants.js'

  let { product } = $props()
  const colors = $derived(STORE_COLORS[product.store_id] ?? DEFAULT_STORE_COLOR)
  const storeName = $derived(STORE_NAMES[product.store_id] ?? product.store_id)
</script>

<div class="hover-lift" style="
  background:var(--surface);border:1.5px solid var(--border);
  border-radius:14px;overflow:hidden;
">
  <div style="position:relative;aspect-ratio:1/1;overflow:hidden;background:var(--bg)">
    <ImageWithFallback
      src={product.image_url}
      alt={product.name}
      style="width:100%;height:100%;object-fit:cover;transition:transform 300ms"
    />
    <div style="position:absolute;top:8px;left:8px;z-index:1">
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
    <div style="margin-bottom:10px">
      <span style="
        display:inline-flex;align-items:center;gap:5px;
        padding:2px 8px;border-radius:999px;font-size:11px;font-weight:600;
        color:{colors.text};background:{colors.bg};border:1px solid {colors.border};
      ">
        <span style="width:5px;height:5px;border-radius:50%;background:{colors.border};flex-shrink:0"></span>
        {storeName}
      </span>
    </div>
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
