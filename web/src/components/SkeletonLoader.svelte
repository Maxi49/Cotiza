<script>
  let { variant = 'table', count = 8 } = $props()
  const rows = $derived(Array.from({ length: count }))
</script>

{#if variant === 'table'}
  <div class="skeleton-table">
    {#each rows as _}
      <div class="sk-row">
        <div class="sk-block" style="width: 40%"></div>
        <div class="sk-block" style="width: 15%"></div>
        <div class="sk-block" style="width: 12%"></div>
        <div class="sk-block" style="width: 10%"></div>
      </div>
    {/each}
  </div>
{:else}
  <div class="skeleton-grid">
    {#each rows as _}
      <div class="sk-card">
        <div class="sk-block" style="width: 30%; height: 20px"></div>
        <div class="sk-block" style="width: 90%; height: 16px; margin-top: 12px"></div>
        <div class="sk-block" style="width: 70%; height: 16px"></div>
        <div class="sk-block" style="width: 35%; height: 28px; margin-top: 16px"></div>
        <div class="sk-block" style="width: 25%; height: 22px"></div>
      </div>
    {/each}
  </div>
{/if}

<style>
  @keyframes shimmer {
    0%   { background-position: -200% 0; }
    100% { background-position:  200% 0; }
  }

  .sk-block {
    height: 14px;
    border-radius: 6px;
    background: linear-gradient(
      90deg,
      var(--bg-card) 25%,
      #1e2d3d 50%,
      var(--bg-card) 75%
    );
    background-size: 200% 100%;
    animation: shimmer 1.4s ease infinite;
    margin-bottom: 6px;
  }

  .skeleton-table {
    padding: 0 16px;
  }

  .sk-row {
    display: flex;
    gap: 24px;
    padding: 14px 0;
    border-bottom: 1px solid var(--border);
    align-items: center;
  }

  .sk-row .sk-block {
    margin-bottom: 0;
    flex-shrink: 0;
  }

  .skeleton-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
    gap: 16px;
    padding: 20px;
  }

  .sk-card {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: 12px;
    padding: 18px;
    display: flex;
    flex-direction: column;
    gap: 0;
  }
</style>
