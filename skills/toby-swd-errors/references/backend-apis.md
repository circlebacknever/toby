# Backend APIs

This file covers HTTP and gRPC retry rules, deadlines, timeouts, and circuit breakers in backend services.

## HTTP retries

When the client owns retries, use one wrapper. Retry only requests that are safe to repeat. Increase the delay exponentially and add randomness so clients don't retry together.

| Status | Handling |
|---|---|
| 4xx except 408 and 429 | Surface immediately without retrying. |
| 408 | Retry on a fresh connection only when the request is safe to repeat. |
| 429 | Retry at the `Retry-After` time (or with backoff), within the caller's deadline. |
| 5xx except 501, or network timeout | Retry with jittered backoff only when the request is safe to repeat. |
| 501 | Surface immediately without retrying. |

Pass the remaining retry budget or the caller's deadline to each service you call. A budget limits total attempts, and a deadline bounds how long the chain can keep trying. Mark a final failure on the thrown error so that a caller above the wrapper doesn't start a second round of retries.

## gRPC retries

Wrap RPC calls in one helper that checks the status code and respects the deadline on `ctx`:

| Code | Retry? |
|---|---|
| `UNAVAILABLE` | Yes, with jittered backoff, when the RPC is safe to repeat. |
| `DEADLINE_EXCEEDED` | Only with a new deadline when the caller initiates a fresh retry and the RPC is safe to repeat. |
| `RESOURCE_EXHAUSTED` | Only on explicit server throttling when the RPC is safe to repeat. |
| `ABORTED` | Re-read state and retry the full transaction. |
| `INTERNAL`, `INVALID_ARGUMENT`, `NOT_FOUND`, `PERMISSION_DENIED` | Never retry. |

## Timeouts

Set an outbound timeout so a slow dependency can't tie up workers indefinitely and make their callers wait too. Use the dependency's healthy p99.9 latency plus margin, or match the repo's existing outbound clients, with a default of a few seconds.

If a nonessential dependency times out, let the rest of the feature work. For example, show the page without its recommendations panel.

## Circuit breakers

Use a circuit breaker only after measurements or an incident show requests queuing behind a slow, high-traffic service. The breaker fails new calls quickly for a period after repeated failures. Omit it for low-traffic calls or services that already fail fast.
