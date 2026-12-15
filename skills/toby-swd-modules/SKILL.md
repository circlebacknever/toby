---
name: toby-swd-modules
description: >-
  Checks where code goes and when to split or merge modules. Use it when a
  change affects what a module does, what it shares, what it depends on, how
  data moves, or what callers must do. Include changes inside one function.
  Skip it for details that leave those things unchanged.
---

# Toby SWD Modules

Put the code for a rule or format in one module so callers can use it without repeating the details.

## Where code goes

Follow "Default structure" in `toby-swd-architecture`. Look for similar code in the repo. Define a type beside the code that checks its values. Keep types for external messages beside the code that translates them. Keep business rules out of routes and jobs.

A second import alone doesn't justify a shared package. If the current split makes the change harder, follow `toby-swd-campfire`.

Before writing a parser or stream handler, try the existing library. Test valid, malformed, and incomplete input. Try cancellation where it applies. If the library falls short, handle the missing case behind the same interface and add a regression test.

## The checks

Run the checks that apply when you add or move code or change what a module does. Cite what the module handles and what callers must still do. Check nearby code before copying it. Move code across files only when the current split blocks the change or forces callers to repeat a decision.

### 1. Group related decisions

Keep the details of a file format, protocol, or pricing rule together. For example, the code that reads and writes a file needs the same format. Splitting by step can force you to change the format twice. Group pieces that share a decision, always run together, or make sense only together. Split code when two teams change it for different reasons.

### 2. Find repeated rules

If a format, storage layout, or policy changed, which modules would you edit? Put repeated details in one module. Two modules can use the same function signature without both needing to know how a file is stored.

### 3. Simplify the call

Handle the tricky parts once in the module if that simplifies each call. Prefer one call across a process or network to many small calls. The same applies when each call needs to encode and decode data. Calculate a tuning value internally if callers can't pick a better one.

### 4. Check each layer

Look for methods and variables that only pass values along. An interface can still help with one provider if it spares callers from setting up the client or translating errors. Open `references/pass-through.md` for examples.

### 5. Share behavior

Use interfaces to describe what callers need. Prefer a helper to a base class for shared code. Open `toby-swd-extensibility` when adding a case, implementation, or subclass.

### 6. Separate local checks

Keep checks that apply to one caller in that route, job, command or screen. For example, handle HTTP details in the route. Apply a shared rule in the function or type that enforces it for every caller.

### 7. Split or merge

Split only when a reader can understand each piece alone and each interface is simpler than the original. Open `references/split-or-merge.md` before splitting, merging, extracting, or inlining code.

### 8. Read the call

Look at the arguments, required checks, order of calls, and errors. Can a reader use the function without reading its body? If callers must manage the internal steps, combine them or change the split. Keep a helper that explains a decision. Inline one that only forwards arguments.

## Red flags

Check the diff against the eight checks above and these red flags:

- A reader has to open several tiny modules to understand one operation.
- Getters and setters for every field expose how the data is stored. `toby-swd-interfaces` gives the replacement methods and the plain-data exception.
- A Visitor, Factory, Observer, or Strategy makes the code harder to follow than direct calls or a lookup table.

## References

Open the platform file matching the repo's stack, and a topic file only when relevant:

- `references/examples.md` shows when to combine steps, calculate values for callers, or simplify nested components.
- `references/placement-note.md` covers how to write a placement note in chat or a plan.
- `references/web.md` covers React, Solid, and Svelte server state, shared behavior, store slices, and headless hooks.
- `references/mobile.md` covers React Native auth state and screen data access.
- `references/backend-apis.md` covers base controllers and middleware chains.
- `references/databases.md` covers ORM boundaries, row/domain/DTO splits, and read models.
- `references/caching.md` covers cache placement and eviction ownership.
