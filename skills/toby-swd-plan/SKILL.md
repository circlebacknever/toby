---
name: toby-swd-plan
description: >-
  Contains Toby's rules for writing a plan as slices with checks that can fail.
  Use it when writing or revising a plan file. Skip it for a status update in
  chat.
---

# Toby SWD Plan

Group the steps by what a person can do or see after each change.

## Intent

Open with the user's intent in their words, the result, the work mode, and the command or action that checks the whole task. List known follow-ups in a slice or under `Out of scope` with their reasons.

## Slices

Give each slice one result a person can try. Put the route, migration, job, or email that the result depends on in the same slice. Give unrelated results their own slices.

Name each slice for its result, such as `invite shows up as pending`. Use the same name in headings, filenames, and progress reports.

Leave the system working after each slice ships. If a later slice completes the workflow, use an off-by-default release flag to hide the unfinished parts (`toby-swd-flags`).

## File layout

Title the plan `Toby's plan for [task]`. Save a single-session plan with up to three groups at `docs/plans/<feature-group>/<plan-name>.md`. Save a larger or multi-session plan as a folder at `docs/plans/<feature-group>/<plan-name>/`:

- `<plan-name>/overview.md` contains the intent, the whole-task check, the work mode, the criteria, each assumption, `Out of scope` items, the design block, and a table of group files with their criteria, dependencies, and status (`not started`, `in progress`, or `done`).
- One `NN-<slice-name>.md` per slice contains the criteria it meets, its steps, any rollback step for schema or external state changes, and its verification block.

For a single file, put the overview first, then each slice.

## Steps

Before writing implementation steps, open `toby-swd-strategy` and `toby-swd-architecture` for a change that affects behavior or design. Say what each affected module does, which details callers can ignore, and what callers must do differently. Explain why. Check any existing pattern before reusing it.

For a new case or step in a sequence, open `toby-swd-extensibility`. In the relevant step, identify the function to change and the callers that should stay unchanged. Explain how the test would catch a missed caller or a write that happens too early.

Open `toby-swd-modules` and `toby-swd-interfaces` when boundaries or contracts change. Open `toby-swd-hardening`, `toby-swd-observability`, and `toby-swd-twelve-factor` for the operational behavior the change affects, including existing paths. Put required safeguards and their checks in the slice that needs them.

Write each checkbox in one or two sentences. Put any behavior-preserving refactor first in the slice that needs it and prove it with existing tests. For each step, give the criterion number and explain what you'll create, edit or delete at each path.

If the operating guide or `toby-swd-environment` requires approval, put the exact command in its own step.

Check off each step as it finishes. When work departs from an approved step or turns up a missing step, update the plan and state what changed before continuing. Include a step-level check only when it can fail while the group's end-to-end check passes (such as a unit test for duplicate rejection).

## Verification

Start verification with a check that uses the same screen, command, route, or other entry point as the user (`toby-swd-e2e`). Run each check before and after the slice's edits and record both outputs under the check.

A check for new behavior must fail (`FAIL`) before the edit and pass (`PASS`) after. A check for existing behavior must pass (`PASS`) both times.

Leave out checks that pass even when the behavior is broken, such as "`\d invites` lists the columns" or "`grep` finds the new route".

For code that runs in production, trigger a controlled failure. Check the actual output for what ran, which request or record failed, and why. Compare what each module does and what callers can expect with the design in the plan.

## The whole feature

After each slice, show what the checks proved and wait for confirmation before starting the next one.

In the last slice, verify the whole result against the intent at the start of the plan. If the slices form a workflow, run it in the order the user follows. For independent outcomes, check each one through its own entry point.

Open `references/example.md` for a two-slice plan folder example.
