---
name: toby-swd-extensibility
description: >-
  Choose a design when adding a case, a step in a sequence, an implementation,
  an interface, or a subclass. Use it for branches on type, kind, status, or
  provider, even inside existing functions. Skip it for unrelated edits to an
  early return.
---

# Toby SWD Extensibility

Open `references/solid.md` before adding a case, step, implementation, interface, parent class, or subclass. Open it whenever a plan, review, or user mentions SOLID.

## Find the rule

State the rule in everyday words. For example, “Only paid orders can ship.” Find every place that checks it, including code that rejects an order before calling `ship()`.

If several callers enforce the same rule, use `toby-swd-campfire` to put it in one place. For example, let `ship()` check payment for both the route and the worker. The route can still return 404 if it can't find the order.

Two decisions can use the same input and change independently. A change to shipping fees shouldn't require an edit to the address label, even though both use the destination country.

## Choose a pattern

Start with one function. Add more structure only to solve a current problem or support a change documented in the request, a ticket, a TODO, or `git log`.

- To pick one value by key, use a lookup table. It can also select a function if the functions are stateless and accept the same inputs. Each must return the same kind of result.
- If each case needs different fields, give each its own type. For example, an edit can have `kind: "insert"` with text or `kind: "erase"` with a count. Handle every `kind` in a switch.
- Call fixed steps in order. If the steps vary and each result is valid input for the next step, put the functions in order and run them in a loop. Show which writes survive if a later step fails.
- If providers use different clients or manage their own state, choose the provider at startup. Pass one function when that's all the caller needs. Use an interface for related operations or to keep provider details out of callers.
- Use a registry only when outside plugins must add cases without editing the central list.

Open `references/replace-the-conditional.md` to compare designs or see examples. Name each operation for what it does, such as `delivery_deadline(order)`.

## Test the choice

Test the rule through every route, job, or command that uses it. If you know the next requested change, try it in a test or on a copy. If you had to repeat a rule in callers or edit unrelated steps, revise the design. Remove wrappers that only pass arguments along.

Check the order of steps, what changed after a failure, and the cases that should still work. For a fixed set of cases, use a typed table, `assert_never`, or a test for every case. Preserve the expected response to unknown input.

## Share behavior

Pass in a helper to share code. Avoid base classes and default interface methods for reuse. If the framework requires a base class and supports `final`, mark each method `final` unless subclasses should override it. Never let both parent and subclass write the same field.
