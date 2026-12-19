---
name: toby-swd-interfaces
description: >-
  Define what callers can expect before writing the code. Use it for a
  new or changed API, exported type, signature, or observable behavior,
  including side effects, errors, ordering, and resource lifetime. Skip it for
  new fields that don't change what callers must do or can expect.
---

# Toby SWD Interfaces

Before writing a public function, define what callers can rely on in its signature and comment. Skip the comment for a private helper whose behavior is clear from the surrounding code. Callers should be able to tell what to pass, what changes, what must stay true, and what can fail.

Open `references/serialization.md` when a message or parameter object crosses a process, network, native-bridge, or disk boundary.

## The procedure

### Classify by cost

- **Cross-module or public**: another module calls it, it is exported, a separately deployed client reads its format, or changing it later is costly. Callers in the same repo still count.
- **Local**: private to one module, with every caller changeable in the same diff. A framework-fixed signature still needs a contract for the behavior callers observe.

### The comment test

An interface passes when its comment meets all four conditions:

- It states behavior, side effects, errors, and relevant units or bounds without repeating the types.
- It hides internal data structures and algorithms unless a caller must understand one to meet the contract.
- It keeps coordination inside the module where possible. Required ordering, durability, visibility, cancellation, and resource-lifetime guarantees remain explicit.
- A caller can use it correctly from its declaration and comment. Trace one normal call and a relevant failure to check that claim. Keep the explanation as short as completeness allows.

Apply the test to every public function, endpoint, RPC, and command or query object. For an obvious private helper, check the same conditions from the surrounding code.

### Compare designs

For a local interface whose responsibilities stay unchanged, write one design that passes the comment test. Open `references/design-it-twice.md` and `references/general-purpose.md` if the comment test reveals a design problem. Open them when a new or changed contract across modules leaves you a choice about who does the work. For an optional parameter, check that callers who omit it get the same behavior.

Keep the interface the user or external system requires. One design is enough if it passes the checks and makes each side's job clear. Compare ways to split the work only if the choice still matters. Don't suggest a signature that violates the request.

### Simplify the interface

Hide implementation details while exposing what callers need:

- performance settings callers tune, and errors callers handle differently (translate lower-level storage or transport errors at the boundary)
- durability and visibility guarantees, and any ordering of results or events callers rely on
- the common case in the first two or three parameters, with rare options in keyword arguments or an options object
- immutable domain types (such as `Money`, `Email`, or `DateRange`) that check bounds in their constructor, and external inputs parsed into typed values at the boundary
- automatic scope cleanup (`with`, `using`, `defer`, or a callback) whenever a module opens a file, stream, connection, lock, or timer

Write the simplest call first. For one operation, try a function or a method like `client.send`. Group methods when they must use the same connection or enforce a rule together.

Decide who supplies clients and clocks, how long they're needed, and which operations callers use. Even with one provider, an interface can spare callers from setting up a client. Skip a wrapper that leaves callers with the same work.

Run the same success and failure tests for every implementation. If a caller has to check which provider it received, move that difference into the provider or split the interface.

Open `toby-swd-twelve-factor`'s `references/config.md` when reading an environment variable or adding deploy config. Keep the signature and any interface comment accurate when behavior changes.

## Existing code

Before changing an existing interface, run the comment test on the revised contract. Check every caller in the repo against it, and update the callers whose use must change. Preserve compatibility for callers that can't move with the release. Keep public, exported, persisted, and cross-service contracts compatible unless the user approves the break.

## Red flags

Fix any match in code this change adds or edits, and list matches in unchanged code as follow-ups at `file:line`. When a new or changed interface alters what callers pass, handle, or rely on, also check `toby-swd-modules`.

- **Overexposure**: callers must configure rarely used options to run the common case.
- **Getters and setters for every field**: per-field accessors or returned mutable collections let callers bypass invariants. Replace them with behavior methods (`reserve`, `markPaid`) and read-only views or copies, except on plain data records at boundaries.
- **Fields valid only in some combinations**: optional fields such as `data`, `error`, and `loading` require a comment to explain which combinations are valid. Replace them with a tagged union that has one variant per valid state.

## References

Use the reference for the interface you're changing:

- `references/examples.md` shows a rate limiter, a `UserCard`, and a file upload redesigned with the comment test.
- `references/web.md` covers React, Solid, and Svelte hook return types, component props, and headless hooks.
- `references/mobile.md` covers React Native bridges, route params, storage modules, and screen hooks.
- `references/backend-apis.md` covers REST search endpoints, command/result objects, Go consumer interfaces, and gRPC messages.
- `references/databases.md` covers repository, query object, transaction, and migration interfaces.
- `references/caching.md` covers the cache `getOrLoad` contract, typed keys, and outage behavior.
