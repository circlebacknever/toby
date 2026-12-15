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

When the repo already does what the user asked, say so at file:line and stop.

To open a skill, read `../<name>/SKILL.md` relative to this skill's folder. Open `toby-swd-environment` before any state-changing, runtime-affecting, destructive, or full-repo command, or during user-led verification. When the work needs a value that only a trial run can settle, such as a batch size, open `toby-swd-experiment` for that value.

## 1. Size the work

State `Mode: durable implementation (tactical)` or `Mode: durable implementation (strategic)` in one line. The work is strategic, and needs a written plan, when it touches any of these:

- a new module, boundary, or subsystem without a similar one in the repo
- an API called outside this deploy, an event, or a stored format
- a migration, unless it only adds a table or a nullable/defaulted column
- a new or changed rule for auth, permissions, billing, money, or privacy
- a behavior that three or more call sites depend on
- a UI workflow across multiple screens, or work spanning multiple sessions

Adding an optional parameter with a default, adding a response field, or reusing an existing check stays tactical. Removing, renaming, or retyping a field, or changing what callers must handle, is strategic. When a strategic trigger turns up mid-build, switch to strategic, say so, and open `references/strategic.md`.

Tactical work is one slice, with its criteria and design in chat. For strategic work, open `references/strategic.md`.

## 2. Read the code

Read the file that implements the behavior today, its tests, and every place that reads, renders, stores, or documents it. When you don't find a test, state where you searched, such as "`tests/orders/` doesn't have a test for `cancelOrder`." Include every caller or doc the change breaks in the work.

Cite `path:line` for each claim about how the code behaves, or mark it as an assumption. Before adding a helper, module, component, hook, or error type, search the repo and cite the closest match or the search that found none.

## 3. Write the criteria

1. Picture how the user will use the finished result, and open `references/criteria.md`.
2. Write one criterion per required behavior. In strategic work, add a criterion for nearby behavior that must keep working, and in tactical work, list the existing tests in the Check.
3. For strategic work, open `toby-swd-e2e` before writing the Check lines.

Take the reading that covers the whole request and solves the user's problem. Open `references/ambiguity.md` only when two readings fit the words and neither has a usual answer under the operating guide's Decisions section.

## 4. Cut slices and stop

For strategic work, open `toby-swd-plan` before naming the slices. Ship a slice only when:

- It leaves the system working.
- It is complete on its own, or you hide it behind an off-by-default flag (`toby-swd-flags`).
- A user or caller reaches it from outside its module, at a cited `path:line` such as a registered route or render site.

At stop 1 of strategic work, show the criteria under `What done means for [task]`, the slice names, and the plan's path. Offer to write the plan there and wait for approval. Tactical work states each criterion on one line in chat and continues in the same reply.

## 5. Design

Follow `toby-swd-strategy` even for a change inside one function. Before you reuse a nearby design, check where the rule runs, what callers must do, and what happens on failure. If it fits, keep the comparison short. Cite the example and explain any part you won't copy.

Open `toby-swd-architecture` when the change affects a business rule, state, a dependency, or an entry point, including existing code. Record the design decisions and applicable checks so you can compare them with the finished diff.

Open `toby-swd-campfire` and run its "Before the first edit" check. Then open each skill whose condition holds:

- Open `toby-swd-modules` when you change what a module does, which details it hides, what it depends on, or how callers use it.
- Open `toby-swd-interfaces` when you change a signature or what callers can expect. Include side effects, order, errors, and when resources close.
- Open `toby-swd-extensibility` before adding a case, stage, implementation, interface, or subclass. Include branches on type, kind, status, or provider, even inside existing code.
- Open `toby-swd-errors` for a failure case, retry, timeout, or validation.
- Open `toby-optimize` for a stated time or memory budget, or when you add a cache, batch, or queue for speed.
- Open `toby-swd-hardening` and `toby-swd-observability` when the change affects an entry point, job, consumer, outbound call, write, or failure path.
- Open `toby-swd-twelve-factor` when the change affects dependencies, config, secrets, service connections, process state, startup, shutdown, concurrency, or log destinations.
- Open `toby-swd-clarity` when the change affects names, types, comments, or control flow a reader could misread.

Before editing, say which function applies each rule, why you chose it, and what changes for callers. Include any refactor and any alternative that would affect the user's choice. For code that runs in production, explain how to diagnose a repeat failure with the tools already in use.

Check the installed source for any library behavior you rely on. Mark anything you couldn't verify as an assumption. Read "Don't build" in `references/checks.md` before writing the plan or the first edit.

## 6. Write the plan and stop

For strategic work, write the plan and stop for approval at stop 2 before the first edit.

## 7. Build one slice at a time

Open `toby-swd-testing` before the first edit.

- Build one criterion at a time.
- Read the installed source for each external function, config field, env var, CLI flag, prop, or error type you use, unless the repo already calls it at a cited `path:line`.
- When the code needs a different module, boundary, or signature than the design states, stop, update the design, and state what changed.
- Open `toby-swd-docs` when module structure changes or the change alters an API described in a `README.md` or `AGENTS.md`.

## 8. Prove the slice

Run each criterion's check before and after the change in the form `toby-swd-testing` gives. Run the change the way a user would, or open `toby-swd-e2e` and run the entry-point test. Then run "After the tests pass" in `toby-swd-campfire`.

For changed operational paths, run the diagnostic check in `toby-swd-observability`. Trigger a representative failure and inspect the actual emitted output. Record what identifies the operation, affected record or request, outcome, and cause, and check that sensitive data stays out.

## 9. Check the finished work

Compare the diff with the design and checks from step 5. Check the red flags in `references/checks.md`. If you changed what a module does or what callers can expect, revisit the relevant skill. Run the design and diagnostic checks even when the tests pass.

Check your own changes before handoff. Keep these questions internal.

- If you change one rule, which callers need another edit? Check early returns too. Keep local input checks where they apply.
- Can an operator change a deployment setting without editing code? Can callers use each implementation with the same inputs and handle its errors?
- From each entry point, can a reader see the first write or external call? Follow a failure and any retry. Check what changed and what the caller can safely repeat.

Fix problems within scope. After each correction, rerun the original check and test nearby callers for new failures. Keep any independent review read-only.

## Final response

Start with what the user can do now. Say what still fails or remains unverified. Follow "Final response" in `references/checks.md`.
