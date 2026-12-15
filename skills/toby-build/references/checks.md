# Checks

Read "Don't build" before writing the plan or the first edit, and read "Red flags" and "Final response" before the handoff.

## Don't build

Build none of these unless a criterion requires it and quotes the user or the ticket as its Source. Never write a criterion yourself to allow one. When one ships anyway, state the entry and the criterion that allowed it.

- A setting or hook added for an imagined future use. A deployment setting can have one caller. A temporary release flag can stay off until a later slice ships.
- An interface or adapter that only passes arguments along. Even with one provider, an adapter can handle setup, enforce a rule, or translate errors for callers.
- Error handling for a state that the types or an earlier check already rule out.
- A migration, rename, or reorganization that the criteria don't ask for.
- Performance work without a measured baseline.
- A package that the user hasn't approved and the request doesn't name.

Include these items in the change:

- For each new value, say who changes it. Follow `toby-swd-twelve-factor` for settings an operator changes between deployments. Keep business rules in the operation and provider formats in the adapter.
- Work the request implies, such as the docs, config, and old code that a migration replaces. Put each item in the plan so the user can reject it before the build.
- Diagnostics and operational safeguards that changed behavior needs. State why a metric, alert, or shutdown hook applies, and record any actual blocker.
- A defect you found in the touched path while building, with its `file:line` in the plan.
- The checks that `toby-swd-hardening` and `toby-swd-observability` require for code this change adds.
- A refactor before the feature edit that `toby-swd-campfire` allows and that you stated before the first edit, plus any fix from the `toby-swd-architecture` design check.

## Red flags

Check the finished work against each problem below, fix what you can before the handoff, and report any remaining problem at `file:line`.

- The handoff reports a criterion met, but its check never reached the changed lines, or nobody watched its test fail before the change.
- A change to a setting never reaches the client, invalid config reaches the first request, or diagnostics expose a secret.
- The unit tests pass, but the code doesn't register the route, job, or UI entry point.
- A signature changed without listing its callers, as "Brownfield Work" in `toby-swd-interfaces` requires.
- The change calls an external symbol whose installed source nobody read or cited in the repo.
- A criterion covers less than its approved wording, or you made an irreversible choice without asking.
- An edit came before the user approved its step, or a step ran differently from its approved wording without updating the plan.
- Production code contains a `TODO`, a hardcoded return, an unimplemented branch, a swallowed error, or a test fixture that production code reads at runtime.
- The handoff moves part of the requested result to a closing note, such as unbuilt slices or "the rest is wiring".
- You changed a file without a criterion or a reported cleanup explaining it.

## Final response

Explain why the change matters with one example from the code. Say what you ran and what you saw, including any logs you checked. Keep routine design questions out of the reply.

> The web route and nightly job now use the same refund deadline. Changing it in one function updates both. I tested an order one day past the deadline. Both paths rejected it before issuing a refund.

If a step, check, or slice remains unfinished, explain what blocked it and which requirement it affects. State any assumptions the user might want to change and any decision needed for the next slice. Cite `file:line` for problems outside the request that you left unchanged.

Read the reply once. Can the user tell what changed, why, and how you checked it? Cut repeated progress updates.
