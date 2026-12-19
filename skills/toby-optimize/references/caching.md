# Caching

Use this guide before adding a cache, which saves the result of a slow operation so later requests can reuse it. Measure how often requests can reuse a value and how old that value can be.

## Before adding a cache

1. Time the slow operation with the same mix of requests you'll use after the change. Report the requested percentile if the user gave one.
2. Find the step that accounts for the wait, such as a database query, a call to another service, or encoding the response.
3. Estimate which fraction of requests will find the value in the cache. Multiply that fraction by the time saved on each hit. Report that result and the time every request spends checking the cache. Add the cache only if the expected savings exceed the lookup time.
4. Confirm how old the data can be with the user. An account balance needs fresh data, while a product catalog can be minutes old.

Record the route, slow step, expected hit rate, allowed delay, and where you'll cache the result. Compare the same workload before and after. Include the time to check the cache and reload misses.

## Measure p95

The 95th percentile (p95) is the time by which at least 95% of requests finish. For 100 requests, sort their times from fastest to slowest and take the 95th value.

In both examples below, 80 requests hit the cache and finish in 5 ms each. The remaining 20 requests reload the data, so the 95th value falls among those 20 times.

| Hits per 100 | Hit (ms) | Miss (ms) | Previous p95 (ms) | New p95 (ms) |
| --- | --- | --- | --- | --- |
| 80 | 5 | 300 | 450 | 300 |
| 80 | 5 | 460 | 450 | 460 |

In the first example, p95 drops because the misses take 300 ms. In the second example, p95 rises because the misses take 460 ms.

With real traffic, sort the combined times for hits and misses before finding p95. Averaging their separate percentiles doesn't give you the percentile for all requests.

Remove a cache whose measured hit rate stays low or whose underlying query is now fast.

## What a cache costs

- After a write commits, remove or refresh every affected key. When a product moves, clear the product and both category lists. Load both lists before the move, then check that the product appears only in the new category. Include imports and admin edits.
- Every cache key for non-public data must include the tenant, account, or role scope (`org:{orgId}:invoice:{id}`) so one user never reads another user's cached record.
- Never cache a transient error or empty fallback for the normal time to live (TTL), the time before a cached value expires. Return the error promptly or cache an empty or "not found" result for at most a few seconds to limit repeated misses.
- After a cache flush or restart every request misses, so the database or upstream service must survive peak load with a cold cache.
- Tests must cover both the cached and uncached paths and reset the cache between tests, and metrics must track hits, misses, and miss latency.

When these costs outweigh the gain, fix the underlying query with an index, a batch read, or an N+1 fix.

## Stampede

When an entry expires, many requests can try to reload it at once. That burst of extra work is a cache stampede. Choose the simplest option that handles the burst you measured.

1. Share one reload per key among callers in the same process (`getOrLoad`). The name for sharing one in-progress load is single-flight.
2. Use a short distributed lock (`SET NX EX`) so one process reloads the key when hundreds of workers or an expensive query make one load per process too costly.
3. If the user can tolerate data that old, serve the old value while one background task refreshes it. This pattern is called stale-while-revalidate.

## TTL

Define each TTL once and explain why the product can serve data that old.

```ts
export const STALENESS = {
  /** Users expect their own profile edits to appear within a minute. */
  USER_PROFILE: 60, // seconds
  PRODUCT_CATALOG: 600,
  AVAILABILITY: 5,
} as const;
```

Don't cache data that every read needs fresh, because even a 1-second TTL serves stale data under concurrent writes.
