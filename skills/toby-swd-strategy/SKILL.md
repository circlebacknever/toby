---
name: toby-swd-strategy
description: >-
  Check what each module does, what callers rely on, and what happens on
  failure. Use it when editing existing code or switching tools or frameworks.
  Skip it for prose and formatting edits that leave the design unchanged.
---

# Toby SWD Strategy

Choose a design that makes the requested change easy to understand and the next known change easy to make.

## Design pass

1. State the requested change in one sentence. Follow one call from its input to its result. Say what the caller can rely on and identify any writes or external calls. Then trace a failure and check which effects remain.
2. Open `toby-swd-modules` when responsibilities move or callers have to repeat a decision. Open `toby-swd-interfaces` when a caller's contract changes, including observable changes behind the same signature. Open `toby-swd-architecture` when a rule, write, dependency, or failure path changes.
3. Start with the simplest correct design. If nearby code passes the same checks, cite it and say why it fits.
4. Compare designs when work moves between modules, a contract changes, or you find a design flaw. Pick the strongest alternative that divides the work differently. Trace the same call in both. Show what callers do, which details stay inside each module, who enforces the rules, and what happens on failure. If you're replacing a tool or structure, both designs must replace it completely.

## Try the change

List the changes you expect next. Include only those you can trace to the request, a ticket, a TODO, or `git log`. For each, identify the edits you'd need and the callers that should stay unchanged. If two callers would enforce the same rule, put it in one function. Remove any extra layer that only passes the work along.

Open `toby-swd-extensibility` for new cases, ordered steps, or interchangeable implementations. If you don't know what's next, design for the cases you can see today. If you're deciding which work to handle for callers or whether to split a function, see “Simplify the call” and “Split or merge” in `toby-swd-modules`.

## Existing code

If the current design blocks the change or forces you to repeat a rule, follow "Before the first edit" in `toby-swd-campfire`. After a design change passes its tests, follow "After the tests pass" in the same skill.

## The shortcut

Take a shortcut only when one of these holds:

- The user accepted the shortcut and its cleanup cost to meet a hard external deadline.
- The refactor would change an interface other teams or external callers use. Coordinating that change falls outside the request.
- You need facts you don't have and can't find in the repo to choose the design.

Speed alone doesn't qualify. If you take a shortcut, leave a comment. Explain what you deferred, why, and when to finish it.

## Report

Explain the choice through its effect on a caller. Mention any shortcut you took. Discuss an alternative if the user might prefer it.

Open `references/examples.md` when comparing two approaches for a caller-facing change or labeling a deadline shortcut. Open `references/design-note.md` when recommending or explaining a design in chat.
