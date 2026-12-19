---
name: toby-swd-e2e
description: >-
  Contains Toby's rules for end-to-end tests through a real entry point. Use it
  when writing a test that drives a route, a CLI command, a screen, or a job
  the way a user does. Skip it for unit tests, which toby-swd-testing covers.
---

# Toby SWD End-to-End Tests

Drive the real entry point so the test covers the path from the request to its result.

## Find the harness

Find the repo's end-to-end harness and add the test in its style. See `references/harnesses.md` for where to look.

If the repo lacks a harness, use the framework's test client if it can drive the entry point. If you verify manually, use the real entry point, record the result, and flag the missing harness. Propose a harness when verification requires it.

Ask before installing tools or starting servers or containers (`toby-swd-environment`).

## Drive the entry point

| Entry point | The test |
| --- | --- |
| HTTP or RPC | sends a request through the test client or running app and asserts the response |
| Inbound webhook | posts a payload signed with the provider's test secret and reads the stored result |
| CLI | runs the command as a subprocess and asserts stdout, stderr, and exit code |
| Web screen | uses a browser to find controls by role or visible label and clicks them as a user would |
| Mobile screen | opens the app on a simulator or emulator and taps what the user taps |
| Library function | imports the public API as callers do (from the installed package when packaging or exports change) and calls it |
| Queue consumer | publishes a message to the test broker and reads the stored result |
| Scheduled job | runs the job's entry command and asserts what it wrote |

Use testcontainers or the repo's test compose file for a queue. Check the result the caller sees.

## Check screens

For layout changes, check narrow and wide views against any supplied reference. For changed interactions, check keyboard focus and the relevant loading, failure, retry, and cancellation states. If a result can arrive after cancellation or navigation, check that it stays off screen.

Save the evidence. If you can't open the app, mark the screen unverified.

## Test dependencies

Use real routing, auth, config, and storage where the workflow needs them. Use an isolated test database. Make custom harnesses reject other database URLs.

Replace only the remote service. Stub the outgoing HTTP request, use a local test server, or use the framework's test mail service (`:test` in Rails, `locmem` in Django). Keep internal mocks in unit tests.

For a provider change, follow `toby-swd-testing`'s `references/dependencies.md`. Start the app with each configuration and inspect the provider and timeout on the call. Check that a receipt conversion fails the test if it copies the request ID into the receipt.

## Test data

Give test data unique IDs and create it through the public API or seed helpers. Use a rollback or teardown hook so cleanup runs when an assertion fails.

Wait for a saved row or visible element. A fixed delay can expire before the work finishes.

## How many

- Check the main outcome and failures that depend on the real entry point. Use focused tests for combinations the entry point doesn’t affect.
- Test connected steps in the order a user or job runs them. Check independent outcomes through their own entry points.

## Run it

Follow the before-and-after checks in `toby-swd-testing`. State the CI command when the test runs there. When a test requires credentials or hardware you don't have, write the test, mark the criterion `unverified`, and give the user the command to run.
