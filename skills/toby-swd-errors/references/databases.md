# Databases and Data Access

A transaction can fail when another writer changes a row it depends on. Use the rules here to retry safely and prevent concurrent writes from overwriting each other.

## Transaction retry

Use a `WithRetry(ctx, db, fn)` wrapper for deadlocks, retryable connection resets, and conflicts at `SERIALIZABLE` or `REPEATABLE READ`. Run the whole transaction again on retry. If a job queue or caller already retries the operation, let that layer handle it.

- A connection reset after the client sent `COMMIT` can hide a successful write. Retry a reset only if it happened before `COMMIT`, or if `fn` records a unique idempotency key so a repeat can't apply the write twice.
- Database rollback can't undo an email, HTTP call, or queue publish. Run these after commit, outside `fn` (`toby-swd-hardening`'s `references/messages.md`).
- Read every row that `fn` uses inside `fn`. Each retry then recomputes from current rows and doesn't overwrite concurrent updates with stale values.

## Concurrent writes

Under `READ COMMITTED`, two transactions can both read the same stock count and decide there's enough for one more sale. Pick one way to guard writes to each contended table and use it consistently.

- When conflicts are rare, use optimistic concurrency. Update only if the version still matches what you read (`UPDATE ... SET version = version + 1 WHERE id = $1 AND version = $2`). If zero rows change, reload the row and check again.
- When conflicts are frequent, use pessimistic locking. Use `SELECT ... FOR UPDATE` in a short transaction so another writer waits for the lock. Lock rows in a fixed primary-key order to prevent deadlocks.

Don't mix optimistic and pessimistic updates on the same table, because a writer skipping the version bump or lock reopens the race.
