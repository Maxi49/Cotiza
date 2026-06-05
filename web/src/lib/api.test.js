import { describe, expect, it } from 'vitest'
import { buildProductsUrl, formatMoney, stockLabel } from '$lib/api.js'

describe('api helpers', () => {
  it('builds a products URL with only active filters', () => {
    const url = buildProductsUrl({
      query: ' cable ',
      storeId: 'electrocity',
      stockStatus: '',
      limit: 50,
    })
    expect(url.toString()).toBe('/products?query=cable&store_id=electrocity&limit=50')
  })

  it('formats ARS price', () => {
    expect(formatMoney({ price: 2703, currency: 'ARS' })).toBe('$ 2.703')
  })

  it('returns Consultar for null price', () => {
    expect(formatMoney({ price: null, currency: 'ARS' })).toBe('Consultar')
  })

  it('maps stock statuses to Spanish labels', () => {
    expect(stockLabel('quote_only')).toBe('Consultar')
    expect(stockLabel('in_stock')).toBe('Con stock')
    expect(stockLabel('out_of_stock')).toBe('Sin stock')
    expect(stockLabel('unknown')).toBe('Sin dato')
  })
})
