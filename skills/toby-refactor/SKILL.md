---
name: toby-refactor
description: >-
  Changes how code is arranged or reads and keeps its behavior the same. Use it
  when the user asks to simplify, tidy, refactor, de-duplicate, extract, split,
  merge, move, or rename code. Use it to switch code to a new runtime,
  framework, or tool chain that keeps behavior the same. Use it to add, fix, or
  delete comments and docstrings. Skip it when behavior should change, which
  toby-build, toby-bug-fix, or toby-optimize covers. Skip it when the user wants
  findings with no edit, which toby-code-review covers.
---

# Toby Refactor

Change the structure of code so the next change costs less, while keeping observable behavior identical. Work in small steps and run the tests after each step.

## Defaults

- Name the work the refactor makes easier. Describe the next feature someone needs to add, the bug someone keeps fixing, or the behavior a reader keeps misreading.
- Decide the target design before the first edit, then move the code all the way to it.
- Keep each step small enough that a failing test points to that step. When a step fails, revert it and take a smaller step.
- Keep refactoring and behavior changes separate. When the work needs a behavior change, state it and run that change under `toby-build` or `toby-bug-fix`.
- For a requested replacement, verify every job on the new tool. For optional cleanup, count the tools or edits a future change would save, or show which result a new reader can now predict. Skip optional cleanup when it improves neither the work nor the reader's understanding.

## Tactical or strategic

State `Mode: cleanup (tactical)` or `Mode: cleanup (strategic)` in one line. The refactor is strategic when any of these apply:

- It switches the code to a new runtime, framework, build tool, or test runner.
- It moves code between modules or changes the folder layout.
- It changes a signature or exported type used across multiple files.
- The user states a target state for the whole codebase and doesn't list single edits.

When a strategic condition appears mid-refactor, say so and treat the rest of the work as strategic.

For a tool switch, make the new tool handle every job the old tool did using its own standard API and layout. Remove the old tool with its configs and dependencies, and port test assertions when switching test runners. If the request leaves the tool or goal open, ask one question in the first sentence. Recommend the option that removes the old tool.

## Steps

1. **Target.** State the target design in one or two sentences with the change it makes cheaper. Open `toby-swd-warning-signs` to check the touched code, and for strategic work open `toby-swd-strategy`.
2. **Tests.** Run the covering tests and confirm they pass. When a behavior the refactor touches lacks a test, write a test that locks in what the code returns today (`toby-swd-testing`), or list each unchecked behavior if the user declines tests.
3. **Sequence.** Open `references/catalog.md` and list the steps in plain words. For tactical work, list them in chat.

   For strategic work, use `toby-swd-plan` when the user asks for a plan or accepts your offer. Wait for plan approval before editing code.

   If an interface changes, check the new contract against every caller. Update callers together if they can ship in one change and the contract permits it. If they need to move in stages, keep the old interface available.

   Run the tests for affected callers.

4. **Apply.** Apply one refactoring step (or one caller batch in a parallel change) and run the tests before starting the next step. Commit after each passing step when the user asked for commits.
5. **Finish.** Search the repo for every removed or replaced identifier, and list any remaining match with the reason it stays.

## Other skills

Open each skill at `../<skill>/SKILL.md` that the target design needs:

- Names, comments, or docstrings: `toby-swd-clarity`.
- A split, merge, or move across files: `toby-swd-architecture`, then `toby-swd-modules`.
- A growing conditional or inheritance tree: `toby-swd-extensibility`.
- A changed signature: `toby-swd-interfaces`. A changed module structure: `toby-swd-docs`.
- An error check for a condition that can't occur: `toby-swd-errors`.

## Behavior drift

Require a passing test for the behavior each step affects. You can omit the test for a pure rename, dead code removal, or an equivalent swap when the edge case can't happen.

For a swap, cite the code or contract that rules it out, such as a schema that rejects null strings. Use the following checks before swapping or extracting code.

- **Idiom swap:** null, undefined, and empty handling, iteration order, short-circuiting, laziness, and thrown exception types all match.
- **Library substitution:** error type and message, ordering, stability, locale, timezone, precision, linear vs. quadratic growth, and sync vs. async execution all match.
- **Extracted or moved statements:** statements stay inside the same database transaction and lock acquisition order, and you don't turn sequential `await` calls into concurrent calls (or the reverse).
- **Implicit contracts:** serialized field names in queues or databases, exception types that callers higher up the stack catch, and log or metric keys stay unchanged unless every reader updates with them.
- **Helper reuse or early return:** the helper's defaults (timeouts, retries, logging, caching, errors) match the inline code, and extracted condition functions don't change state.

## Keep

- Explicit error handling for failures that can occur. Collapsing distinct error paths is a behavior change.
- Extra lines that make a write or failure easier to find. For a readability change, compare the same input before and after. Can a reader locate the first write and predict what survives a failure? Check the answer against a trace. Distinguish your own reading from an independent reader's answer.
- Every test assertion that checks behavior through the public interface.

## Bugs on the way

Don't fix a bug or security issue inside a refactoring step, because that changes behavior. Report it at `file:line` with the triggering input and why current guards miss it, and list warning signs outside the target design as follow-ups.

## Final response

Say whether you reached the target and give one example of what got easier. List the steps and tests you added. Say which cases or steps you skipped because you lacked tests. Cite bugs or follow-ups at `file:line`.
