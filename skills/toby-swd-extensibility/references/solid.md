# SOLID in practice

Use these five questions to check a design, even when the whole change fits inside one function.

## Single responsibility

Which rules can change independently? Put the refund deadline in one function because the same deadline applies in the web route and the worker.

The route can return an HTTP error and the worker can record a skipped job. Each caller can change how it reports a late refund without changing the deadline.

## Open-closed

Which code changes when you add a case? If a new customer tier gets 60 days for refunds, add the tier in the deadline rule and its tests.

The route and worker still call the same function. Neither needs its own check for the new tier. One switch inside the function can handle every tier.

## Liskov substitution

Can callers swap implementations and still rely on the same behavior? Run the same tests against each provider. Check valid inputs, results, errors, cancellation, and which writes finish.

Fix a provider that rejects a valid input. If only some providers can cancel a payment, give cancellation its own interface. A provider that can't cancel doesn't need a method that throws `NotImplementedError`.

## Interface segregation

Which operations does each caller need? A report reads records. If it also requires `delete()`, a read-only provider has to supply a dummy method.

Give the report a read function and require `delete()` only for the cleanup job.

## Dependency inversion

Can the caller depend on the operation without depending on a particular implementation? A reminder job needs `send(message)`. At startup, pass it the implementation for the configured provider as described in `toby-swd-architecture`.

Keep connection setup and provider types out of the job. If the provider renames a response field, update the adapter that translates the response. The reminder job can keep using `send(message)`.

## Compare the calls

For one message, compare `send(message)` with `provider.send(message)`. Pass a function if setup, retries and error handling stay the same. In JavaScript, use `message => provider.send(message)` if the method reads `this.client`. Passing the method alone can lose `this`.

If every caller sends a complete batch, `send_batch(messages)` can manage the transaction. If a caller has to decide later whether to commit or cancel, return a batch object. Its methods use the same connection and clean up after a failure.

Test a successful send and a failed one. Check which messages arrived and whether a retry could send one twice.
