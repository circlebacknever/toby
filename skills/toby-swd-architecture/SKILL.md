---
name: toby-swd-architecture
description: >-
  Defines feature structure and checks design in a finished diff. Use it when
  a change affects responsibilities, rules, writes, dependencies, failure
  behavior, or startup wiring, including existing paths. Skip it
  for a question about how existing code works, which toby-explain covers.
---

# Toby SWD Architecture

Keep business rules in operations that every caller can use.

## Default structure

For UI code, follow `toby-swd-modules`' `references/web.md`. Libraries accept clients from the calling app.

Check the design before reusing another feature's entry point, rules, or data access.

- An entry point checks access, validates input, and passes typed values to the operation. Protected routes authenticate callers and check route-level roles first. Apply the access policy on public routes too. For example, verify a signed webhook before handling the event.
  - Scope lookups to the caller when it may access only its own records. `get_object_or_404(Invoice, id=invoice_id, account=request.account)` searches only the current account's invoices.
  - Return an HTTP response from a route or exit status from a CLI command. Follow the queue's rules for acknowledgement, rejection, and retry in a consumer.
  - Record the operation's outcome as described in `toby-swd-observability`. Reuse middleware or runner logs when they already report it.
- Name the operation for its business action. For example, `renew_loan()` checks who may renew the loan and whether it has reached its limit. Enforce the same rules for every caller.
- One module writes each table. One module calls each third-party API and translates the provider's SDK types into the types the rest of the repo uses.
- At startup, read and validate environment variables in the config module. Build clients from the resulting typed settings.
- Follow the repo's way to pass in clients and clocks. Identify which code creates each dependency, how long it must last, and which callers use it. Give business code only the operations it calls. Don't change the design solely to make a test easier.
- Control time and external effects in tests through those boundaries or the repo's test tools. A fixed clock, fake client, or existing patch can each fit the design.

| Framework | Operation | Startup wiring |
| --- | --- | --- |
| Django | a model method, or a function in `services.py` | `settings.py`, and module scope for clients |
| Rails | a model method, or a class in `app/services` if the repo has one | `config/initializers` |
| FastAPI, Flask, Express | a function in a domain module, such as `loans.py` | the file or factory that creates the app |
| Serverless | a function in a module the handler imports | module scope, so warm starts reuse clients |

In Django and Rails the model writes its own table, so add a repository only when the repo already uses repositories.

Use one function for each price, limit, status change, or format. Put it beside similar rules and cite `path:line`.

Check routes, workers, commands, and previews for copies. A route might reject a request using its own limit before it calls the shared function.

Follow `toby-swd-campfire` to move the rule into that function. Let the route handle HTTP checks, such as rejecting a missing header.

A three-line rule doesn't need a service class, repository, or interface. Open `references/examples.md` for Rails and Express examples.

## Design check

Check the questions that apply to the finished diff, including changed behavior behind an unchanged signature. Fix each problem required for the requested change. Record a blocked correction with its effect and the check that remains unverified.

1. Does an entry point, its serializer, or its form enforce a business rule? Move the rule into the operation. Keep the caller-scoped lookup by ID in the entry point.
2. Does code write a table or call an external API that another module manages? Call a function in that module instead.
3. Does shared code branch on a specific caller or customer id (`if account.id == ACME_ID`)? Move that case to the caller or branch on a capability field.
4. Does a boolean or enum flag switch a function between two distinct jobs (`save(user, delete=True)`)? Split it into one function per job.
5. Does another function compute the same value? Check its inputs, errors and side effects. Reuse it when they match and cite both lines.
6. Would you have to edit two branches to change one rule? Put that rule in one place. If the branches answer different questions, keep them separate and check every case in each (`toby-swd-extensibility`).
7. Does an operation build a network client or read an environment variable? Move client construction to startup and env reads to the config module.
8. Does code outside a provider's module use the provider's SDK types? Convert them to domain types inside the provider module.
9. Could two requests read the same row and both act on a value that should change after the first write? Use a conditional write or row lock (`toby-swd-hardening`).
10. Does code keep a database transaction or row lock open while it waits on HTTP, RPC, or a queue? Commit or release the lock before the external call.
11. Can you batch repeated queries or calls without changing order, failures or side effects? Use a bounded batch when the service supports it.
12. Must several callers know the same format, rule, or order of steps? Does a new helper only pass arguments along? Use “Find repeated rules” and “Read the call” in `toby-swd-modules`.
13. Can callers bypass a rule or must they depend on methods they never call? Did errors, effects, order, or resource lifetime change? Use `toby-swd-interfaces` to update the contract and affected callers.
14. Can a changed operation fail without enough emitted context to identify what ran, its outcome, and its cause? Use `toby-swd-observability` and run its diagnostic check. Pure helpers don't need their own outcome logs.
15. Does the change affect process state, dependencies, config, concurrency, log output, or deploy behavior? Apply the relevant `toby-swd-twelve-factor` and `toby-swd-hardening` checks, even inside an existing process.
