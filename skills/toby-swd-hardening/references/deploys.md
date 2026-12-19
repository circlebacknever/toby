# Deploys

During a rolling deploy or rollback, both releases can use the same database, cache, and queues. Make sure each release can read the values another running release writes.

- Add new fields to messages and stored records as optional. Give readers a default so they can still read older values.
- Ship readers that accept a new enum value one release before writers start using it. Both releases can then read the new value.
- When a cached value's format changes, bump the version in its cache key (`user:v2:{id}`) so each release reads the format it expects. Set an expiration (TTL) on both versions and evict both on writes.
- Set a short `lock_timeout` (`SET lock_timeout = '2s'` in Postgres) on DDL migrations against existing tables so a blocked lock fails fast.
- Build indexes concurrently (`CREATE INDEX CONCURRENTLY` in Postgres) outside a transaction, and run data backfills in batches outside the schema migration transaction. You can skip `CONCURRENTLY` and batching only when the migration creates the table or the table has under a few thousand rows in production.

## Breaking schema changes

For a rename or type change, use four releases when versions overlap or when rolling back app code leaves the new schema in place. If a single instance stops between releases, you can combine steps with a tested reverse migration.

1. Add a nullable column. Keep reading the old one. Have every new writer update both in the same transaction. Include workers, imports, and admin commands.
2. Wait for old processes and in-flight jobs that write only the old column to finish. Repair missing and mismatched values in batches. Verify that all rows agree before switching reads. Keep writing both columns so a rollback can read current data.
3. Wait until every release you can roll back to reads the new column. Make the old column nullable. Stop writing it and tell the ORM to ignore it (`ignored_columns` in Rails).
4. Drop the old column only after every release that uses it has stopped and you can roll back without it.

## Check the switch

An old worker can change the old column from `open` to `paid` after a batch has copied `open` to the new column. Both columns are populated, so a check for empty values misses the stale copy.

Treat the old column as the source of truth until the switch. If an old writer returns, stop the switch and repeat the repair.

For a PostgreSQL rename, use the current row value in a conditional update. For a type change, apply the same conversion in the write, repair, and comparison. Make sure the old format can still represent new writes during rollback.

```sql
UPDATE orders
SET new_status = old_status
WHERE id BETWEEN $1 AND $2
  AND new_status IS DISTINCT FROM old_status;

SELECT count(*) FROM orders
WHERE new_status IS DISTINCT FROM old_status;
```

Require zero mismatches. If you calculate a value outside the update, lock the row or check its version on write and retry conflicts.

Switch reads, update an order, then switch back and read that order. If a rollback restores old writers, repeat the checks before trying again.

Use separate connections on the target database engine to test overlapping writes. An in-memory example can show a missed update. It can't prove the database locks work.
