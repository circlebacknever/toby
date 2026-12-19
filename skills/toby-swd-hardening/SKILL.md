---
name: toby-swd-hardening
description: >-
  Contains Toby's checks that production code survives bad input, retries,
  outages, and deploys. Use it when a change affects input bounds, auth,
  writes, retries, concurrency, external calls, or stored formats, including
  existing paths, or when the user asks to harden code. Skip it for throwaway
  code, which toby-swd-experiment covers.
---

# Toby SWD Hardening

Check added or changed production behavior against the applicable rows, and state the relevant failure and invariant checks before writing the code. Reusing an existing entry point doesn't waive them.

| Code the change affects | Checks |
| --- | --- |
| HTTP or RPC endpoint | bounds, auth, outcome log, idempotent writes in the cases below |
| Queue consumer | bounds, idempotent writes, outcome log, poison messages in `references/messages.md` |
| Scheduled job | bounds, idempotent writes, outcome log |
| CLI or script | pool and batch limits from Bounds, and idempotent writes when it writes data |
| Library | pool and concurrency limits from Bounds |
| A write that depends on a value read from its row under concurrency | concurrent writes |
| A call to another service | outbound calls |
| A database write plus a message or external call | dual writes in `references/messages.md` |
| A message, cache entry, stored field, or migration | `references/deploys.md` |

`toby-swd-twelve-factor` covers graceful shutdown, health checks, and process state, and `toby-swd-observability` defines the outcome log.

## Bounds

Limit request bodies, lists, pages and uploads at each entry point. Reject oversized inputs with the appropriate HTTP 4xx or RPC client error. For queues, follow the invalid-message policy.

In scheduled jobs and batch commands, read large tables in bounded pages or batches. When building a file or storage path from user input, generate server-side storage keys or verify that the resolved path stays inside the base directory.

Bound every connection pool, worker pool, in-memory cache, and parallel fan-out. Size database pools so `pool_size * processes_per_host * hosts` (doubled during a rolling deploy) stays below the database connection limit. Set a short connection acquire timeout (`pool_timeout=2` in SQLAlchemy, `connectionTimeoutMillis: 2000` in `node-postgres`).

## Auth

Apply the access policy for each entry point. On protected routes, use server middleware to identify the caller and check permissions. Deny access when a required check fails or throws. Scope tenant record lookups to the caller’s authorized tenant. Test that public routes allow intended anonymous use and protected routes reject signed-out callers. Use two accounts to verify that one can’t read or change the other’s records.

For inbound webhooks, verify the signature on the raw request body with a constant-time comparison. Check the timestamp window before parsing. Limit failed attempts per account and per IP on password, one-time-code, and reset-token endpoints (`references/logins.md`). On unauthenticated endpoints, limit email and SMS sends per IP and per recipient. Apply other rate limits where the repo uses them.

## Idempotent writes

Make writes safe to repeat in webhooks, queue consumers, scheduled jobs, money movements, and endpoints whose clients retry automatically:

- For status transitions, update conditionally on the prior status (`WHERE id = $1 AND status = 'open'`) and re-read the row when zero rows change.
- For inserts, increments, or payments, save the caller's `idempotency key` or webhook event id under a unique constraint in the same transaction. Return the stored result when the key repeats with identical parameters, reject a repeat with different parameters, and report a conflict while the first request runs. For HTTP, use `422` for different parameters and `409` for an in-progress request.
- When runs or redeliveries can overlap before an email or external API call, claim the row with an expiring lease (`references/messages.md`). Pass the provider an `idempotency key` when the provider accepts one, and record the completed send afterward.
- Send the same request or message twice. Check that the effect happened once.
- Simulate a lost reply after the provider accepts a write. Run the queued retry with the same key and provider. Verify one external effect and the saved receipt. Check that repeated timeouts stop at the limit.
- Before switching providers, finish pending retries or route them to the original provider. A second provider may treat the same key as a new request.

## Concurrent writes

When a concurrent write depends on a value read from its row, use a conditional `UPDATE ... WHERE` or `SELECT ... FOR UPDATE`. See `toby-swd-errors`'s `references/databases.md` for transaction handling. Check the invariant with the repo's test database and separate transactions or connections.

Coordinate contenders so the second reaches the contested operation while the first is active. Use a barrier or latch at a safe point. Bound the wait, release both operations, and assert the permitted final state and side-effect count.

Two sequential writes check stale data handling but don't prove locking or race safety. When the environment can't run an overlapping test, state that limit.

## Outbound calls

Set an explicit timeout on every outbound HTTP, RPC, or SDK call (`toby-swd-errors`'s `references/backend-apis.md`). End transactions and release row locks before the call. For URLs from users or webhooks, resolve the host on the original request and every redirect. Block loopback, private-network, link-local, and cloud-metadata IPs. Decide how to handle an outage. Test whether the feature fails, offers limited service, or queues the work as planned.
