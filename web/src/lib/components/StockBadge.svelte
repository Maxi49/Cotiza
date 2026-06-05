<script>
  let { status } = $props()

  const config = {
    in_stock: { label: 'Con stock', color: 'var(--stock-in)' },
    out_of_stock: { label: 'Sin stock', color: 'var(--stock-out)' },
    quote_only: { label: 'Consultar', color: 'var(--stock-quote)' },
    unknown: { label: 'Sin dato', color: 'var(--text-muted)' },
  }

  const { label, color } = config[status] ?? config.unknown
</script>

<span style="
  display: inline-flex;
  align-items: center;
  gap: 5px;
  padding: 3px 10px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 600;
  color: {color};
  background: var(--surface);
  border: 1px solid color-mix(in srgb, {color} 50%, transparent);
  white-space: nowrap;
">
  <span style="width:6px;height:6px;border-radius:50%;background:{color};flex-shrink:0"></span>
  {label}
</span>
