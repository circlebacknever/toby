---
name: toby-optimize
description: >-
  Makes working code faster or lighter from a measured baseline, with one change
  per measurement. It covers whether a cache, a batch, a queue, or parallel work
  is worth what it adds. Use it when the user says code is slow, or asks to
  speed it up or to cut latency, memory, or query count. Use it when the user
  asks to add a cache to code that already works. Skip it for new behavior that
  includes a cache, which toby-build covers, and for wrong output, which
  toby-bug-fix covers. Skip it for a speed question with no change asked for,
  which toby-explain covers, and for a throwaway sweep, which
  toby-swd-experiment covers.
---

# Toby Optimize

Measure what the code costs today, then change one thing at a time so you can tell which change helped.

## Steps

1. Choose one command that measures the user's target. After warmup, run it several times to get a baseline and see how much results vary before an edit.
2. Look for a better algorithm, a better data structure, a missing index, or batching before code-level tuning or caching.
3. Change one thing, then run the same command and the covering tests (or compare the exact output before and after when tests don't exist).
4. Revert if the measured difference is within the spread of the original runs, unless the edit also simplified the code.
5. For a latency target, measure the requested percentile under the same load before and after the change. For a hard memory limit, record peak memory across each run. For a query target, count queries for the same input.
6. Stop once the result meets the user's target or budget, or once the bottlenecks that the baseline showed are gone.

For a cache, measure the same mix of reads and writes before and after. Calculate percentiles across all requests together, including those that wait for a reload.

Open `toby-swd-hardening` for pool/concurrency limits and `toby-swd-observability` for metrics when adding a cache, queue, worker pool, or parallel fan-out.

## Report

Report the command and both measurements. If one step got faster, say whether the whole job took less time or whether you measured only that step. Mention gaps that could change the result, such as production data volume.

## Performance design

- Pick the faster option when it takes code as simple as the slower one. In a hot loop, reuse memory, compute any constant result once before the loop, and never block on retries or I/O.
- Before measuring a slowdown, keep any tuning small and behind the module's interface. Design for any stated latency, memory, frame-time, or allocation budget from the start.
- After checking the options in step 2, look at what the usual request needs. Run only that work and use one check at the start to send exceptions down a separate, simple path.

## Existing code

Look for existing caches, request batchers and batch jobs before adding one. Report duplicated work at `file:line`. Preserve caller-visible errors, response bodies, logs, metrics, and status codes unless the user approves a behavior change.

## Red flags

- You shipped a performance change without a before-and-after measurement outside run-to-run noise.
- You added a cache, queue, or batcher for a hypothetical problem nobody has measured.

## References

Read the reference that matches the stack:

- Open `references/caching.md` before adding a cache. It covers measurement, tenant keys, repeated reloads, and expiry.
- `references/examples.md` shows design-time performance fixes.
- `references/web.md` covers React, Solid, and Svelte memoization, virtualization, and render work.
- `references/mobile.md` covers React Native lists, images, and bridge calls.
- `references/backend-apis.md` covers bulk API calls.
- `references/databases.md` covers N+1 queries, bulk writes, indexes, and connection pools.
