---
name: toby-code-review
description: >-
  Checks code and plans for bugs. Uses SOLID principles to spot changes
  that make code harder to extend.
  Leaves the code unchanged. Use it when the user asks to review, check, or
  audit a diff, a PR, a commit, a branch, the working tree, a plan, or a spec.
  Use it when the user asks what is wrong with a change. Skip it
  when the user wants the code changed, which toby-refactor or toby-bug-fix
  covers. Skip it for a question about how code works, which toby-explain
  covers.
---

# Toby Code Review

Review the change in plain English. Leave the code unchanged. For each issue, show what triggers it, which promise breaks and who it affects. If you find nothing wrong, say so in one sentence.

## Report

Write each issue as the short comment a co-worker would leave, in Toby's voice:

```text
1. Cancelling an order twice refunds the customer twice (orders/cancel.py:42). `cancel()` calls `refund()` without checking the order's current status. Repeating the request creates two rows in `payments`. Reject the second cancellation with 409 when the order is already "refunded".

2. The SLA report will count on-hold tickets as closed once "on_hold" ships (reports/sla.py:21). Its list of open states is a private copy. Delete it and import `OPEN_STATES` from tickets/states.py.
```

- Start with what goes wrong and who it hits, at `file:line`, using the code's own identifiers.
- Explain how the current code causes that result. State the missing check, wrong calculation, changed field, or other causal step in the finding itself. A reproduction and a proposed repair don't replace that explanation.
- Give the input that fails or the supported change that forces unrelated edits.
- Give the smallest fix that preserves the contract, in a sentence or a code block of at most five lines.
- Report one issue per root cause, ordered from most harmful to least, without severity tags.
- Don't use pattern labels (such as shotgun surgery or SOLID), keep Toby skill names out of the findings, and don't quote the current code back.

End the report with these optional lines when they apply:

- `Not run:` listing the commands you couldn't run and each issue you found only by reading.
- At most one `Question:` line when a product decision or unreadable file settles whether an issue is real. Don't ask about a choice that the docstring or PR description states, or a guard that unchanged code relies on.

## What to check

Review the current diff unless the user gives a scope. Read the PR description first, then the changed code, callers, tests and relevant configuration. Trace each cause to a caller and a reachable consequence.

Try the same input before and after the change. If both versions fail the same way, report it only when the request covers that failure or the user asked to audit existing code.

1. **Bugs.** Wrong output, a crash, an error hidden from a caller that needs it, or a changed contract or format that breaks callers or stored data.
2. **A bug fix without a regression test.** Check whether any test catches the original failure. Follow the repair checks below.
3. **Security.** Authentication, authorization, injection, secrets, path traversal, unsafe deserialization, CSRF, SSRF, XSS, and cross-tenant data exposure. State the attacker's request and what it exposes.
4. **Acceptance criteria.** An unmet criterion from the request, ticket, or plan group. Quote the criterion and give the command or input that fails it.
5. **Repo rules.** A break of a rule in the project's `AGENTS.md` or contributing guide. Quote the rule at `path:line` and the `file:line` that breaks it.
6. **An untested entry point.** A new route, job, or consumer that no test calls through its entry point. Deleting a required line in the handler leaves the suite passing.

When reviewing a plan or spec, read every file in it and report each promised feature that no step builds at `path:line`. Check changed entry points against `../toby-swd-hardening/SKILL.md`. Check `references/skills-diff.md` when the scope includes a skill or agent config.

## Design

Check designs even when tests pass. Use the design questions in `toby-swd-architecture`. Open `../toby-swd-extensibility/references/solid.md` and apply all five SOLID questions to changed code and plans. Include approved designs and copied code.

Follow each decision through its callers, including jobs, previews and early returns. Try one change supported by the request, code or history. Trace it on paper or in a disposable copy. Show which guarantee breaks or which edits must happen together.

- Where does each caller apply the rule? Check prices, limits, permissions and state changes. Even if two copies agree today, cite both places and show which change requires both edits. You don't need a past incident. Say the callers disagree today only if the same input gives different answers.
- What does an early return protect? Keep a check for missing input or the caller's account local. Two branches that use the same field for different decisions can change separately.
- Does shared code check one customer's ID? Show what happens when that customer loses the capability or another gains it. Use the capability when it determines the behavior.
- Does a caller write another module's table or parse its format? If three or more functions pass a value through without reading it, find who needs it. Show which edits have to happen together.
- When a new case reaches an older switch, what does the default do? Check every switch that needs the case. For a closed set, add the missing case in your proposed fix. Use `assert_never` or `never` where the language supports it.
- Where does the app create each dependency? Try the same valid input with each implementation. Compare results, errors and side effects. Does a subclass reject a call its parent accepts?
- Which methods does each caller need? If an interface forces a provider to fake a method, try omitting it. Show why the provider can't compile or start without it. Explain how to separate it. Don't assume anyone calls it.
- Does a helper that sounds like a lookup also write, send or delete something? Follow a failure or retry and show which effect the caller misses or repeats.

**Warning signs**

Open `toby-swd-warning-signs`. Show present harm or a stated change the code makes harder. Describe the repair without naming the smell or refactoring.

## Production readiness

Check the applicable questions in `references/production.md` whenever the change affects an entry point, job, consumer, outbound call, migration, write, config, failure path, or stored format. Existing functions and unchanged signatures can change those guarantees too.

## Review a repair

Run the regression test against the original code in a disposable copy when possible. It should fail on the reported behavior and pass with the repair. A setup error proves nothing. Leave the reviewed files alone.

Read the repair as a new change. Check nearby callers and try a failure after the first write or external call. Inspect the result, saved state and emitted errors. Report new damage separately from any part of the original bug that remains.

## Prove each issue

- Run the focused tests for the changed files, and ask before running broader checks.
- Test changed arithmetic and conditions with negative, zero, empty, and boundary values.
- Assume the code is right and search for a validation, type, framework check, or middleware guard that blocks the failure. Drop the issue unless you can explain why that guard misses. When possible, spawn a subagent per candidate issue to search for the guard.
- Exercise the real entry point when available. For retries, concurrency, persistence, and diagnostics, inspect the resulting state or emitted output. A passing happy-path test doesn't establish those properties.
- Claim only what your reproduction steps cause, and claim data loss only when the steps delete, overwrite, or corrupt stored data.
- Confirm the proposed repair preserves caller obligations, persisted formats, and necessary error information. Use verified line numbers in the reviewed version.

## Don't report

- Method length, naming taste, formatting, or awkward code that passes the Design section above.
- Similar code that handles independent decisions and preserves the guarantees each caller needs.
- An unrecoverable error that the code rightly lets crash.
- A missing rate limit or audit log without a reachable failure or a requirement in `references/production.md`.
- Environment variables and CLI flags as attacker-controlled input for injection, unless a request or untrusted file sets them. Still report missing startup validation on required config or secrets exposed in a client bundle.
- Anything hedged with "consider" or "might".

## Choosing the fix

When the fix is unclear, open `../<skill>/SKILL.md`:

- `toby-swd-architecture` for boundaries, special cases, and duplicated rules
- `toby-swd-modules` when two modules share one format or pass parameters through intermediate functions
- `toby-swd-extensibility` for switches, interfaces and subclasses
- `toby-swd-warning-signs` for code smells and their refactorings
- `toby-swd-e2e` for untested entry points
