---
name: toby-build
description: >-
  Changes what code does, in slices the user can review one at a time. It
  proves each slice with a check run before and after the edit, and leaves the
  design at least as good as before. Use it when the user asks to
  add, build, implement, wire up, or finish a behavior, such as a feature, a
  ticket, an endpoint, a method, a screen, a job, a flag, a new status, or logs
  and metrics. Use it to add or change a feature in a plan or a spec.
  Skip it for wrong output, which toby-bug-fix covers, and for
  slow code, which toby-optimize covers. Skip it when behavior stays the same,
  which toby-refactor covers, and for a throwaway, which toby-swd-experiment
  covers. Skip it for a one-file text or formatting edit. Use it for a one-file
  edit that adds a case to a type, kind, or status
  branch, or changes a money or permissions rule.
---

# Toby Build

Build behavior the user can try. If the repo already does what they asked, show the evidence at `file:line` and stop.

Open skills at `../<name>/SKILL.md`. Use `toby-swd-environment` before any state-changing, runtime-affecting, destructive, or full-repo command, or during user-led verification. Use `toby-swd-experiment` when a trial must settle a value such as batch size.

## 1. Check risk

State `Mode: durable implementation (tactical)` or `Mode: durable implementation (strategic)` in one line. Strategic work needs a written plan and includes:

- a new module, boundary, or subsystem without a similar one in the repo
- a new external API, event, or stored format, or a change that affects how producers or consumers use one
- a migration that changes how existing data is read or written, or requires a staged deployment
- a change to compatibility, auth, permissions, billing, money, or privacy rules
- a behavior that three or more call sites depend on
- a UI workflow across multiple screens, or work spanning multiple sessions

Any risk above makes the work strategic, even for a one-line edit. Otherwise, adding an optional parameter or response field can be tactical if callers can ignore it. Check for clients that reject unknown fields.

The same test applies to a new table or a column that allows nulls or has a default.

Switch to strategic work if any condition above emerges later. For strategic work, say why and open `references/strategic.md`. For tactical work, describe the criteria and design in chat.

## 2. Read the code

Read the current implementation, its tests, and every place that reads, renders, stores, or documents the behavior. If a test is missing, say where you searched. Include every caller or doc the change breaks.

Cite behavior claims at `path:line` or mark them as assumptions. Before adding a helper, module, component, hook, or error type, cite the closest match or the search that found none.

## 3. Write the criteria

1. Picture how the user will use the result. Open `references/criteria.md` and see `references/examples.md` for worked criteria.
2. Write one criterion per required behavior. For strategic work, add a criterion for nearby behavior that must keep working. For tactical work, list existing tests under `Check`.
3. For strategic work, open `toby-swd-e2e` before writing the Check lines.

Choose the reading that solves the whole request. Open `references/ambiguity.md` only if two readings fit and the operating guide's Decisions section doesn't settle the choice.

## 4. Group the work

A slice covers the code and checks for one result a person can try. For strategic work, open `toby-swd-plan` before naming slices. Ship a slice only when:

- It leaves the system working.
- The result is ready to use, or an off-by-default flag hides the unfinished workflow (`toby-swd-flags`).
- A user or caller reaches it from outside the module. Cite the registered route, render site, or other entry point at `path:line`.

For strategic work, show the criteria, slices, and plan path. If the user hasn't asked for a plan, offer one and wait for approval. For tactical work, use one slice and give each criterion one line in chat.

## 5. Design

Check where the rule runs, what callers must do, and what happens on failure. Open `toby-swd-strategy` if the change affects a boundary, a shared rule, a caller obligation, or failure handling. Cite the existing design you reuse and why it fits.

Open `toby-swd-architecture` for any affected business rule, state, dependency, or entry point, including existing code. Record decisions and checks to compare with the finished diff.

Run the “Before the first edit” check in `toby-swd-campfire` once per slice. Open the relevant guides below.

- Open `toby-swd-modules` when you change what a module does, which details it hides, what it depends on, or how callers use it.
- Open `toby-swd-interfaces` when you change a signature or what callers can expect. Include side effects, order, errors, and when resources close.
- Open `toby-swd-extensibility` before adding a case, stage, implementation, interface, or subclass. Include branches on type, kind, status, or provider, even inside existing code.
- Open `toby-swd-errors` for a failure case, retry, timeout, or validation.
- Open `toby-optimize` for a stated time or memory budget, or when you add a cache, batch, or queue for speed.
- Open `toby-swd-hardening` and `toby-swd-observability` when the change affects an entry point, job, consumer, outbound call, write, or failure path.
- Open `toby-swd-twelve-factor` when the change affects dependencies, config, secrets, service connections, process state, startup, shutdown, concurrency, or log destinations.
- Open `toby-swd-clarity` when the change affects names, types, comments, or control flow a reader could misread.

Before editing, say which function applies each rule, why, and what changes for callers. Include any refactor and any alternative that affects the user's choice. For production code, explain how to diagnose a repeat failure with existing tools.

Read “Don't build” in `references/checks.md` before writing a plan or editing code. Verify library behavior in the installed source or mark it as an assumption.

## 6. Plan approval

For strategic work, write the plan after the user asks for it or accepts your offer. Wait for the user to approve the plan before editing code.

## 7. Build one slice at a time

Open `toby-swd-testing` before the first edit.

- Build one criterion at a time.
- Read the installed source for each external function, config field, env var, CLI flag, prop, or error type you use, unless the repo already calls it at a cited `path:line`.
- When the code needs a different module, boundary, or signature than the design states, stop, update the design, and state what changed.
- Open `toby-swd-docs` when module structure changes or the change alters an API described in a `README.md` or `AGENTS.md`.

## 8. Prove the slice

Follow the before-and-after checks in `toby-swd-testing`. Run the change the way a user would, or open `toby-swd-e2e` and run the entry-point test. Run the “After the tests pass” check in `toby-swd-campfire` once per slice.

For changed operational paths, run the diagnostic check in `toby-swd-observability`. Trigger a representative failure and inspect the actual emitted output. Record what identifies the operation, affected record or request, outcome, and cause, and check that sensitive data stays out.

## 9. Check the finished work

Compare the diff with the design and checks from step 5. Check the red flags in `references/checks.md`. If you changed what a module does or what callers can expect, revisit the relevant skill. Run the design and diagnostic checks even when the tests pass.

Ask yourself these questions.

- If you change one rule, which callers need another edit? Check early returns too. Keep local input checks where they apply.
- Can an operator change a deployment setting without editing code? Can callers use each implementation with the same inputs and handle its errors?
- From each entry point, can a reader see the first write or external call? Follow a failure and any retry. Check what changed and what the caller can safely repeat.

Fix problems within scope. After each correction, rerun the original check and test nearby callers for new failures. Keep any independent review read-only.

## Final response

Start with what the user can do now. Say what still fails or remains unverified. Follow "Final response" in `references/checks.md`.
