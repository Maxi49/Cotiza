<script>
  let { src = null, alt = '', style = '' } = $props()
  let failed = $state(false)
</script>

{#if src && !failed}
  <img
    {src}
    {alt}
    {style}
    onerror={() => (failed = true)}
  />
{:else}
  <div
    {style}
    style:display="flex"
    style:align-items="center"
    style:justify-content="center"
    style:background="var(--border)"
    style:color="var(--text-muted)"
  >
    <svg width="32" height="32" fill="none" stroke="currentColor" stroke-width="1.5" viewBox="0 0 24 24">
      <rect x="3" y="3" width="18" height="18" rx="2" ry="2"/>
      <circle cx="8.5" cy="8.5" r="1.5"/>
      <polyline points="21 15 16 10 5 21"/>
    </svg>
  </div>
{/if}
