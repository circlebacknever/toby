---
name: toby-swd-e2e
description: >-
  Contains Toby's rules for end-to-end tests through a real entry point. Use it
  when writing a test that drives a route, a CLI command, a screen, or a job
  the way a user does. Skip it for unit tests, which toby-swd-testing covers.
---

# Toby SWD End-to-End Tests

Test through the real entry point the user or job calls.

## Find the harness

Find the repo's end-to-end setup and add the test in its style. Open `references/harnesses.md` for the files and markers used in each stack.

If the repo lacks a test setup, use the framework's test client. Propose a new harness when the requested verification needs one. If a manual check can verify the behavior, use the real entry point, record the output, and flag the missing harness. Ask before installing tools or starting servers or containers (`toby-swd-environment`).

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

For layout changes, check narrow and wide views against any supplied reference. For changed interactions, check keyboard focus and the relevant loading, failure, retry, and cancellation states. If a result can arrive after cancellation or navigation, check that it stays off screen. Save the evidence. If you can't open the app, mark the screen unverified.

## Test dependencies

Use real routing, auth, configuration and storage where the workflow needs them. Use an isolated test database. Make custom harnesses reject other database URLs.

Replace only the remote service. Stub the outgoing HTTP request, use a local test server, or use the framework's test mail service (`:test` in Rails, `locmem` in Django). Keep internal mocks in unit tests.

For a provider change, follow `toby-swd-testing`'s `references/dependencies.md`. Start the app with each configuration. Check the provider and timeout on the actual call. If the app saves a receipt, compare its ID with the HTTP response and the provider's ID. Verify that a wrong conversion fails the test.

## Test data

Create test data through the public API or seed helpers with unique ids. Clean up in a transaction rollback or teardown hook so a failed assertion mid-test doesn't leave rows behind. Wait for a saved row or visible element. Avoid fixed delays.

## How many

- Check the main outcome and failures that depend on the real entry point. Use focused tests for combinations the entry point doesn’t affect.
- Test connected steps in the order a user or job runs them. Check independent outcomes through their own entry points.

## Run it

Follow the before-and-after checks in `toby-swd-testing`. State the CI command when the test runs there. When a test requires credentials or hardware you don't have, write the test, mark the criterion `unverified`, and give the user the command to run.
