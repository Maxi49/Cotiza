<script>
  import '../app.css'
  import { page } from '$app/stores'
  import ThemeToggle from '$lib/components/ThemeToggle.svelte'

  let { children } = $props()
  let mobileMenuOpen = $state(false)

  const navLinks = [
    { href: '/', label: 'Inicio' },
    { href: '/buscar', label: 'Buscar' },
    { href: '/tiendas', label: 'Tiendas' },
  ]
</script>

<div style="min-height:100vh;display:flex;flex-direction:column">
  <header style="
    position: sticky; top: 0; z-index: 50;
    background: var(--surface);
    border-bottom: 1px solid var(--border);
  ">
    <nav style="
      max-width: 1280px; margin: 0 auto;
      padding: 0 24px;
      height: 60px;
      display: flex; align-items: center; gap: 32px;
    ">
      <a href="/" style="text-decoration:none;display:flex;align-items:center;gap:8px;flex-shrink:0">
        <span style="
          width:32px;height:32px;border-radius:8px;
          background:var(--accent);
          display:flex;align-items:center;justify-content:center;
        ">
          <svg width="18" height="18" fill="none" stroke="white" stroke-width="2" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" d="M21 21l-6-6m2-5a7 7 0 1 1-14 0 7 7 0 0 1 14 0z"/>
          </svg>
        </span>
        <span style="font-weight:800;font-size:16px;color:var(--text)">Cotizá</span>
      </a>

      <div class="desktop-nav" style="display:flex;align-items:center;gap:4px;flex:1">
        {#each navLinks as link}
          <a
            href={link.href}
            style="
              padding: 6px 14px; border-radius: 8px;
              font-size: 14px; font-weight: 500;
              text-decoration: none;
              color: {$page.url.pathname === link.href ? 'var(--accent)' : 'var(--text-secondary)'};
              background: {$page.url.pathname === link.href ? 'color-mix(in srgb, var(--accent) 10%, transparent)' : 'transparent'};
            "
          >
            {link.label}
          </a>
        {/each}
      </div>

      <ThemeToggle />

      <button
        class="mobile-menu-btn"
        onclick={() => mobileMenuOpen = !mobileMenuOpen}
        style="display:none;background:none;border:none;cursor:pointer;padding:6px;color:var(--text-secondary)"
      >
        <svg width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
          {#if mobileMenuOpen}
            <line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/>
          {:else}
            <line x1="3" y1="6" x2="21" y2="6"/><line x1="3" y1="12" x2="21" y2="12"/><line x1="3" y1="18" x2="21" y2="18"/>
          {/if}
        </svg>
      </button>
    </nav>

    {#if mobileMenuOpen}
      <div class="mobile-nav" style="padding:12px 24px 16px;border-top:1px solid var(--border);background:var(--surface)">
        {#each navLinks as link}
          <a href={link.href} onclick={() => mobileMenuOpen = false}
            style="display:block;padding:10px 0;font-size:15px;font-weight:600;text-decoration:none;color:var(--text);border-bottom:1px solid var(--border)">
            {link.label}
          </a>
        {/each}
      </div>
    {/if}
  </header>

  <main style="flex:1">
    {@render children()}
  </main>

  <footer style="
    border-top: 1px solid var(--border);
    background: var(--surface);
    padding: 24px;
    text-align: center;
    color: var(--text-muted);
    font-size: 13px;
    margin-top: auto;
  ">
    <p style="margin:0">Cotizá &copy; {new Date().getFullYear()} &mdash; Comparador de precios para profesionales</p>
  </footer>
</div>

<style>
  @media (max-width: 640px) {
    :global(.desktop-nav) { display: none !important; }
    :global(.mobile-menu-btn) { display: flex !important; }
  }
</style>
