<script>
  import { page } from '$app/stores'
  import { onMount } from 'svelte'
  import { fetchProduct, fetchProducts, fetchStores, formatMoney } from '$lib/api.js'
  import { STORE_COLORS, DEFAULT_STORE_COLOR } from '$lib/constants.js'
  import StockBadge from '$lib/components/StockBadge.svelte'
  import StoreBadge from '$lib/components/StoreBadge.svelte'
  import ImageWithFallback from '$lib/components/ImageWithFallback.svelte'

  const productId = $page.params.id
  let product = $state(null)
  let stores = $state([])
  let otherListings = $state([])
  let loading = $state(true)

  const storeColors = $derived(product ? (STORE_COLORS[product.store_id] ?? DEFAULT_STORE_COLOR) : DEFAULT_STORE_COLOR)

  function findOtherListings(primary, allProducts) {
    if (!primary) return []
    return allProducts.filter(p => {
      if (p.id === primary.id) return false
      if (primary.sku && p.sku && primary.sku.toLowerCase() === p.sku.toLowerCase()) return true
      return p.name.toLowerCase() === primary.name.toLowerCase()
    })
  }

  const cheapest = $derived(
    otherListings.length > 0
      ? [...otherListings, product].filter(p => p && p.price !== null).sort((a, b) => a.price - b.price)[0]
      : null
  )

  onMount(async () => {
    try {
      const [p, storeList] = await Promise.all([fetchProduct(productId), fetchStores()])
      product = p
      stores = storeList
      if (p) {
        const searchWords = p.name.split(' ').slice(0, 3).join(' ')
        const { items: allProducts } = await fetchProducts({ query: searchWords, limit: 200 })
        otherListings = findOtherListings(p, allProducts)
      }
    } catch {}
    loading = false
  })

  function storeName(storeId) {
    return stores.find(s => s.id === storeId)?.name ?? storeId
  }
</script>

<svelte:head>
  <title>{product?.name ?? 'Producto'} — Cotizá</title>
</svelte:head>

