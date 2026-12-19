---
name: toby-code-review
description: >-
  Checks whether a change meets its promises and preserves existing behavior.
  Reports bugs first, then gaps in tests, clarity and design.
  Leaves the code unchanged. Use it when the user asks to review, check, or
  audit a diff, a PR, a commit, a branch, the working tree, a plan, or a spec.
  Use it when the user asks what is wrong with a change. Skip it
  when the user wants the code changed, which toby-refactor or toby-bug-fix
  covers. Skip it for a question about how code works, which toby-explain
  covers.
---

# Toby Code Review

Check the change against its promises. Leave the code unchanged.

## Report

Lead with what breaks, which security risks the change adds, and which requirements it misses.

Write one short comment per cause, in order of impact. Start with what the caller does and what happens. Cite the cause, say who it affects, and suggest the smallest safe fix.

For a suspected regression, try the same input before and after the change. If you can't tell when the problem began, say so. Report any new harm separately.

Label an existing issue “pre-existing” and put it and its evidence under **Improvements**. If the change was supposed to fix it, lead with the missed fix. Keep the label and quote the requirement.

Use the ticket when the PR summary is broader. For example, “handle invalid requests” doesn't tell you which fields are required. Keep an old validation bug under **Improvements** unless the requirement covers that field.

Also use **Improvements** for test gaps, confusing code, reuse, simpler designs and extensibility. For a missing test, give the input and expected result. A missing test alone doesn't prove a bug.

Say what you checked and what passed. Identify conclusions based on inspection alone. Use `Not run:` for checks you skipped.

```text
Cancelling an order twice refunds the customer twice (orders/cancel.py:42). `cancel()` calls `refund()` without checking the order's status. Reject a second cancellation with 409.

I sent two requests for the same order and found two refunds.

Improvements

Test two cancellations of the same order. Assert that the second returns 409 and the customer gets one refund.

The missing date is pre-existing (receipt.py:21). Both versions omit it on reprints. Use the payment date.
```

Use `file:line` and the code's identifiers. Keep fixes to one sentence or five lines of code. Skip severity tags, pattern labels, skill names and copied code.

If only improvements remain, say you didn't find a regression or missed requirement. If nothing needs attention, say “No issues found.” Omit empty sections. End with one `Question:` only if a product decision or unreadable file determines the answer.

## What to check

Use the scope the user gave you. Otherwise review the current diff. Start with the requirements and any PR description.

For a plan or spec, read the cited files and check the design against current callers. Find the step and check for each promised result. Cite any omitted requirement at `path:line`.

For code, read the changes, callers, tests and relevant configuration. Trace each suspected failure to a caller that can trigger it.

1. **Bugs.** Wrong output, a crash, an error hidden from a caller that needs it, or a changed contract or format that breaks callers or stored data.
2. **Security.** Authentication, authorization, injection, secrets, path traversal, unsafe deserialization, CSRF, SSRF, XSS, and cross-tenant data exposure. State the attacker's request and what it exposes.
3. **Acceptance criteria.** Quote the unmet requirement and give the failing command or input.
4. **Tests.** Check the original bug and each new route, job or consumer through its entry point. Report a coverage gap only if you can show a regression the existing assertions miss. Skip lists of untested inputs.
5. **Repo rules.** Cite the project's rule and the violation at `file:line`. Keep conventions under Improvements unless they block delivery.

Check changed entry points against `../toby-swd-hardening/SKILL.md`. Use `references/skills-diff.md` for skills and agent configuration.

## Design

Check designs even when tests pass. Use the design questions in `toby-swd-architecture`. Open `../toby-swd-extensibility/references/solid.md` and apply all five SOLID questions to changed code and plans. Include approved designs and copied code.

Pick a likely follow-up from the request, code, or history. Trace what would change, including through jobs, previews, and early returns. Use a disposable copy for edits.

Look for an existing operation that does the same job. Check that it preserves results, errors and side effects. Suggest a simpler path when you can name the steps it removes. For confusing code, show the wrong conclusion a reader could draw.

- Where do callers check prices, limits, permissions or state changes? Cite both copies of a rule and the change that requires both edits. Claim a current disagreement only if the same input gives different answers.
- What does an early return protect? Keep a check for missing input or the caller's account local. Two branches that use the same field for different decisions can change separately.
- Does shared code check one customer's ID? Show what happens when that customer loses the capability or another gains it. Use the capability when it determines the behavior.
- Does a caller write another module's table or parse its format? If three or more functions pass a value through without reading it, find who needs it. Show which edits have to happen together.
- When a new case reaches an older switch, what does the default do? Check every switch that needs the case. For a closed set, add the missing case in your proposed fix. Use `assert_never` or `never` where the language supports it.
- Where does the app create each dependency? Try the same valid input with each implementation. Compare results, errors and side effects. Does a subclass reject a call its parent accepts?
- Which methods does each caller need? If an interface forces a provider to fake a method, try omitting it. Show why the provider can't compile or start without it. Explain how to separate it. Don't assume anyone calls it.
- Does a helper that sounds like a lookup also write, send or delete something? Follow a failure or retry and show which effect the caller misses or repeats.

Open `toby-swd-warning-signs`. Show present harm or a stated change the code makes harder. Describe the repair without naming the smell or refactoring.

## Production readiness

Use `references/production.md` for changes to entry points, jobs, consumers, outbound calls, migrations, writes, config, failures or stored formats. Include changes inside existing functions.

## Review a repair

When possible, run the regression test in a disposable copy. Check that the original code fails on the reported bug and the repair passes. A setup error proves nothing.

Check nearby callers. Try a failure after the first write or external call. Inspect the result, saved state and emitted errors.

## Verify code

- Run focused tests. Ask before broader checks.
- Test changed calculations and conditions at their limits. Try negative, zero or empty inputs where callers can supply them.
- Look for validation, types, framework checks or middleware that prevent the failure. Ask a subagent to check each suspected bug when possible. Report it only if you can explain why the checks miss it.
- Exercise the real entry point when available. For retries, concurrency, persistence, and diagnostics, inspect the resulting state or emitted output. A passing happy-path test doesn't establish those properties.
- Claim data loss only if you reproduce deletion, overwriting or corruption of stored data.
- Confirm the proposed repair preserves caller obligations, persisted formats, and necessary error information. Use verified line numbers in the reviewed version.

## Don't report

- Method length, naming taste, formatting, or awkward code that passes the Design section above.
- Similar code that handles independent decisions and preserves the guarantees each caller needs.
- An unrecoverable error that the code rightly lets crash.
- A missing rate limit or audit log without a reachable failure or a requirement in `references/production.md`.
- Environment variables and CLI flags as attacker-controlled input for injection, unless a request or untrusted file sets them. Still report missing startup validation on required config or secrets exposed in a client bundle.
- Speculation without a concrete trigger or consequence.

## Choosing the fix

If the repair is unclear, open the relevant guide at `../<skill>/SKILL.md`.

- `toby-swd-modules` when two modules share one format or pass parameters through intermediate functions
- `toby-swd-extensibility` for switches, interfaces and subclasses
- `toby-swd-warning-signs` for code smells and their refactorings
- `toby-swd-e2e` for untested entry points
