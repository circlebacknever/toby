---
name: toby-swd-e2e
description: >-
  Contains Toby's rules for end-to-end tests through a real entry point. Use it
  when writing a test that drives a route, a CLI command, a screen, or a job
  the way a user does. Skip it for unit tests, which toby-swd-testing covers.
---

# Toby SWD End-to-End Tests

Test each slice through the same entry point a user or job calls.

## Find the harness

Find the repo's end-to-end setup and add the test in its style. Open `references/harnesses.md` for the files and markers used in each stack.

If the repo lacks a test setup, use the framework's test client. Propose a new setup only for a requested end-to-end test or multiple slices in `toby-build`. If neither applies and you lack a client, run it manually, quote the output, and flag the missing setup. Ask before installing tools or starting servers or containers (`toby-swd-environment`).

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

Render narrow and wide views during the slice. Compare them with any supplied reference. Check keyboard focus, loading, failure, retry, and cancellation. Verify late results stay off screen. Save the evidence. If you can't open the app, mark the screen unverified.

## Real and fake

Keep everything inside the service boundary real: database, migrations, config loading, routing, and auth middleware. Point the test at an isolated test database, and make custom harnesses refuse any connection URL that isn't a test database.

Replace only the remote service. Stub the outgoing HTTP request, use a local test server, or use the framework's test mail service (`:test` in Rails, `locmem` in Django). Keep internal mocks in unit tests.

For a provider change, follow `toby-swd-testing`'s `references/dependencies.md`. Start the app with each configuration. Check the provider and timeout on the actual call. If the app saves a receipt, compare its ID with the HTTP response and the provider's ID. Verify that a wrong conversion fails the test.

## Test data

Create test data through the public API or seed helpers with unique ids. Clean up in a transaction rollback or teardown hook so a failed assertion mid-test doesn't leave rows behind. Wait for an observable condition (a row saved or a selector visible) and never sleep for a fixed duration.

## How many

- Write one e2e test per slice for its main path plus one per failure criterion, and leave input-combination edge cases to unit tests.
- When a feature spans two or more slices, add one whole-feature test in the final slice that runs every slice in order.

## Run it

Run the test before and after the change in the format `toby-swd-testing` gives, and state the CI command that runs it. When a test requires credentials or hardware you don't have, write the test, mark the criterion `unverified`, and give the user the command to run.
