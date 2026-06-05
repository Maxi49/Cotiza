<script>
  import { STORE_COLORS, DEFAULT_STORE_COLOR } from '$lib/constants.js'

  let { store } = $props()

  const colors = STORE_COLORS[store.id] ?? DEFAULT_STORE_COLOR
  const initials = store.name.split(' ').map(w => w[0]).join('').slice(0, 2).toUpperCase()
  let logoFailed = $state(false)
</script>

<a href="/tiendas/{store.id}" style="display:block;text-decoration:none">
  <div class="hover-lift" style="
    background:var(--surface);border:1.5px solid var(--border);
    border-radius:14px;overflow:hidden;
  ">
    <div style="height:4px;background:{colors.border}"></div>
    <div style="padding:20px">
      <div style="display:flex;align-items:center;gap:12px;margin-bottom:14px">
        <div style="
          width:48px;height:48px;border-radius:11px;
          background:{colors.bg};border:1.5px solid {colors.border};
          overflow:hidden;display:flex;align-items:center;justify-content:center;padding:6px;
          flex-shrink:0;
        ">
          {#if store.logo_url && !logoFailed}
            <img
              src={store.logo_url}
              alt={store.name}
              style="width:100%;height:100%;object-fit:contain;display:block"
              onerror={() => logoFailed = true}
            />
          {:else}
            <span style="font-size:13px;font-weight:900;color:{colors.text}">{initials}</span>
          {/if}
        </div>
        <div>
          <div style="font-size:16px;font-weight:800;color:var(--text)">{store.name}</div>
          <div style="font-size:12px;color:var(--text-muted);text-transform:capitalize">{store.platform}</div>
        </div>
      </div>
    </div>
    <div style="padding:12px 20px;border-top:1px solid var(--border);display:flex;justify-content:space-between;align-items:center;background:var(--bg)">
      <span style="
        font-size:11px;color:var(--text-muted);
        background:var(--border);padding:3px 9px;border-radius:999px;font-weight:600;
        text-transform:capitalize;
      ">{store.platform}</span>
      <span style="font-size:12px;font-weight:700;color:var(--accent)">Ver tienda →</span>
    </div>
  </div>
</a>
