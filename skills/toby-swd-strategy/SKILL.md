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

1. State the change in one sentence. Follow one success and one failure from each caller. Find the rule, the first write or external call, and what must stay true if it fails.
2. Check `toby-swd-modules`, `toby-swd-interfaces`, and `toby-swd-architecture` even for small edits. A function can change what callers must do even if its parameters stay the same.
3. Start with the simplest correct design. If nearby code passes the same checks, cite it and say why it fits.
4. Compare two designs when you split work between modules, change what callers can rely on, or find a flaw in the current design. Pick the strongest alternative that divides the work differently. Compare what each caller must do, which details it can ignore, which rules each module enforces, and what happens on failure. If you're replacing a tool or structure, both designs must replace it completely.

## Try the change

List the changes you expect next. Include only those you can trace to the request, a ticket, a TODO, or `git log`. For each, identify the edits you'd need and the callers that should stay unchanged. If two callers would enforce the same rule, put it in one function. Remove any extra layer that only passes the work along.

Open `toby-swd-extensibility` for new cases, ordered steps, or interchangeable implementations. If you don't know what's next, design for the cases you can see today. Use checks 3 and 7 in `toby-swd-modules` to decide which work to handle for callers and whether to split a function.

## Existing code

Before editing existing code, follow "Before the first edit" in `toby-swd-campfire`. After the tests pass, follow its "After the tests pass".

## The shortcut

Take a shortcut only when one of these holds:

- The user accepted the shortcut and its cleanup cost to meet a hard external deadline.
- The refactor would change an interface other teams or external callers use. Coordinating that change falls outside the request.
- You need facts you don't have and can't find in the repo to choose the design.

Speed alone doesn't qualify. If you take a shortcut, leave a comment. Explain what you deferred, why, and when to finish it.

## Report

Explain the choice through its effect on a caller. Mention any shortcut you took. Discuss an alternative if the user might prefer it.

Open `references/examples.md` when comparing two approaches for a caller-facing change or labeling a deadline shortcut. Open `references/design-note.md` when recommending or explaining a design in chat.
