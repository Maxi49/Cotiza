<script>
  import CompareDrawer from './CompareDrawer.svelte'

  let { items, onClear } = $props()
  let drawerOpen = $state(false)

  function openDrawer() { if (items.length >= 2) drawerOpen = true }
  function closeDrawer() { drawerOpen = false }
</script>

<div style="
  position:fixed;bottom:24px;left:50%;transform:translateX(-50%);
  z-index:80;display:flex;align-items:center;gap:12px;
  background:var(--text);color:var(--bg);
  padding:12px 20px;border-radius:16px;
  box-shadow:0 8px 32px rgba(0,0,0,0.25);
  font-size:14px;
">
  <span style="font-weight:700">{items.length} seleccionado{items.length !== 1 ? 's' : ''}</span>
  <span style="color:var(--text-muted);font-size:12px;max-width:200px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">
    {items.slice(0,2).map(p => p.name.slice(0,20)).join(', ')}{items.length > 2 ? '...' : ''}
  </span>
  <button
    onclick={openDrawer}
    disabled={items.length < 2}
    style="
      padding:8px 18px;border-radius:10px;border:none;
      cursor:{items.length < 2 ? 'not-allowed' : 'pointer'};
      background:var(--accent);color:white;font-size:13px;font-weight:700;
      opacity:{items.length < 2 ? '0.5' : '1'};
    "
  >
    Comparar {items.length} →
  </button>
  <button
    onclick={onClear}
    style="background:none;border:none;cursor:pointer;color:var(--text-muted);padding:4px;flex-shrink:0"
  >
    <svg width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
      <line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/>
    </svg>
  </button>
</div>

{#if drawerOpen}
  <CompareDrawer {items} onClose={closeDrawer} />
{/if}