<div style="max-width:1280px;margin:0 auto;padding:24px">

  <nav style="font-size:13px;color:var(--text-muted);margin-bottom:24px;display:flex;gap:8px;align-items:center;flex-wrap:wrap">
    <a href="/" style="color:var(--text-muted);text-decoration:none">Inicio</a>
    <span>/</span>
    <a href="/buscar" style="color:var(--text-muted);text-decoration:none">Buscar</a>
    {#if product}
      <span>/</span>
      <a href="/tiendas/{product.store_id}" style="color:var(--text-muted);text-decoration:none">{storeName(product.store_id)}</a>
      <span>/</span>
      <span style="color:var(--text)">{product.name.slice(0, 50)}{product.name.length > 50 ? '...' : ''}</span>
    {/if}
  </nav>

  {#if loading}
    <div style="display:grid;grid-template-columns:1fr 1fr;gap:40px">
      <div style="aspect-ratio:1/1;background:var(--border);border-radius:16px;animation:shimmer 1.5s infinite alternate"></div>
      <div style="display:flex;flex-direction:column;gap:16px">
        {#each [40, 24, 60, 80, 40] as h}
          <div style="height:{h}px;background:var(--border);border-radius:8px;animation:shimmer 1.5s infinite alternate"></div>
        {/each}
      </div>
    </div>
  {:else if !product}
    <div style="text-align:center;padding:80px 0;color:var(--text-muted)">
      <p>Producto no encontrado.</p>
      <a href="/buscar" style="color:var(--accent)">Volver a la búsqueda</a>
    </div>
  {:else}
    <div class="product-grid" style="display:grid;grid-template-columns:1fr 1fr;gap:40px;align-items:start">

      <div style="position:relative">
        <div style="aspect-ratio:1/1;border-radius:16px;overflow:hidden;background:var(--surface);border:1.5px solid var(--border)">
          <ImageWithFallback
            src={product.image_url}
            alt={product.name}
            style="width:100%;height:100%;object-fit:cover"
          />
        </div>
        <div style="position:absolute;bottom:16px;left:16px">
          <StoreBadge storeId={product.store_id} storeName={storeName(product.store_id)} />
        </div>
      </div>

      <div>
        <div style="display:flex;gap:8px;margin-bottom:16px;flex-wrap:wrap">
          <StockBadge status={product.stock_status} />
          <StoreBadge storeId={product.store_id} storeName={storeName(product.store_id)} />
          {#if product.category}
            <span style="padding:3px 10px;border-radius:999px;font-size:12px;font-weight:600;background:var(--border);color:var(--text-secondary)">{product.category}</span>
          {/if}
        </div>

        <h1 style="font-size:clamp(1.4rem,3vw,2rem);font-weight:900;color:var(--text);margin:0 0 8px;line-height:1.2">{product.name}</h1>

        {#if product.sku}
          <p style="font-size:13px;color:var(--text-muted);margin:0 0 4px">SKU: {product.sku}</p>
        {/if}
        {#if product.brand}
          <p style="font-size:13px;color:var(--text-secondary);margin:0 0 20px">Marca: <strong>{product.brand}</strong></p>
        {/if}

        <div style="margin:24px 0">
          <div style="font-size:36px;font-weight:900;color:var(--text)">{formatMoney(product)}</div>
          <div style="font-size:12px;color:var(--text-muted);margin-top:4px">
            Actualizado: {new Date(product.scraped_at).toLocaleString('es-AR')}
          </div>
        </div>

        <div style="display:flex;gap:12px;flex-wrap:wrap">
          <a
            href={product.source_url}
            target="_blank"
            rel="noopener"
            style="padding:12px 24px;border-radius:10px;background:var(--accent);color:white;text-decoration:none;font-size:14px;font-weight:700"
          >
            Ver en {storeName(product.store_id)} →
          </a>
          <a
            href="/buscar?q={encodeURIComponent(product.name.split(' ').slice(0,4).join(' '))}"
            style="padding:12px 24px;border-radius:10px;border:1.5px solid var(--border);background:var(--surface);color:var(--text);text-decoration:none;font-size:14px;font-weight:600"
          >
            Buscar similares
          </a>
        </div>
      </div>
    </div>

    {#if otherListings.length > 0}
      <div style="margin-top:56px">
        <h2 style="font-size:20px;font-weight:800;color:var(--text);margin:0 0 20px">
          Este producto en otras tiendas
        </h2>
        <div style="background:var(--surface);border:1.5px solid var(--border);border-radius:14px;overflow:hidden">
          {#each otherListings as listing}
            {@const isLowest = cheapest && listing.id === cheapest.id && listing.price !== null}
            {@const lColors = STORE_COLORS[listing.store_id] ?? DEFAULT_STORE_COLOR}
            <a
              href={listing.source_url}
              target="_blank"
              rel="noopener"
              class="hover-bg"
              style="
                display:flex;align-items:center;gap:16px;padding:16px 20px;
                text-decoration:none;border-bottom:1px solid var(--border);
                transition:background 150ms;
              "
            >
              <span style="width:10px;height:10px;border-radius:50%;background:{lColors.border};flex-shrink:0"></span>
              <span style="flex:1;font-size:14px;font-weight:600;color:var(--text)">{storeName(listing.store_id)}</span>
              {#if isLowest}
                <span style="
                  padding:2px 8px;border-radius:999px;font-size:11px;font-weight:700;
                  background:color-mix(in srgb,var(--stock-in) 15%,transparent);
                  color:var(--stock-in);
                ">Más barato</span>
              {/if}
              <span style="font-size:15px;font-weight:700;color:var(--text)">{formatMoney(listing)}</span>
              <StockBadge status={listing.stock_status} />
            </a>
          {/each}
        </div>
      </div>
    {/if}
  {/if}
</div>

<style>
  @keyframes shimmer {
    from { opacity: 0.5 }
    to { opacity: 1 }
  }

  @media (max-width: 640px) {
    .product-grid {
      grid-template-columns: 1fr !important;
    }
  }
</style>
