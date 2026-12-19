---
name: toby-swd-errors
description: >-
  Decide how code handles a failure. Use
  it for a failure case, a retry, a timeout, or validation. Skip it for a bug
  in error handling that already exists, which toby-bug-fix covers.
---

# Toby SWD Errors

Handle each failure where the code can act on it. Give callers a separate error only when they need to do something different.

## Error design

Check how much code a new exception, result, or status adds between the failure and the caller. First decide whether the condition is normal. A failure can pass through retry, error translation, and safe stopping. Apply each step that fits.

1. Treat the condition as normal if that won't hide a bug. For example, `remove_session` succeeds if the session is already gone.
2. Handle temporary failures such as timeouts, deadlocks, and rate limits close to the cause when callers don't need to act. Retry only operations that are safe to repeat. Increase the delay with some randomness and respect the caller's deadline. Always pass cancellation through (`CancelledError`, `context.Canceled`, `AbortError`).
3. Translate internal errors into the cases callers handle differently. Preserve the cause (`raise ... from err`, `%w`, `{ cause: err }`) so the handler that ends the affected work can log it once under `toby-swd-observability`. Return only safe categories to clients. Omit stack traces, internal IDs, and SQL.
4. If resources run out, I/O fails permanently, or a required rule breaks, log the cause. Stop the affected request, job, or process in one place (`references/safe-stop.md`).

If stopping would cause more harm, disable only the nonessential feature. For batches, specify whether failure rolls back every item or returns individual results. Never report failed identity, permission, or validation checks as success. Make each error easy to trigger in tests.

## Queued retries

Give one layer control of retries. Count SDK and queue attempts toward the same limit, including the first call. Stop at the limit or deadline.

A timeout can mean only the reply was lost. Reuse the same key if the provider guarantees one effect per key. Otherwise verify the outcome before repeating a write. Stop if it's unknown.

Pass the request ID, safe cause such as `provider_timeout`, and next attempt number in the job. Omit raw errors and secrets.

## Existing code

Check nearby handlers before changing errors, validation, or retries. Report duplicates at `file:line`. Preserve behavior, event names, and metrics unless the repair requires a change. Check consumers first. Add any missing context and inspect the emitted output.

## Red flags

- Code signals an error for a condition the contract could define away.
- Many call sites catch the same error when one top-level handler would cover it.
- Code swallows or masks an error or cancellation signal that the caller needs.
- Code runs complex recovery logic for an unrecoverable invariant failure.
- Code adds a retry on top of an SDK or caller that already retries, or retries without jitter.
- Callers acquire locks or order concurrent tasks across sites when one module should manage that state.

## References

Read the reference that matches the stack:

- `references/examples.md` shows worked cases for normal conditions, shared handlers, and failures the caller needs to see.
- `references/safe-stop.md` lists the safe stopping point for each kind of program.
- `references/web.md` covers React, Solid, and Svelte error boundaries and async errors.
- `references/mobile.md` covers React Native network and native-module errors.
- `references/backend-apis.md` covers HTTP and gRPC retries, deadlines, timeouts, and circuit breakers.
- `references/databases.md` covers transaction retries and concurrent writes.
