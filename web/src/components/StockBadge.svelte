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
