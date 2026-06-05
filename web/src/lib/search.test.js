import { describe, it, expect, vi } from 'vitest'
import { sortProducts, debounce } from './search.js'

describe('sortProducts', () => {
  const products = [
    { id: 1, name: 'Cable 2.5mm', price: 1380 },
    { id: 2, name: 'Porcelanato', price: 890 },
    { id: 3, name: 'Térmica', price: null },
    { id: 4, name: 'Artefacto', price: 2100 },
  ]

  it('sorts by price ascending, nulls last', () => {
    const result = sortProducts(products, 'price_asc')
    expect(result.map(p => p.price)).toEqual([890, 1380, 2100, null])
  })

  it('sorts by price descending, nulls last', () => {
    const result = sortProducts(products, 'price_desc')
    expect(result.map(p => p.price)).toEqual([2100, 1380, 890, null])
  })

  it('sorts by name ascending', () => {
    const result = sortProducts(products, 'name_asc')
    expect(result.map(p => p.name)).toEqual([
      'Artefacto', 'Cable 2.5mm', 'Porcelanato', 'Térmica',
    ])
  })

  it('returns original order for unknown sort key', () => {
    const result = sortProducts(products, 'unknown')
    expect(result.map(p => p.id)).toEqual([1, 2, 3, 4])
  })

  it('does not mutate the original array', () => {
    const original = [...products]
    sortProducts(products, 'price_asc')
    expect(products).toEqual(original)
  })
})

describe('debounce', () => {
  it('delays function execution', async () => {
    vi.useFakeTimers()
    const fn = vi.fn()
    const debounced = debounce(fn, 100)

    debounced()
    debounced()
    debounced()

    expect(fn).not.toHaveBeenCalled()
    vi.advanceTimersByTime(100)
    expect(fn).toHaveBeenCalledTimes(1)
    vi.useRealTimers()
  })
})
