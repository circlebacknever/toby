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

Trace one valid input and one rejection through the body. Find the first write or external call. Predict what remains if the next step fails or the user cancels. Check the prediction against a test or trace.

If a name suggests a read but the function writes, rename it. If a condition hides a write, give the write its own line. Use early returns to flatten nested checks. Preserve the order of checks, writes, and cleanup.

## Naming

Pick each name so a reader who sees only the identifier guesses what the variable holds or what the function does. Make names more specific as their scope widens: `i` fits a three-line loop, while fields, parameters, and exports need exact names. Avoid overly narrow names (such as `selection` on a function that accepts any text range). Use `data`, `value`, `result`, `status`, `flag`, or `count` only in tiny scopes where the meaning is obvious.

Give each name one meaning, and pair related variables with a shared root and prefix (`srcBlock` and `dstBlock`). When a function or variable needs a long, awkward name, split its two jobs apart. Keep a calculation together when one name explains the result.

## Consistency

Do similar things the same way, and dissimilar things differently. Match the file and repo's conventions for naming, structure, error handling, and test layout, and reuse the existing term for each domain concept.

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
- A comment promises a quality without stating the behavior, invariant, or reason that makes the promise useful.

Open `references/comments.md` when adding or editing a comment, docstring, or non-obvious control flow. Open `references/examples.md` when typing a hook return or documenting units, bounds, null meaning, or callbacks.
