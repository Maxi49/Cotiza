<script>
  import { onMount } from 'svelte'
  import { fetchStores } from '$lib/api.js'
  import StoreCard from '$lib/components/StoreCard.svelte'

  let stores = $state([])

  onMount(async () => {
    try { stores = await fetchStores() } catch {}
  })
</script>

<svelte:head>
  <title>Tiendas — Cotizá</title>
</svelte:head>

<div style="max-width:1280px;margin:0 auto;padding:40px 24px">
  <div style="margin-bottom:32px">
    <h1 style="font-size:28px;font-weight:900;color:var(--text);margin:0 0 8px">Tiendas</h1>
    <p style="font-size:15px;color:var(--text-secondary);margin:0">{stores.length} tiendas integradas</p>
  </div>

  {#if stores.length === 0}
    <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:20px">
      {#each Array(6) as _}
        <div style="height:160px;background:var(--border);border-radius:14px;animation:shimmer 1.5s infinite alternate"></div>
      {/each}
    </div>
  {:else}
    <div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:20px">
      {#each stores as store}
        <StoreCard {store} />
      {/each}
    </div>
  {/if}
</div>

<style>
  @keyframes shimmer {
    from { opacity: 0.5 }
    to { opacity: 1 }
  }
</style>
