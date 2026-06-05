<script>
  import { page } from '$app/stores'
  import { onMount } from 'svelte'
  import { fetchStores, fetchProducts, formatMoney } from '$lib/api.js'
  import { debounce } from '$lib/search.js'
  import { STORE_COLORS, DEFAULT_STORE_COLOR } from '$lib/constants.js'
  import StockBadge from '$lib/components/StockBadge.svelte'
  import ImageWithFallback from '$lib/components/ImageWithFallback.svelte'
  import Pagination from '$lib/components/Pagination.svelte'

  const PAGE_SIZE = 48
  const storeId = $page.params.id

  let store = $state(null)
  let products = $state([])
  let total = $state(0)
  let loading = $state(true)
  let query = $state('')
  let stockStatus = $state('')
  let sortBy = $state('')
  let currentPage = $state(0)
  let logoFailed = $state(false)
  let initialized = false

  const colors = $derived(store ? (STORE_COLORS[store.id] ?? DEFAULT_STORE_COLOR) : DEFAULT_STORE_COLOR)
  const initials = $derived(store ? store.name.split(' ').map(w => w[0]).join('').slice(0, 2).toUpperCase() : '')

  async function loadProducts() {
    loading = true
    try {
      const { items, total: t } = await fetchProducts({
        storeId,
        query,
        stockStatus,
        sortBy,
        limit: PAGE_SIZE,
        offset: currentPage * PAGE_SIZE,
      })
      products = items
      total = t
    } catch {}
    loading = false
  }

  const debouncedLoad = debounce(() => loadProducts(), 300)

  onMount(async () => {
    try {
      const stores = await fetchStores()
      store = stores.find(s => s.id === storeId) ?? null
    } catch {}
    await loadProducts()
    initialized = true
  })

  $effect(() => {
    query; stockStatus; sortBy
    if (!initialized) return
    currentPage = 0
    debouncedLoad()
  })

  function goToPage(p) {
    currentPage = p
    loadProducts()
    window.scrollTo({ top: 0, behavior: 'smooth' })
  }
</script>

<svelte:head>
  <title>{store?.name ?? storeId} — Cotizá</title>
</svelte:head>

