# Caching

Put cache updates beside the database write so the web route, importer, and admin tool all clear the same entries.

## Move a product

When a product changes categories, the saved product only tells you where it ended up. Read its previous category as part of the same protected write. Return both categories after commit. Use a row lock or a conditional update with a version check to prevent a stale read.

```ts
type SavedProduct = { product: Product, previousCategory: string }

async function updateProduct(id: string, changes: Changes): Promise<Product> {
  const { product, previousCategory }: SavedProduct = await store.update(id, changes)
  await productsCache.invalidateProduct(product, previousCategory)
  return product
}
```

Use the cache methods in `toby-swd-interfaces`'s `references/caching.md`. Keep the list of affected keys there. Remove a wrapper that only forwards calls.

If the process can stop between commit and eviction, decide how long a stale result is acceptable. When you can't afford to lose an eviction, record the work in the same transaction and retry it. Keep the lock for concurrent loads of one missing key inside `getOrLoad`.

## Where to put the cache

| Layer | Use the cache here? |
|---|---|
| HTTP/edge (CDN, reverse proxy) | Yes, for cacheable responses. Infra manages this layer. |
| Controller/handler | Almost never. |
| Service | Only for a combined result that combines multiple repositories. |
| Repository / data store | Yes, by default, because the repository already defines the data contract. |
| Domain method | Only to memoize a pure computed value, never for I/O. |
