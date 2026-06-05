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
