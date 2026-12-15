# SOLID in practice

Use these five questions to check a design, even when the whole change fits inside one function.

## Single responsibility

Which decisions can change separately? Calculate the refund deadline in one place. The web route can return an HTTP error for a late refund. The worker can record a skipped job. Neither needs to calculate the deadline.

## Open-closed

What would you edit if a new customer tier got 60 days to request a refund? Change the deadline rule and its tests. If the route and worker also need to check the tier, move that check into the rule. One switch that covers every tier can be enough.

## Liskov substitution

Can you switch providers without changing the caller? Run the same tests against each provider. Check valid inputs, results, errors, cancellation, and which writes finish. If a provider rejects a valid input, fix it. If it can't support an operation, give that operation a separate interface. Don't leave a method that throws `NotImplementedError`.

## Interface segregation

Which operations does each caller use? Check what a read-only provider must implement to run a report. If it has to supply a dummy `delete()`, give the report a read function. Require deletion only for the cleanup job.

## Dependency inversion

What does the job need from the provider? A reminder job needs `send(message)`. Choose the provider at startup as described in `toby-swd-architecture`. If the provider renames a response field, which callers need edits? Translate the response inside the adapter. Keep the provider's types and connection setup there too.

## Compare the calls

For one message, compare `send(message)` with `provider.send(message)`. Pass a function if setup, retries and error handling stay the same. In JavaScript, use `message => provider.send(message)` if the method reads `this.client`. Passing the method alone can lose `this`.

If the caller must commit or cancel a batch, both operations may need the same connection. Give the caller a batch object that uses one connection and cleans up after a failure. If the caller always sends a complete batch, handle the transaction inside `send_batch(messages)`.

Test a successful send and a failed one. Check which messages arrived and whether a retry could send one twice.
