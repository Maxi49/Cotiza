<script>
  import { onMount } from 'svelte'
  import { getStoredTheme, applyTheme } from '$lib/theme.js'

  let dark = $state(false)

  onMount(() => {
    dark = getStoredTheme() === 'dark'
  })

  function toggle() {
    dark = !dark
    applyTheme(dark ? 'dark' : 'light')
  }
</script>

<button
  onclick={toggle}
  aria-label={dark ? 'Cambiar a modo claro' : 'Cambiar a modo oscuro'}
  style="background:none;border:none;cursor:pointer;padding:8px;border-radius:8px;display:flex;align-items:center;color:var(--text-secondary)"
>
  {#if dark}
    <svg width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
      <circle cx="12" cy="12" r="4"/>
      <path stroke-linecap="round" d="M12 2v2M12 20v2M4.22 4.22l1.42 1.42M18.36 18.36l1.42 1.42M2 12h2M20 12h2M4.22 19.78l1.42-1.42M18.36 5.64l1.42-1.42"/>
    </svg>
  {:else}
    <svg width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" viewBox="0 0 24 24">
      <path stroke-linecap="round" stroke-linejoin="round" d="M21 12.79A9 9 0 1 1 11.21 3 7 7 0 0 0 21 12.79z"/>
    </svg>
  {/if}
</button>
