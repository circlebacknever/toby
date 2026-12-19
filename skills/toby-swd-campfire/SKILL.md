---
name: toby-swd-campfire
description: >-
  Contains Toby's refactor before a change and the design check after it. Use
  it when a change lands in code that makes the change hard, or after the tests
  pass to check the design. Skip it when the user asks for a refactor alone,
  which toby-refactor covers.
---

# Toby SWD Campfire

If the current code makes the feature hard to add, simplify it first. Check the design again after the tests pass.

When the user asks for the smallest diff, move or repair a rule if the requested behavior depends on it. Run the design check and list other cleanup as optional. If you take a shortcut allowed by `toby-swd-strategy`, state why it qualifies.

## Before the first edit

If you hit one of the obstacles below, refactor without changing behavior. Run the existing behavior through the new structure before you add the feature.

For example, put a refund deadline the route and worker both calculate in one function. Confirm both callers still use the old deadline, then change it in the function.

- a business value (such as a 30-day refund window) or a multi-condition rule that you would otherwise copy or edit in two places
- a business rule computed inside an entry point that this change must edit or reuse
- a branch you must trace across files to make the change safely
- a name that hides a write or would lead you to change the wrong rule

Find every caller that applies the rule, including files you didn't expect to edit. If a route and worker use different deadlines, check which behavior the user expects. Keep any correction to a deadline separate from the move.

1. State the refactor in the design or plan. Limit it to affected files and at most one new module for a rule moved out of an entry point. Skip generated and vendored files.
2. Run tests for the current behavior or add them with `toby-swd-testing`. Preserve stored and transmitted fields, caught exceptions, transactions, and metric keys.
3. Refactor the code. Run the same tests with the same assertions before adding the feature.

## After the tests pass

Check the diff against `toby-swd-architecture`. Check what each module does, what callers rely on, which rules must always hold, and how the code runs in production.

If you're following a plan, update it before making repairs. Fix what the requested behavior requires. Correct wrong comments, dead branches, and misleading names in changed lines. Rerun the affected checks. List optional cleanup separately at `file:line` with its cost and benefit.

## Report

For each refactor or repair, cite `file:line` and explain what gets easier. For example, “Changing the refund deadline now takes one edit in `refunds.py:28`. The route and worker both call that function.”
