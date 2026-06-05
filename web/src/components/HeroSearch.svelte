<script>
  import { STORE_COLORS, DEFAULT_STORE_COLOR } from '../lib/constants.js'

  let {
    stores = [],
    query = '',
    selectedStores = [],
    stockStatus = '',
    onQueryChange,
    onStoreToggle,
    onStockChange,
    onViewCatalog,
  } = $props()

  let chipsExpanded = $state(false)
  const VISIBLE_CHIPS = 5

  const visibleStores = $derived(
    chipsExpanded ? stores : stores.slice(0, VISIBLE_CHIPS)
  )
  const hiddenCount = $derived(stores.length - VISIBLE_CHIPS)

  const STOCK_OPTIONS = [
    { value: '',              label: 'Todos' },
    { value: 'in_stock',     label: 'Con stock' },
    { value: 'out_of_stock', label: 'Sin stock' },
    { value: 'quote_only',   label: 'Consultar' },
  ]
</script>

<section class="hero">
  <nav class="nav">
    <span class="wordmark">Cotizá</span>
    <button class="nav-link" onclick={onViewCatalog}>Explorar tiendas →</button>
  </nav>

  <div class="hero-content">
    <h1>Precios y stock de materiales</h1>

    <div class="search-wrap">
      <svg class="search-icon" xmlns="http://www.w3.org/2000/svg" fill="none" viewBox="0 0 24 24" stroke-width="2" stroke="currentColor">
        <path stroke-linecap="round" stroke-linejoin="round" d="m21 21-5.197-5.197m0 0A7.5 7.5 0 1 0 5.196 5.196a7.5 7.5 0 0 0 10.607 10.607Z" />
      </svg>
      <input
        class="search-input"
        type="search"
        placeholder="Cable, porcelanato, térmica..."
        value={query}
        oninput={e => onQueryChange(e.target.value)}
      />
    </div>

    {#if stores.length > 0}
      <div class="chips">
        {#each visibleStores as store}
          {@const color = STORE_COLORS[store.id] ?? DEFAULT_STORE_COLOR}
          <button
            class="chip"
            class:active={selectedStores.includes(store.id)}
            style="--chip-bg: {color.bg}; --chip-border: {color.border}; --chip-text: {color.text}"
            onclick={() => onStoreToggle(store.id)}
          >
            {store.name}
          </button>
        {/each}
        {#if !chipsExpanded && hiddenCount > 0}
          <button class="chip chip-more" onclick={() => (chipsExpanded = true)}>
            +{hiddenCount} más
          </button>
        {/if}
      </div>
    {/if}

    <div class="stock-pills">
      {#each STOCK_OPTIONS as opt}
        <button
          class="stock-pill"
          class:active={stockStatus === opt.value}
          onclick={() => onStockChange(opt.value)}
        >
          {opt.label}
        </button>
      {/each}
    </div>
  </div>
</section>

<style>
  .hero {
    background: var(--bg-base);
    position: relative;
    overflow: hidden;
  }

  .hero::before {
    content: '';
    position: absolute;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
    width: 700px;
    height: 450px;
    background: radial-gradient(ellipse, rgba(20, 184, 166, 0.07) 0%, transparent 70%);
    pointer-events: none;
  }

  .nav {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 20px 32px;
    position: relative;
    z-index: 1;
  }

  .wordmark {
    color: var(--accent);
    font-size: 16px;
    font-weight: 800;
    letter-spacing: -0.02em;
  }

  .nav-link {
    background: none;
    border: none;
    color: var(--text-secondary);
    cursor: pointer;
    font-size: 14px;
    padding: 0;
    transition: color 150ms ease;
  }

  .nav-link:hover {
    color: var(--text-primary);
  }

  .hero-content {
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: 32px 32px 56px;
    position: relative;
    z-index: 1;
    gap: 20px;
  }

  h1 {
    margin: 0;
    color: var(--text-primary);
    font-size: clamp(22px, 4vw, 34px);
    font-weight: 800;
    letter-spacing: -0.03em;
    text-align: center;
  }

  .search-wrap {
    position: relative;
    width: min(640px, 100%);
  }

  .search-icon {
    position: absolute;
    left: 16px;
    top: 50%;
    transform: translateY(-50%);
    width: 20px;
    height: 20px;
    color: var(--text-secondary);
    pointer-events: none;
  }

  .search-input {
    width: 100%;
    height: 52px;
    padding: 0 16px 0 48px;
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 12px;
    color: var(--text-primary);
    font-size: 16px;
    transition: border-color 150ms ease, box-shadow 150ms ease;
  }

  .search-input:focus {
    outline: none;
    border-color: var(--accent);
    box-shadow: 0 0 0 3px rgba(20, 184, 166, 0.15);
  }

  .search-input::placeholder {
    color: var(--text-secondary);
  }

  .search-input::-webkit-search-cancel-button {
    filter: invert(0.5);
  }

  .chips {
    display: flex;
    flex-wrap: wrap;
    gap: 8px;
    justify-content: center;
    width: min(720px, 100%);
  }

  .chip {
    padding: 6px 14px;
    border-radius: 999px;
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
    background: var(--bg-card);
    border: 1px solid var(--border);
    color: var(--text-secondary);
    transition: all 150ms ease;
  }

  .chip:hover {
    border-color: var(--accent);
    color: var(--text-primary);
  }

  .chip.active {
    background: var(--chip-bg, var(--bg-card));
    border-color: var(--chip-border, var(--accent));
    color: var(--chip-text, var(--accent));
  }

  .chip-more {
    border-style: dashed;
  }

  .stock-pills {
    display: flex;
    gap: 6px;
    flex-wrap: wrap;
    justify-content: center;
  }

  .stock-pill {
    padding: 5px 14px;
    border-radius: 999px;
    font-size: 13px;
    font-weight: 600;
    cursor: pointer;
    background: transparent;
    border: 1px solid var(--border);
    color: var(--text-secondary);
    transition: all 150ms ease;
  }

  .stock-pill:hover {
    color: var(--text-primary);
    border-color: var(--text-secondary);
  }

  .stock-pill.active {
    background: var(--accent);
    border-color: var(--accent);
    color: #0a0f1e;
    font-weight: 700;
  }

  @media (max-width: 600px) {
    .nav {
      padding: 16px 20px;
    }

    .hero-content {
      padding: 24px 20px 40px;
      gap: 16px;
    }
  }
</style>
