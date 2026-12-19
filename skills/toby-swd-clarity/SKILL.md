---
name: toby-swd-clarity
description: >-
  Check whether a reader can follow a function and predict its effects. Use it
  for names, types, comments, docstrings, and changes to control flow.
  Skip it for prose outside code, which toby-voice covers.
---

# Toby SWD Clarity

Read the name, types, and comment before the body. Can a caller tell what to pass, what changes, and what can fail? Use types for units, nullability, and valid states where possible. Document nontrivial operations, including required order and which writes survive failure.

## Follow the code

Trace a valid input through the function. If the function can reject an input, trace that case too.

If it writes data or calls a service, follow a failure or cancellation and check which effects remain. For example, if saving an order succeeds and sending its receipt fails, check whether a retry creates another order. Verify the result with a test or trace.

If a name suggests a read but the function writes, rename it. If a condition hides a write, give the write its own line. Use early returns to flatten nested checks. Preserve the order of checks, writes, and cleanup.

## Naming

Choose names that tell the reader what a value means or what a function does. A name like `i` fits a three-line loop. Use more specific names for fields, parameters and exports. Avoid overly narrow names (such as `selection` on a function that accepts any text range). Use `data`, `value`, `result`, `status`, `flag`, or `count` only in tiny scopes where the meaning is obvious.

Give each name one meaning. Use the same noun for related values and distinguish their roles, as in `sourceBlock` and `destinationBlock`. Split a function when it does two independent jobs. Keep a calculation together when one name explains the result.

## Consistency

Match the file and repo's conventions for naming, structure, error handling, and test layout, and reuse the existing term for each domain concept.

Change an existing convention only when new evidence justifies converting every call site in the same diff. When one concept has multiple names across the repo, list the repo-wide rename as a follow-up and don't add another local name.

## Check the edit

If a change affects a rule other modules depend on, update the existing `AGENTS.md` as `toby-swd-docs` describes. Leave unrelated code alone.

## Red flags

Check the touched code against each item before finishing:

- A name is vague, hard to coin, or reused for two purposes.
- A comment restates the code, or an interface comment describes internal mechanics.
- A field or parameter omits its units, bounds, or what null means when the type doesn't show them.
- Non-trivial exported code lacks an interface or field comment.
- Two paths handle the same case differently without an explanation.
- A comment promises a quality without explaining what it means for the caller. For example, explain what a repeated call returns and which writes it skips if you call a function idempotent.

Open `references/comments.md` when adding or editing a comment, docstring, or non-obvious control flow. Open `references/examples.md` when typing a hook return or documenting units, bounds, null meaning, or callbacks.
