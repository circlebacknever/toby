# Test dependencies

Use these checks when a test depends on a database engine, a third-party provider, another process, or a library version.

## Database engine

Run locking and concurrency tests against the same database engine you use in production. For example, SQLite doesn't implement the row lock you get from `SELECT ... FOR UPDATE` in Postgres.

To test a migration that alters or backfills a table, put pre-migration rows in an isolated test database. Include nulls and boundary values so the test checks how the migration handles them. Get approval before running the migration, then assert what it wrote.

## Third-party providers

In a unit test for a caller, you can replace the provider function. To test the provider adapter, stub the outgoing HTTP request with a tool such as `responses`, `nock`, or WebMock.

In a route test, start the app with test settings and let it build the real client. Replace only the remote service.

If the app converts a provider receipt, give the request and receipt different IDs. Check that the route returns the receipt ID and that storage uses the same ID if the app saves it. A mock that returns the app's final receipt would skip the conversion that reads the provider's ID.

For a retried write, have the service record the write and then drop its first response. Count calls and writes separately so the test can show the retry reached the service without repeating the write. If a worker retries the request, check that the job and route send the same operation key.

## Boundaries

Across a process, sandbox, or hardware boundary, fake the transport channel and test each side against the shared message contract.

## Versions and machines

When a result depends on a library or platform version, record the version. When the system must return identical output across runs or machines, assert that determinism in a test.