{#if store}
  <div style="border-top:4px solid {colors.border};background:var(--surface);border-bottom:1.5px solid var(--border)">
    <div style="max-width:1280px;margin:0 auto;padding:32px 24px;display:flex;align-items:center;gap:24px;flex-wrap:wrap">
      <div style="
        width:72px;height:72px;border-radius:16px;
        background:{colors.bg};border:1.5px solid {colors.border};
        overflow:hidden;display:flex;align-items:center;justify-content:center;padding:8px;
        flex-shrink:0;
      ">
        {#if store.logo_url && !logoFailed}
          <img
            src={store.logo_url}
            alt={store.name}
            style="width:100%;height:100%;object-fit:contain"
            onerror={() => logoFailed = true}
          />
        {:else}
          <span style="font-size:20px;font-weight:900;color:{colors.text}">{initials}</span>
        {/if}
      </div>

      <div style="flex:1;min-width:200px">
        <div style="display:flex;align-items:center;gap:10px;margin-bottom:4px;flex-wrap:wrap">
          <h1 style="margin:0;font-size:24px;font-weight:900;color:var(--text)">{store.name}</h1>
          <span style="
            padding:3px 10px;border-radius:999px;font-size:11px;font-weight:700;
            color:{colors.text};background:{colors.bg};border:1px solid {colors.border};
          ">Verificada</span>
        </div>
        <div style="font-size:14px;color:var(--text-secondary);text-transform:capitalize">{store.platform}</div>
      </div>

      <div style="display:flex;gap:28px">
        <div style="text-align:center">
          <div style="font-size:20px;font-weight:900;color:var(--text)">{total}</div>
          <div style="font-size:12px;color:var(--text-muted)">Productos</div>
        </div>
      </div>

      <a
        href={store.base_url}
        target="_blank"
        rel="noopener"
        style="padding:10px 22px;border-radius:10px;background:var(--accent);color:white;text-decoration:none;font-size:14px;font-weight:700;white-space:nowrap"
      >
        Visitar tienda →
      </a>
    </div>
  </div>
{/if}

<div style="max-width:1280px;margin:0 auto;padding:28px 24px">
  <div style="display:flex;align-items:center;gap:12px;margin-bottom:24px;flex-wrap:wrap">
    <input
      bind:value={query}
      placeholder="Buscar en esta tienda..."
      class="input-field"
      style="
        flex:1;min-width:200px;max-width:400px;
        padding:10px 16px;border-radius:10px;
        border:1.5px solid var(--border);background:var(--surface);
        color:var(--text);font-size:14px;
        transition:border-color 150ms;
      "
    />

    {#each [['','Todos'],['in_stock','Con stock'],['out_of_stock','Sin stock'],['quote_only','Consultar']] as [val, label]}
      <button
        onclick={() => stockStatus = val}
        style="
          padding:8px 16px;border-radius:8px;
          border:1.5px solid {stockStatus === val ? colors.border : 'var(--border)'};
          background:{stockStatus === val ? colors.bg : 'var(--surface)'};
          color:{stockStatus === val ? colors.text : 'var(--text-secondary)'};
          font-size:13px;font-weight:600;cursor:pointer;
        "
      >
        {label}
      </button>
    {/each}

    <select
      bind:value={sortBy}
      style="padding:9px 12px;border-radius:8px;border:1.5px solid var(--border);background:var(--surface);color:var(--text);font-size:13px;cursor:pointer;margin-left:auto"
    >
      <option value="">Más reciente</option>
      <option value="price_asc">Precio: menor a mayor</option>
      <option value="price_desc">Precio: mayor a menor</option>
      <option value="name_asc">Nombre A-Z</option>
    </select>
  </div>

  <div style="font-size:14px;color:var(--text-muted);margin-bottom:20px">{total} productos</div>

  <div style="transition:opacity 200ms;opacity:{loading ? 0.4 : 1}">
  {#if loading && products.length === 0}
    <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:16px">
      {#each Array(12) as _}
        <div style="height:280px;background:var(--border);border-radius:14px;animation:shimmer 1.5s infinite alternate"></div>
      {/each}
    </div>
  {:else if products.length === 0}
    <div style="text-align:center;padding:80px 0;color:var(--text-muted)">Sin resultados</div>
  {:else}
    <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:16px">
      {#each products as product (product.id)}
        <a href="/producto/{product.id}" style="display:block;text-decoration:none">
          <div class="hover-lift" style="
            background:var(--surface);border:1.5px solid var(--border);
            border-radius:14px;overflow:hidden;
          ">
            <div style="position:relative;aspect-ratio:1/1;overflow:hidden;background:var(--bg)">
              <ImageWithFallback
                src={product.image_url}
                alt={product.name}
                style="width:100%;height:100%;object-fit:cover"
              />
              <div style="position:absolute;top:8px;left:8px;z-index:1">
                <StockBadge status={product.stock_status} />
              </div>
            </div>
            <div style="padding:14px">
              <div style="font-size:13px;font-weight:600;color:var(--text);line-height:1.3;margin-bottom:4px;
                display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;overflow:hidden">
                {product.name}
              </div>
              {#if product.sku}
                <div style="font-size:11px;color:var(--text-muted);margin-bottom:8px">SKU: {product.sku}</div>
              {/if}
              <div style="font-size:15px;font-weight:800;color:var(--text)">{formatMoney(product)}</div>
            </div>
          </div>
        </a>
      {/each}
    </div>
  {/if}

  <Pagination page={currentPage} {total} pageSize={PAGE_SIZE} onPageChange={goToPage} />
  </div>
</div>

<style>
  @keyframes shimmer {
    from { opacity: 0.5 }
    to { opacity: 1 }
  }
</style>
