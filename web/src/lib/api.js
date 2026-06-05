const API_BASE = import.meta.env.VITE_API_BASE_URL || ''

export function buildProductsUrl({ query = '', storeId = '', storeIds = [], stockStatus = '', sortBy = '', priceMin = null, priceMax = null, limit = 48, offset = 0 } = {}) {
  const params = new URLSearchParams()
  const trimmedQuery = (query || '').trim()
  if (trimmedQuery) params.set('query', trimmedQuery)
  if (storeId) params.set('store_id', storeId)
  storeIds.forEach(id => params.append('store_ids', id))
  if (stockStatus) params.set('stock_status', stockStatus)
  if (sortBy) params.set('sort_by', sortBy)
  if (priceMin !== null && priceMin !== '') params.set('price_min', String(priceMin))
  if (priceMax !== null && priceMax !== '') params.set('price_max', String(priceMax))
  params.set('limit', String(limit))
  if (offset > 0) params.set('offset', String(offset))
  return `${API_BASE}/products?${params}`
}

export async function fetchStores() {
  const response = await fetch(`${API_BASE}/stores`)
  if (!response.ok) throw new Error(`No se pudieron cargar las tiendas (${response.status})`)
  return response.json()
}

export async function fetchProducts(filters) {
  const response = await fetch(buildProductsUrl(filters))
  if (!response.ok) throw new Error(`No se pudieron cargar los productos (${response.status})`)
  const items = await response.json()
  const total = parseInt(response.headers.get('X-Total-Count') || '0', 10)
  return { items, total }
}

export async function fetchProduct(productId) {
  const response = await fetch(`${API_BASE}/products/${productId}`)
  if (!response.ok) return null
  return response.json()
}

export function formatMoney(product) {
  if (product.price === null || product.price === undefined) return 'Consultar'
  return new Intl.NumberFormat('es-AR', {
    style: 'currency',
    currency: product.currency || 'ARS',
    maximumFractionDigits: 0,
  }).format(product.price)
}

export function stockLabel(status) {
  return (
    {
      in_stock: 'Con stock',
      out_of_stock: 'Sin stock',
      unknown: 'Sin dato',
      quote_only: 'Consultar',
    }[status] || status || 'Sin dato'
  )
}
