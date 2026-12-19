# Databases and Data Access

This file covers N+1 queries, bulk writes, indexes, and connection pools. Open it when a database path is slow.

## N+1 queries

The orders page fetches its orders in one query. If the code then fetches line items separately for every order, 50 orders need 50 more queries. The name N+1 refers to one query for the list and one more for each item.

If each of the 50 orders has five line items, fetching each line item's product separately can add another 250 queries. Even fast queries can make the page slow when it runs 301 of them. Pick the cheapest fix that removes the extra queries.

1. Tell the database library to load the related rows up front (`joinedload`, `selectinload`, `include`). With batched eager loading, the page can fetch all orders in one query, all their line items in a second, and all the products in a third.
2. When a view always needs the same fields, add a repository method that returns a flat row with exactly those fields from one query. The caller reads fields already in the result without fetching related rows.
3. If measurements show the joined query is still too slow, store the fields together in a separate table for reads. Update that table when the source rows change.

## Bulk writes

Send a loop of single-row statements as one statement, such as `UPDATE ... WHERE id = ANY(?)` or a multi-row `INSERT`. Choose the batch size using the database parameter limit and measurements on representative data. Switch to `COPY` (Postgres) or `LOAD DATA INFILE` (MySQL) only after a measurement shows the bulk insert is the bottleneck.

## Indexes

Start with `EXPLAIN` to inspect the plan without executing the statement. Use `EXPLAIN ANALYZE` on an isolated test database with representative data and a statement timeout. It executes the statement, so check for locks, triggers, or external effects before running it. In a disposable test database, wrap transactional writes in `BEGIN` and `ROLLBACK`. Rollback doesn’t undo external effects or sequence changes.

In PostgreSQL, consider `CREATE INDEX CONCURRENTLY` for a table that takes writes. Run it outside a transaction block and get approval before running the migration.

- Index each foreign key the code looks rows up by.
- For `WHERE customer_id = ? AND status = ? ORDER BY created_at DESC`, use `(customer_id, status, created_at DESC)`. It can also serve queries that filter by `customer_id`. Check the plan for queries that filter by `status` alone.
- When most queries ask for a small subset, such as open orders, use a partial index with a `WHERE` clause.
- Check that the intended query uses the index. Measure what the index costs to maintain during writes.

## Connections

Hold a connection only for the queries. Open the transaction in a `with` scope, build the view data inside it, and render after it closes. Size the pool and give it a short acquire timeout, as the Bounds section of `toby-swd-hardening` says. Handle an acquire timeout at the entry point. For an HTTP request, return the appropriate service error. When an endpoint still holds connections too long, profile it for lazy loads and slow queries.
