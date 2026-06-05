<script>
  let { page = 0, total = 0, pageSize = 48, onPageChange } = $props()
  const totalPages = $derived(Math.max(1, Math.ceil(total / pageSize)))
  const from = $derived(total === 0 ? 0 : page * pageSize + 1)
  const to = $derived(Math.min((page + 1) * pageSize, total))
</script>

{#if totalPages > 1}
<div style="display:flex;align-items:center;justify-content:center;gap:16px;padding:32px 0">
  <button
    onclick={() => onPageChange(page - 1)}
    disabled={page === 0}
    style="
      padding:8px 18px;border-radius:8px;border:1.5px solid var(--border);
      background:var(--surface);color:var(--text);font-size:13px;font-weight:600;
      cursor:pointer;transition:background 150ms;
      opacity:{page === 0 ? 0.4 : 1};
    "
  >← Anterior</button>

  <span style="font-size:14px;color:var(--text-secondary)">
    {from}–{to} de <strong style="color:var(--text)">{total}</strong>
  </span>

  <button
    onclick={() => onPageChange(page + 1)}
    disabled={page >= totalPages - 1}
    style="
      padding:8px 18px;border-radius:8px;border:1.5px solid var(--border);
      background:var(--surface);color:var(--text);font-size:13px;font-weight:600;
      cursor:pointer;transition:background 150ms;
      opacity:{page >= totalPages - 1 ? 0.4 : 1};
    "
  >Siguiente →</button>
</div>
{/if}
