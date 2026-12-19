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

Decide what action the caller needs to take. Check how much handling code each new error adds at the call sites.

1. Treat the condition as normal if that won't hide a bug. For example, `remove_session` succeeds if the session is already gone.
2. Retry a temporary failure where it occurs, if repeating the operation is safe and the caller doesn't need to act. Increase the delay on each attempt and add randomness so callers don't retry together. Stay within the caller's deadline and pass cancellation through unchanged (`CancelledError`, `context.Canceled`, `AbortError`).
3. If the failure reaches the caller, translate it into the cases the caller can act on. Preserve the original cause (`raise ... from err`, `%w`, `{ cause: err }`) so the final handler can log it once under `toby-swd-observability`. Return safe categories to clients and omit stack traces, internal IDs, and SQL.
4. If resources run out, I/O fails permanently, or the code detects a state it can't operate on safely, log the cause and stop the affected work in one place. Use `references/safe-stop.md` to decide whether to stop the request, job, or process.

If the rest of the operation can continue safely and stopping would cause more harm, disable the nonessential feature.

For a batch, decide whether a failure rolls back every item or whether the caller gets a result for each item. Never report failed identity, permission, or validation checks as success. Make each error easy to trigger in tests.

## Queued retries

Choose one layer to control retries so an SDK retry and a job retry don't each start a new set of attempts. Count every attempt against the same limit, including the first call. Stop when you reach that limit or the deadline.

A provider may complete a write even if its reply times out. For example, a payment can succeed without the worker receiving the receipt.

Retry with the same idempotency key if the provider guarantees one effect per key. Otherwise, check whether the write happened before you repeat it. Stop if you can't determine the outcome.

Put the request ID, next attempt number, and a safe cause such as `provider_timeout` in the job. A worker in another process can then log which attempt belongs to the original request. Omit raw errors and secrets.

## Existing code

Check nearby handlers before changing errors, validation, or retries. Report duplicates at `file:line`.

Preserve behavior, event names, and metrics unless the repair requires a change. Check consumers first. Add any missing context and inspect the emitted output.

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
