# Test dependencies

This file covers tests that depend on a database engine, a third-party provider, another process, or a library version.

## Database engine

Run locking and concurrency tests against the production database engine, because SQLite ignores `SELECT ... FOR UPDATE`.

## Third-party providers

In a unit test for a caller, you can replace the provider function. To test the provider itself, stub the outgoing HTTP request with a tool such as `responses`, `nock`, or WebMock.

In a route test, start the app with test settings and let it build the real client. Replace only the remote service. Use a realistic response and check the result through the route. For example, give the request and receipt different IDs. If the app saves the receipt, check the ID in storage too. A mock that returns the final receipt skips the conversion you're trying to test.

For a retried write, let the remote service record the write and drop its first response. Count calls and writes separately. If a worker retries the request, verify that the job and the route use the same operation key.

## Boundaries

Across a process, sandbox, or hardware boundary, fake the transport channel and test each side against the shared message contract.

## Versions and machines

When a result depends on a library or platform version, record the version. When the system must return identical output across runs or machines, assert that determinism in a test.
