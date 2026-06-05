<script>
  import { page } from '$app/stores'
  import { goto } from '$app/navigation'
  import { onMount } from 'svelte'
  import { fetchStores } from '$lib/api.js'
  import { multiStoreFetch, debounce } from '$lib/search.js'
  import { STORE_COLORS, DEFAULT_STORE_COLOR } from '$lib/constants.js'
  import ProductRow from '$lib/components/ProductRow.svelte'
  import ProductCard from '$lib/components/ProductCard.svelte'
  import CompareBar from '$lib/components/CompareBar.svelte'
  import Pagination from '$lib/components/Pagination.svelte'

  const PAGE_SIZE = 48

  let stores = $state([])
  let products = $state([])
  let total = $state(0)
  let loading = $state(false)
  let view = $state($page.url.searchParams.get('view') || 'grid')
  let compareItems = $state([])

  let query = $state($page.url.searchParams.get('q') || '')
  let selectedStores = $state($page.url.searchParams.getAll('store'))
  let stockStatus = $state($page.url.searchParams.get('stock') || '')
  let sortBy = $state($page.url.searchParams.get('sort') || '')
  let priceMin = $state('')
  let priceMax = $state('')
  let currentPage = $state(0)

  function syncUrl() {
    const params = new URLSearchParams()
    if (query) params.set('q', query)
    selectedStores.forEach(s => params.append('store', s))
    if (stockStatus) params.set('stock', stockStatus)
    if (sortBy) params.set('sort', sortBy)
    if (view !== 'table') params.set('view', view)
    goto(`/buscar?${params}`, { replaceState: true, noScroll: true })
  }

  async function runSearch() {
    const focused = document.activeElement
    loading = true
    try {
      const storesToQuery = selectedStores.length > 0 ? selectedStores : stores.map(s => s.id)
      const { items, total: t } = await multiStoreFetch({
        query,
        selectedStores: storesToQuery,
        stockStatus,
        sortBy,
        priceMin: priceMin !== '' ? Number(priceMin) : null,
        priceMax: priceMax !== '' ? Number(priceMax) : null,
        limit: PAGE_SIZE,
        offset: currentPage * PAGE_SIZE,
      })
      products = items
      total = t
    } catch {
      products = []
      total = 0
    } finally {
      loading = false
      if (focused instanceof HTMLElement && document.body.contains(focused)) {
        focused.focus()
      }
    }
  }

  const debouncedSearch = debounce(() => { syncUrl(); runSearch() }, 300)
  const debouncedPriceSearch = debounce(() => { syncUrl(); runSearch() }, 700)

  let initialized = false
  onMount(async () => {
    stores = await fetchStores()
    if (selectedStores.length === 0) selectedStores = stores.map(s => s.id)
    initialized = true
    await runSearch()
  })

  $effect(() => {
    query; selectedStores; stockStatus; sortBy; view
    if (!initialized) return
    if (currentPage !== 0) currentPage = 0
    debouncedSearch()
  })

  $effect(() => {
    priceMin; priceMax
    if (!initialized) return
    if (currentPage !== 0) currentPage = 0
    debouncedPriceSearch()
  })

  function goToPage(p) {
    currentPage = p
    window.scrollTo({ top: 0, behavior: 'smooth' })
    runSearch()
  }

  function toggleStore(id) {
    selectedStores = selectedStores.includes(id)
      ? selectedStores.filter(s => s !== id)
      : [...selectedStores, id]
  }

  function toggleCompare(product) {
    compareItems = compareItems.find(p => p.id === product.id)
      ? compareItems.filter(p => p.id !== product.id)
      : [...compareItems, product]
  }

  function clearCompare() { compareItems = [] }

  let sidebarOpen = $state(false)
</script>

<svelte:head>
  <title>Buscar — Cotizá</title>
</svelte:head>

