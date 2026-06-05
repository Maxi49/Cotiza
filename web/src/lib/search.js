import { fetchProducts } from '$lib/api.js'

export function debounce(fn, delay) {
  let timer
  return function (...args) {
    clearTimeout(timer)
    timer = setTimeout(() => fn(...args), delay)
  }
}

export async function multiStoreFetch({ query, selectedStores, stockStatus, sortBy, priceMin, priceMax, limit = 48, offset = 0 } = {}) {
  return fetchProducts({ query, storeIds: selectedStores, stockStatus, sortBy, priceMin, priceMax, limit, offset })
}

export function sortProducts(products, sortBy) {
  const sorted = [...products]
  if (sortBy === 'price_asc') {
    return sorted.sort((a, b) => {
      if (a.price === null) return 1
      if (b.price === null) return -1
      return a.price - b.price
    })
  }
  if (sortBy === 'price_desc') {
    return sorted.sort((a, b) => {
      if (a.price === null) return 1
      if (b.price === null) return -1
      return b.price - a.price
    })
  }
  if (sortBy === 'name_asc') {
    return sorted.sort((a, b) => a.name.localeCompare(b.name, 'es'))
  }
  return sorted
}
