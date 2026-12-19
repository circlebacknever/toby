# Caching

This file covers the measurement to take before adding a cache, what a cache costs, key scoping, stampedes, and TTL policy. A stampede is many requests reloading the same expired entry at once. Open it before adding a cache.

## Before adding a cache

1. Record the hot path’s latency for the same workload you’ll use after the change. Report the requested percentile if the user gave one.
2. Identify which step spends the time: a query, a downstream call, or serialization.
3. Estimate the hit ratio from the access pattern. Add the cache only when `hit_ratio * time_saved_per_hit > cache_round_trip`, and state both numbers.
4. Confirm the staleness budget with the user. An account balance needs fresh data, while a product catalog can be minutes old.

Record the route, slow step, expected hit rate, allowed delay, and where you'll cache the result. Compare the same workload before and after. Include the time to check the cache and reload misses.

## Measure p95

For 100 requests, sort all 100 times and take the 95th value. Both examples below have 80 hits. Each hit takes 5 ms. The remaining 20 requests miss. These are examples with fixed times to show the calculation.

| Hits per 100 | Hit (ms) | Miss (ms) | Previous p95 (ms) | New p95 (ms) |
| --- | --- | --- | --- | --- |
| 80 | 5 | 300 | 450 | 300 |
| 80 | 5 | 460 | 450 | 460 |

The first workload improves because misses finish faster than the previous p95. The second gets slower. With real traffic, calculate p95 from the combined samples. Don't average separate percentiles for hits and misses.

Remove a cache whose measured hit rate stays low or whose underlying query is now fast.

## What a cache costs

- After a write commits, remove or refresh every affected key. When a product moves, clear the product and both category lists. Load both lists before the move, then check that the product appears only in the new category. Include imports and admin edits.
- Every cache key for non-public data must include the tenant, account, or role scope (`org:{orgId}:invoice:{id}`) so one user never reads another user's cached record.
- Never cache a transient error or empty fallback for the full TTL. Let the error fail fast or cache an empty/"not found" result for at most a few seconds when guarding against repeated misses.
- After a cache flush or restart every request misses, so the database or upstream service must survive peak load with a cold cache.
- Tests must cover both the cached and uncached paths and reset the cache between tests, and metrics must track hits, misses, and miss latency.

When these costs outweigh the gain, fix the underlying query with an index, a batch read, or an N+1 fix.

## Stampede

Use the cheapest tier that solves the measured problem:

1. **Single-flight per process** runs one load per key in each process and shares the promise with concurrent callers (`getOrLoad`).
2. **Short distributed lock** (`SET NX EX`) runs one load across all processes when hundreds of workers or an expensive query make per-process loads too costly.
3. **Stale-while-revalidate** serves the slightly stale value while one background task refreshes it, when the staleness budget allows.

## TTL

Define each TTL once as a named staleness constant with the product reason:

```ts
export const STALENESS = {
  /** Users expect their own profile edits to appear within a minute. */
  USER_PROFILE: 60, // seconds
  PRODUCT_CATALOG: 600,
  AVAILABILITY: 5,
} as const;
```

Don't cache data that every read needs fresh, because even a 1-second TTL serves stale data under concurrent writes.
