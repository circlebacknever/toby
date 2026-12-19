---
name: toby-swd-warning-signs
description: >-
  Contains the warning signs in code from Martin Fowler's Refactoring. Each
  sign is a question, with the case where the code is fine and the refactorings
  that remove it. Use it when deciding what to refactor or reviewing code for
  design problems. Skip it for a bug, which toby-bug-fix covers.
---

# Toby SWD Warning Signs

Use these questions to spot code that makes the next change harder or leads readers to expect the wrong result. Check the exception before proposing a change. When the evidence spans files, quote the search that found it.

`toby-refactor` and its `references/catalog.md` give the steps for each fix. In user-facing replies and reviews, describe the concrete fix in plain words without naming the catalog labels below.

## Names and comments

- **Mysterious Name:** does a reader have to read the body to learn what a function, variable, or field does? Keep standard domain terms and short loop counters (`i`), and rename anything vague (`toby-swd-clarity`).
- **Comments:** does a comment explain what a block does because the code is hard to follow? Keep comments that state why, a unit, or an invariant, and extract or rename hard-to-follow code so it explains itself. Rewrite any comment the diff made false, quoting the line that contradicts it.

## Duplication and size

- **Duplicated Code:** do two or more places repeat the same business rule that must change together? Leave blocks alone when they look similar by coincidence, and extract a shared helper function when they must change together.
- **Long Function:** do nested conditions hide a write or mix unrelated jobs? Keep steps that use the same local state together (see “Split or merge” in `toby-swd-modules`). Extract a task if a reader can understand it separately and follow the remaining code more easily.
- **Large Class:** does a class have fields used by only a subset of its methods, or two method groups that never interact? Keep the class whole when most methods use most fields, or extract the separate group into a delegated helper class.
- **Long Parameter List:** does a caller have to check the declaration to get the argument order right, or pass a flag that switches the function between two jobs? Split flag-switched functions in two, or group related parameters into a parameter object.
- **Data Clumps:** do the same two or three values (such as `start` and `end`) travel together across multiple signatures? Use a type such as `DateRange` when it prevents swapped arguments or puts repeated validation in one place. Keep separate arguments when callers can tell them apart and the checks are already shared or local to one caller.

## Change

- **Divergent Change:** does a module change for unrelated reasons, such as a new tax rate and a new database column? Move each job into its own module when they can change independently. Keep the steps together when they implement the same rule.
- **Shotgun Surgery:** does changing one rule require edits across several files? For example, move each copy of a refund deadline into one function. Leave generated copies alone when the generator updates them from one source.
- **Repeated Switches:** do multiple switches check the same type or status? Keep two exhaustive switches when one selects a shipping fee and the other selects a label, since those rules can change independently. Use `toby-swd-extensibility` when the switches repeat the same rule.

## Data

- **Global Data:** can code anywhere mutate a module-level variable, singleton field, or class variable? Keep constants and startup-initialized config, and wrap mutable globals behind functions or move the state into an instance.
- **Mutable Data:** does a function return its result by mutating an input argument, or expose mutable state that callers must track? Keep local variables, mutator methods, and caller-supplied performance buffers, and otherwise return a new value or read-only view.
- **Primitive Obsession:** does code pass a domain value (money, email, date range) as a bare string or number whose validation repeats across call sites, or repeat a magic literal (`attempts > 3`) across files? Wrap the value in a type that validates in its constructor, or define a named constant.
- **Temporary Field:** does a class have a field that only one method sets? Pass that value as a parameter or extract those methods into a small helper object.

## Coupling

- **Feature Envy:** does a method read another object's fields more than its own? Keep mappers and comparators as they are, and move other calculations onto the object that has the data.
- **Message Chains:** does a caller chain through three or more objects (`order.customer().address().city()`)? Keep fluent builders and pipelines, and otherwise add a method on the target object that answers the question directly.
- **Middle Man:** does a class forward most of its methods unchanged to another object? Keep a wrapper that hides a vendor SDK behind a domain contract, and inline wrappers that add nothing.
- **Insider Trading:** do two modules read or mutate each other's private fields? Move the coupled function or field so one module manages the state.

## Code that does too little

- **Lazy Element:** must a reader jump between files to see when a write happens? Inline helpers that only forward arguments. Keep a helper that explains a decision or hides a dependency. Check that the order of writes and failures is easier to follow, even if the function grows.
- **Speculative Generality:** does code define a hook, parameter, interface, or dead function with only one caller and no second case stated in the request, a ticket, or the code? Keep exported library APIs and framework hooks, and delete unused hooks and parameters.
- **Loops:** does an imperative loop filter, map, or sum values where the repo uses collection pipelines? Keep a loop when early exits or side effects make it clearer, or rewrite it as a pipeline to match the repo.

## Classes and inheritance

- **Alternative Classes with Different Interfaces:** do two classes solve the same job behind different method names? When callers swap between them, align their signatures and extract a shared helper.
- **Data Class:** is a class only fields and getters/setters while external callers enforce its invariants? Keep plain data records at serialization boundaries, and move invariant checks and behavior methods onto domain classes (`toby-swd-interfaces`).
- **Refused Bequest:** does a subclass ignore its parent's contract or override a method to throw? Replace the inheritance with a passed-in helper object.