<div style="max-width:1280px;margin:0 auto;padding:24px;display:flex;gap:28px;align-items:flex-start">

  <!-- Sidebar -->
  <button
    class="mobile-filter-btn"
    onclick={() => sidebarOpen = !sidebarOpen}
    style="display:none;padding:10px 20px;border-radius:10px;border:1.5px solid var(--border);background:var(--surface);color:var(--text);font-size:14px;font-weight:600;cursor:pointer;margin-bottom:16px;width:100%"
  >
    {sidebarOpen ? 'Cerrar filtros' : 'Filtros'}
  </button>

  <div class="sidebar-wrapper {sidebarOpen ? 'open' : ''}">
    <aside style="
      width:240px;flex-shrink:0;position:sticky;top:80px;
      background:var(--surface);border:1.5px solid var(--border);
      border-radius:14px;padding:20px;
    ">
      <h3 style="margin:0 0 16px;font-size:14px;font-weight:700;color:var(--text)">Tiendas</h3>
      {#each stores as store}
        {@const colors = STORE_COLORS[store.id] ?? DEFAULT_STORE_COLOR}
        <label style="display:flex;align-items:center;gap:10px;margin-bottom:10px;cursor:pointer">
          <input
            type="checkbox"
            checked={selectedStores.includes(store.id)}
            onchange={() => toggleStore(store.id)}
            style="accent-color:{colors.border};width:15px;height:15px"
          />
          <span style="width:8px;height:8px;border-radius:50%;background:{colors.border};flex-shrink:0"></span>
          <span style="font-size:13px;color:var(--text);font-weight:500">{store.name}</span>
        </label>
      {/each}

      <hr style="border:none;border-top:1px solid var(--border);margin:16px 0" />

      <h3 style="margin:0 0 12px;font-size:14px;font-weight:700;color:var(--text)">Precio</h3>
      <div style="display:flex;gap:8px;margin-bottom:4px">
        <input
          type="text"
          inputmode="numeric"
          bind:value={priceMin}
          placeholder="Mín"
          min="0"
          style="
            width:0;flex:1;padding:7px 10px;border-radius:8px;
            border:1.5px solid var(--border);background:var(--surface);
            color:var(--text);font-size:13px;box-sizing:border-box;
          "
        />
        <input
          type="text"
          inputmode="numeric"
          bind:value={priceMax}
          placeholder="Máx"
          min="0"
          style="
            width:0;flex:1;padding:7px 10px;border-radius:8px;
            border:1.5px solid var(--border);background:var(--surface);
            color:var(--text);font-size:13px;box-sizing:border-box;
          "
        />
      </div>
      {#if priceMin !== '' || priceMax !== ''}
        <button
          onclick={() => { priceMin = ''; priceMax = '' }}
          style="font-size:12px;color:var(--accent);background:none;border:none;cursor:pointer;padding:2px 0;margin-bottom:8px"
        >Limpiar precio</button>
      {/if}

      <hr style="border:none;border-top:1px solid var(--border);margin:16px 0" />

      <h3 style="margin:0 0 12px;font-size:14px;font-weight:700;color:var(--text)">Stock</h3>
      {#each [['','Todos'],['in_stock','Con stock'],['out_of_stock','Sin stock'],['quote_only','Consultar']] as [val, label]}
        <button
          onclick={() => stockStatus = val}
          style="
            display:block;width:100%;text-align:left;
            padding:7px 12px;border-radius:8px;border:none;cursor:pointer;
            font-size:13px;font-weight:500;margin-bottom:4px;
            background:{stockStatus === val ? 'color-mix(in srgb,var(--accent) 12%,transparent)' : 'transparent'};
            color:{stockStatus === val ? 'var(--accent)' : 'var(--text-secondary)'};
          "
        >
          {label}
        </button>
      {/each}
    </aside>
  </div>

  <!-- Main content -->
  <div style="flex:1;min-width:0">
    <div style="margin-bottom:20px">
      <input
        bind:value={query}
        placeholder="Buscá cable, interruptor, cerámica..."
        class="input-field"
        style="
          width:100%;padding:12px 18px;border-radius:10px;
          border:2px solid var(--border);background:var(--surface);
          color:var(--text);font-size:15px;box-sizing:border-box;
          transition:border-color 150ms;
        "
      />
    </div>

    <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:16px;flex-wrap:wrap;gap:12px">
      <div style="font-size:14px;color:var(--text-secondary)">
        {#if loading}
          Buscando...
        {:else}
          <strong style="color:var(--text)">{total}</strong> resultados
          {#if query}<span> para "<strong style="color:var(--text)">{query}</strong>"</span>{/if}
        {/if}
      </div>
      <div style="display:flex;align-items:center;gap:12px">
        <select
          bind:value={sortBy}
          style="padding:7px 12px;border-radius:8px;border:1.5px solid var(--border);background:var(--surface);color:var(--text);font-size:13px;cursor:pointer"
        >
          <option value="">Más reciente</option>
          <option value="price_asc">Precio: menor a mayor</option>
          <option value="price_desc">Precio: mayor a menor</option>
          <option value="name_asc">Nombre A-Z</option>
        </select>

        <div style="display:flex;border:1.5px solid var(--border);border-radius:8px;overflow:hidden">
          {#each [['table','Tabla'],['grid','Grilla']] as [v, label]}
            <button
              onclick={() => view = v}
              style="
                padding:7px 12px;border:none;cursor:pointer;font-size:13px;font-weight:500;
                background:{view === v ? 'var(--accent)' : 'var(--surface)'};
                color:{view === v ? 'white' : 'var(--text-secondary)'};
              "
            >
              {label}
            </button>
          {/each}
        </div>
      </div>
    </div>

    <div style="transition:opacity 200ms;opacity:{loading ? 0.4 : 1}">
    {#if loading && products.length === 0}
      <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:16px">
        {#each Array(8) as _}
          <div style="height:260px;background:var(--border);border-radius:14px;animation:shimmer 1.5s infinite alternate"></div>
        {/each}
      </div>
    {:else if products.length === 0}
      <div style="text-align:center;padding:80px 0;color:var(--text-muted)">
        <svg width="48" height="48" fill="none" stroke="currentColor" stroke-width="1.5" viewBox="0 0 24 24" style="margin:0 auto 16px;display:block">
          <path stroke-linecap="round" stroke-linejoin="round" d="M21 21l-6-6m2-5a7 7 0 1 1-14 0 7 7 0 0 1 14 0z"/>
        </svg>
        <p style="margin:0;font-size:16px">Sin resultados para esa búsqueda</p>
      </div>
    {:else if view === 'table'}
      <div style="background:var(--surface);border:1.5px solid var(--border);border-radius:14px;overflow:hidden">
        <table style="width:100%;border-collapse:collapse">
          <thead>
            <tr style="border-bottom:1.5px solid var(--border);background:var(--bg)">
              {#each ['Producto','Tienda','Precio','Stock','Acciones'] as col}
                <th style="padding:12px 16px;text-align:left;font-size:12px;font-weight:700;color:var(--text-secondary);text-transform:uppercase;letter-spacing:0.5px">{col}</th>
              {/each}
            </tr>
          </thead>
          <tbody>
            {#each products as product (product.id)}
              <ProductRow
                {product}
                onCompareToggle={toggleCompare}
                compareSelected={!!compareItems.find(p => p.id === product.id)}
              />
            {/each}
          </tbody>
        </table>
      </div>
    {:else}
      <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:16px">
        {#each products as product (product.id)}
          <ProductCard {product} />
        {/each}
      </div>
    {/if}

    <Pagination page={currentPage} {total} pageSize={PAGE_SIZE} onPageChange={goToPage} />
    </div>
  </div>
</div>

{#if compareItems.length > 0}
  <CompareBar items={compareItems} onClear={clearCompare} />
{/if}

<style>
  @keyframes shimmer {
    from { opacity: 0.5 }
    to { opacity: 1 }
  }

  @media (max-width: 768px) {
    :global(.mobile-filter-btn) { display: block !important; }
    :global(.sidebar-wrapper) { display: none; width: 100%; }
    :global(.sidebar-wrapper.open) { display: block; }
  }
</style>
