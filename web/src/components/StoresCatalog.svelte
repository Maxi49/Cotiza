<script>
  import { fade } from 'svelte/transition'
  import { STORE_COLORS, DEFAULT_STORE_COLOR } from '../lib/constants.js'

  let { stores = [], onSelectStore, onBack } = $props()

  const PLATFORM_LABELS = {
    prestashop:  'PrestaShop',
    woocommerce: 'WooCommerce',
    tiendanube:  'Tienda Nube',
    wordpress:   'WordPress',
    odoo:        'Odoo',
    vtex:        'VTEX',
  }
</script>

<div class="catalog" in:fade={{ duration: 150 }}>
  <div class="catalog-header">
    <button class="back-btn" onclick={onBack}>← Volver</button>
    <div>
      <p class="eyebrow">Cotizá</p>
      <h1>Explorar tiendas</h1>
    </div>
  </div>

  <div class="stores-grid">
    {#each stores as store}
      {@const color = STORE_COLORS[store.id] ?? DEFAULT_STORE_COLOR}
      <article
        class="store-card"
        style="--sc-border: {color.border}; --sc-bg: {color.bg}; --sc-text: {color.text}"
      >
        <div class="store-card-top">
          <span class="store-name">{store.name}</span>
          {#if store.platform}
            <span class="platform-tag">{PLATFORM_LABELS[store.platform] ?? store.platform}</span>
          {/if}
        </div>
        <div class="store-card-footer">
          <a href={store.base_url} target="_blank" rel="noreferrer" class="store-url">
            {store.base_url?.replace(/^https?:\/\//, '').replace(/\/$/, '')}
          </a>
          <button class="explore-btn" onclick={() => onSelectStore(store.id)}>
            Explorar →
          </button>
        </div>
      </article>
    {/each}
  </div>
</div>

<style>
  .catalog {
    width: min(1180px, calc(100% - 48px));
    margin: 0 auto;
    padding: 32px 0;
  }

  .catalog-header {
    margin-bottom: 32px;
  }

  .back-btn {
    background: none;
    border: none;
    color: var(--text-secondary);
    cursor: pointer;
    font-size: 14px;
    font-weight: 600;
    padding: 0;
    margin-bottom: 16px;
    transition: color 150ms ease;
  }

  .back-btn:hover {
    color: var(--text-primary);
  }

  .eyebrow {
    margin: 0 0 4px;
    color: var(--accent);
    font-size: 12px;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.08em;
  }

  h1 {
    margin: 0;
    color: var(--text-primary);
    font-size: 28px;
    font-weight: 800;
    letter-spacing: -0.02em;
  }

  .stores-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
    gap: 16px;
  }

  .store-card {
    background: var(--bg-card);
    border: 1px solid var(--sc-border, var(--border));
    border-radius: 12px;
    padding: 20px;
    display: flex;
    flex-direction: column;
    gap: 16px;
    transition: transform 150ms ease, box-shadow 150ms ease;
  }

  .store-card:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.4);
  }

  .store-card-top {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: 8px;
  }

  .store-name {
    font-size: 17px;
    font-weight: 800;
    color: var(--sc-text, var(--text-primary));
  }

  .platform-tag {
    font-size: 11px;
    font-weight: 700;
    color: var(--text-secondary);
    background: var(--bg-base);
    padding: 3px 8px;
    border-radius: 6px;
    border: 1px solid var(--border);
    white-space: nowrap;
  }

  .store-card-footer {
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 8px;
    padding-top: 12px;
    border-top: 1px solid var(--border);
  }

  .store-url {
    font-size: 12px;
    color: var(--text-secondary);
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
    max-width: 160px;
  }

  .store-url:hover {
    color: var(--text-primary);
  }

  .explore-btn {
    padding: 7px 16px;
    background: var(--sc-bg, var(--bg-base));
    border: 1px solid var(--sc-border, var(--border));
    border-radius: 8px;
    color: var(--sc-text, var(--accent));
    font-size: 13px;
    font-weight: 700;
    cursor: pointer;
    white-space: nowrap;
    transition: all 150ms ease;
  }

  .explore-btn:hover {
    filter: brightness(1.2);
  }

  @media (max-width: 600px) {
    .catalog {
      width: calc(100% - 32px);
    }
  }
</style>
