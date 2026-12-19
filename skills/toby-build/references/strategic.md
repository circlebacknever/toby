# Strategic work

Open this file when step 1 of `toby-build` marks the work strategic. Each section below adds to a step in the skill body.

## Reading the code

Read the affected callers. Find the closest existing feature and trace it from its entry point through its implementation, tests and docs.

Check the parts you want to reuse against “Design check” in `toby-swd-architecture` and “Red flags” in `toby-swd-modules`. Avoid copying a module whose interface is nearly as complex as its implementation.

If the repo lacks a similar feature, compare the two closest patterns available before creating a second file. Explain which one fits. If neither fits, explain why. See the seat billing example and the other examples of how to group work in `references/examples.md`.

## Group approval

Pause after each group in an approved plan.

1. Open with what the user can now do, using the slice's name.
2. List what proved it and what the next slice does.
3. State the assumptions behind the next slice. Flag any risk that changes the plan or requires a new criterion.
4. Wait for approval before starting the next group.

## Design

Include the following details where they affect the plan.

- The structure you chose, and the main reason for it.
- An alternative and its trade-off, if it affects the user’s choice.
- The existing feature you used as a model and any design differences that affect this change.
- Each rule the feature adds, with the one function that computes it and every caller of that function.
- Each new or changed module, with the details it hides from its callers.
- Each new or changed signature and any comment that explains its contract.
- The checks from `toby-swd-hardening`, `toby-swd-twelve-factor`, and `toby-swd-observability` that apply to this code.
- Any refactor that you run before the feature code.

## Resuming half-built work

Before touching code, recover the mode, the criteria, the plan, the steps you already checked off, and the last decision the user approved. When you can't find one of these, rebuild it from the code and the original request. List which ones you rebuilt and confirm them before continuing, because criteria that you rebuild from a diff repeat the diff's mistakes.

Half-built experiment code stays experiment code until the user says otherwise.
