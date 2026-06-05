<script>
  import { goto } from '$app/navigation'
  import { fetchStores } from '$lib/api.js'
  import { STORE_COLORS, DEFAULT_STORE_COLOR } from '$lib/constants.js'

  let query = $state('')
  let stores = $state([])

  async function loadStores() {
    try { stores = await fetchStores() } catch {}
  }

  $effect(() => { loadStores() })

  function handleSearch(e) {
    e.preventDefault()
    if (query.trim()) goto(`/buscar?q=${encodeURIComponent(query.trim())}`)
  }

  const categories = [
    { label: 'Cables', q: 'cable' },
    { label: 'Iluminación', q: 'lampara' },
    { label: 'Herramientas', q: 'herramienta' },
    { label: 'Pisos', q: 'piso' },
    { label: 'Interruptores', q: 'interruptor' },
    { label: 'Caños', q: 'caño' },
  ]

  const featuredStores = $derived(stores.slice(0, 3))
  const remainingCount = $derived(Math.max(0, stores.length - 3))
</script>

<svelte:head>
  <title>Cotizá — Comparador de precios</title>
</svelte:head>

<div style="max-width:1280px;margin:0 auto;padding:0 24px">

  <!-- Hero -->
  <section style="text-align:center;padding:80px 0 60px">
    <div style="
      display:inline-flex;align-items:center;gap:8px;
      padding:6px 16px;border-radius:999px;
      background:color-mix(in srgb,var(--accent) 10%,transparent);
      color:var(--accent);font-size:13px;font-weight:600;
      margin-bottom:24px;
    ">
      <span style="width:7px;height:7px;border-radius:50%;background:var(--accent);animation:pulse 2s infinite"></span>
      Precios actualizados en tiempo real
    </div>

    <h1 style="font-size:clamp(2rem,5vw,3.5rem);font-weight:900;line-height:1.15;color:var(--text);margin:0 0 20px">
      Buscá y compará precios de materiales<br>en todas las tiendas
    </h1>
    <p style="font-size:18px;color:var(--text-secondary);margin:0 0 40px;max-width:560px;margin-left:auto;margin-right:auto">
      9k+ productos. 8 tiendas. Un solo lugar.
    </p>

    <form onsubmit={handleSearch} style="display:flex;gap:12px;max-width:600px;margin:0 auto">
      <input
        bind:value={query}
        placeholder="Buscá cable, interruptor, cerámica..."
        class="input-field"
        style="
          flex:1;padding:14px 20px;border-radius:12px;
          border:2px solid var(--border);background:var(--surface);
          color:var(--text);font-size:16px;
          transition:border-color 150ms;
        "
      />
      <button
        type="submit"
        class="btn-accent"
        style="
          padding:14px 28px;border-radius:12px;
          background:var(--accent);color:white;
          border:none;font-size:15px;font-weight:700;cursor:pointer;
          white-space:nowrap;transition:background 150ms;
        "
      >
        Buscar
      </button>
    </form>

    <div style="display:flex;justify-content:center;gap:40px;margin-top:48px;flex-wrap:wrap">
      {#each [['9k+','Productos'],['8','Tiendas'],['ARS','Moneda']] as [val, label]}
        <div style="text-align:center">
          <div style="font-size:28px;font-weight:900;color:var(--text)">{val}</div>
          <div style="font-size:13px;color:var(--text-muted)">{label}</div>
        </div>
      {/each}
    </div>
  </section>

  <!-- Tiendas disponibles -->
  {#if stores.length > 0}
    <section style="padding:40px 0">
      <h2 style="font-size:22px;font-weight:800;color:var(--text);margin:0 0 24px;text-align:center">Tiendas disponibles</h2>
      <div class="centered-store-grid">
        {#each featuredStores as store}
          {@const colors = STORE_COLORS[store.id] ?? DEFAULT_STORE_COLOR}
          <a href="/tiendas/{store.id}" class="hover-card" style="
            display:block;text-decoration:none;
            background:var(--surface);border:1.5px solid var(--border);
            border-radius:14px;overflow:hidden;
          ">
            <div style="height:4px;background:{colors.border}"></div>
            <div style="padding:20px">
              <div style="font-size:16px;font-weight:800;color:var(--text);margin-bottom:4px">{store.name}</div>
              <div style="font-size:12px;color:var(--text-muted);text-transform:capitalize">{store.platform}</div>
            </div>
          </a>
        {/each}

        {#if remainingCount > 0}
          <a href="/tiendas" style="
            display:flex;align-items:center;justify-content:center;
            text-decoration:none;
            background:var(--surface);border:1.5px dashed var(--border);
            border-radius:14px;padding:20px;
            font-size:14px;font-weight:600;color:var(--accent);
          ">
            Ver {remainingCount} tiendas más →
          </a>
        {/if}
      </div>
    </section>
  {/if}

  <!-- Categorías populares -->
  <section style="padding:40px 0 80px">
    <h2 style="font-size:22px;font-weight:800;color:var(--text);margin:0 0 24px;text-align:center">Categorías populares</h2>
    <div class="centered-category-grid">
      {#each categories as cat}
        <a href="/buscar?q={cat.q}" class="hover-accent" style="
          display:flex;flex-direction:column;align-items:center;justify-content:center;
          gap:8px;padding:20px 12px;
          text-decoration:none;
          background:var(--surface);border:1.5px solid var(--border);border-radius:14px;
          color:var(--text-secondary);font-size:14px;font-weight:600;
          transition:border-color 150ms,color 150ms;
        ">
          <svg width="24" height="24" fill="none" stroke="currentColor" stroke-width="1.7" viewBox="0 0 24 24">
            <rect x="3" y="3" width="7" height="7" rx="1"/><rect x="14" y="3" width="7" height="7" rx="1"/>
            <rect x="3" y="14" width="7" height="7" rx="1"/><rect x="14" y="14" width="7" height="7" rx="1"/>
          </svg>
          {cat.label}
        </a>
      {/each}
    </div>
  </section>
</div>

<style>
  .centered-store-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(220px, 280px));
    justify-content: center;
    gap: 16px;
  }

  .centered-category-grid {
    display: grid;
    grid-template-columns: repeat(auto-fit, minmax(140px, 174px));
    justify-content: center;
    gap: 12px;
  }

  @keyframes pulse {
    0%, 100% { opacity: 1 }
    50% { opacity: 0.4 }
  }

  @media (max-width: 520px) {
    .centered-store-grid,
    .centered-category-grid {
      grid-template-columns: 1fr;
    }
  }
</style>
