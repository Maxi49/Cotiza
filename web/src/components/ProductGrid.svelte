<script>
  import ProductCard from './ProductCard.svelte'

  let { products = [], storesById = new Map(), compareItems = [], onCompare } = $props()
</script>

<div class="grid">
  {#each products as product (product.id)}
    <ProductCard
      {product}
      {storesById}
      {compareItems}
      {onCompare}
    />
  {/each}
</div>

<style>
  .grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
    gap: 16px;
    padding: 20px;
  }

  @media (max-width: 600px) {
    .grid {
      grid-template-columns: 1fr;
      padding: 16px;
    }
  }
</style>
