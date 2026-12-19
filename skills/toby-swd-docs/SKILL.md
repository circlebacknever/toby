---
name: toby-swd-docs
description: >-
  Contains Toby's rules for a module's README.md and AGENTS.md. Use it when a
  module's structure or commands change, or when the user asks to write or
  update a module's README or AGENTS.md. Skip it for other prose, which
  toby-voice covers.
---

# Toby SWD Docs

In this skill, `AGENTS.md` refers to a module documentation file inside the user's project, and never to the Toby operating guide.

## Reader check

Help a new reader use or change the module. Follow one input to its result or first write. Explain unfamiliar terms and surprising rules with a concrete example. Support each quality claim with an observable behavior or a measurement. Keep humor that helps explain the point.

For a known next change, point to the file or function to edit. Explain what could break and which test would catch it. For each plan step, say what to edit and how to tell whether it worked.

For a meaningful public operation or command, give a minimal runnable example with its required setup and expected result. Include a relevant failure and the caller's next action when correct use depends on it. Use the repo's actual names and commands. Run changed examples when the environment permits it, and state which ones you couldn't check. Don't claim an example runs when you only read it.

## AGENTS.md

Start the module’s `AGENTS.md` with the rules and limits an agent could miss while editing it.

### Scope

Create an `AGENTS.md` only when the user asks or the repo already keeps one at each module root (such as a service or domain package). Never create one in a leaf folder, a single-file utility folder, or a grouping directory. Put those notes in the nearest module-root `AGENTS.md` above it.

### Sections

Use these headings in order, and omit any section that has no facts to state:

1. **What this is.** One or two sentences on what the module does, plus why it exists when the code or user states that reason.
2. **Commands.** The narrowest build, test, and lint commands for this module (`pnpm test --filter notify`).
3. **Constraints.** Business, product, regulatory, or external constraints that force non-obvious code, with the outside reason and the failure each constraint prevents.
4. **Cross-module decisions.** Record each decision that spans modules once here. Link to it from a call site only when the caller has an obligation a reader could miss.
5. **Extension rules.** Where new files go, the conventions to match, and which upstream or downstream modules a change affects.

### Content

- State only facts from the code, the docs, or the user's request, once, in the section where they belong.
- Cite a file when it helps a reader find a rule or avoid a mistake. Skip file lists that repeat the directory tree.
- Describe purpose, constraints, and boundaries, and point to interface comments and external specs without copying them.
- Use literal verbs for files (`stores`, `calls`, `validates`), and update `AGENTS.md` whenever a job moves between modules, a module dependency changes, or a constraint changes.

## README.md

A `README.md` is for a human who calls or maintains the module. Create one only when the user asks or when adding a package, service, or standalone feature where:

- Humans call its public API directly, or must learn the package from scratch.
- Its purpose isn't obvious from its name and layout.
- Correct use depends on initialization order, required config, or a gotcha the type system doesn't prevent.

Leave internals, version history, and copied interface comments out, and use these sections in order:

1. **What this is.** One or two sentences on the problem it solves and who calls it.
2. **How to use it.** Required setup, a minimal example for the common case, and its expected result.
3. **Concepts.** The terms a caller needs, each connected to a concrete action or example.
4. **Public API** (when not obvious from code), linking to generated docs or interface comments.
5. **Known gotchas.** Ordering, required environment, or edge cases the API doesn't guard against.

Update `README.md` whenever the public API or caller constraints change.

## Red flags

Check each doc you wrote or touched against these items:

- You created an `AGENTS.md` in a leaf folder.
- The doc copies implementation mechanics or signatures that belong in docstrings.
- A call site repeats the reason for a shared decision or omits a link a caller needs to follow that decision.
- A structural or API change left an existing `AGENTS.md` or `README.md` describing the old state. Update the doc or report the stale line at `file:line`.
- You could delete a line in `AGENTS.md` without causing an agent mistake.
- A reader can't explain one input, its result, and the reason for a documented constraint after reading the relevant section.
- An example needs an unstated variable, setup step, credential, or ordering assumption.

Open `references/examples.md` before writing a new `AGENTS.md` or `README.md`, or when deciding which folder gets one.
