# Toby's plan for first-pass engineering quality

You asked to “implement these improvements holistically across all the skills” and “verify that they're actually producing better code on the first attempt.”

A developer should be able to find a rule, change it once, and predict how every caller will behave. Operators should be able to change deployment settings without a code edit. A reader should be able to trace a failure through the running application.

Use durable implementation for the skills and an experiment loop for the comparison. Run the whole check with `python3 -B evals/first_pass.py decide evals/results/first-pass/trial` after the approved trial in [slice 7](07-compare-first-attempts.md). Slice 1 provides this command. It must explain whether the evidence supports adoption, shows a regression, or remains inconclusive.

## Decisions

I used repeated requests from past development work to choose the tests. I’d give a fresh developer an unfamiliar codebase, ask them to change one behavior, and watch where they need help. Keep private transcripts, project names, and user code out of fixtures.

| What you’ve asked for | What would convince me |
| --- | --- |
| Extend a renderer without another scattered conditional | A new transform changes its implementation and registration. Existing transforms and callers stay intact. |
| Find where a type belongs and change a response format | A fresh reader finds the owner. The change preserves partial output, cancellation, and existing consumers. |
| Avoid fragile custom parsing and unnecessary helpers | The author checks the installed library against the real inputs. Each extra layer hides a decision a caller would otherwise repeat. |
| Understand an incident from the logs | A reader identifies the operation, request, cause, and retry outcome from captured output without rereading the implementation. |
| Separate reusable UI from feature behavior | A second screen reuses a primitive without importing the first feature. The author checks the rendered result during the slice. |
| Review a repair for new damage | A reviewer catches the new regression and leaves a valid early return alone. |

## Design

Keep the common engineering standard in the existing architecture guidance. Each workflow opens it at the decision it affects. Keep detailed methods in their own skills. Copying a checklist into every skill would give us several versions to maintain.

The author checks their own diff and fixes problems before handoff. Independent review stays read-only. The evaluator grades a frozen copy. Feedback and follow-up edits can’t raise the original score. Keep existing command interfaces and add separate commands for the trial.

Give each skill one check that matches its job. Test the engineering workflows on code, review on known defects, and explanations on what a reader understands. Check optional modes for correct activation. Report the evidence for each category separately.

## Slices

| Group | Action | Criteria | Depends on | Status |
| --- | --- | --- | --- | --- |
| 1 | [Grade a submission](01-grade-a-submission.md) | C1 | None | done |
| 2 | [Extend one rule](02-extend-one-rule.md) | C2 | 1 | done |
| 3 | [Switch providers](03-switch-providers.md) | C3 | 2 | done |
| 4 | [Trace a feature](04-trace-a-feature.md) | C4 | 2 | done |
| 5 | [Review a repair](05-review-a-repair.md) | C5 | 3, 4 | done |
| 6 | [Verify skill delivery](06-verify-skill-delivery.md) | C6 | 5 | done |
| 7 | [Compare first attempts](07-compare-first-attempts.md) | C7 | 6 | done |

## Acceptance criteria

1. C1 rejects incomplete runs, leaked grading material, wrong snapshots, and a command that always returns success.
2. C2 allows a new case without duplicating the rule or changing unrelated callers. A genuine local guard remains easy to read.
3. C3 proves configuration, failure recovery, and safe diagnostics through real entry points with local dependencies.
4. C4 lets a new reader predict behavior, locate changes, and explain side effects. The interface remains usable on narrow and wide screens.
5. C5 catches both existing duplication and regressions introduced by a repair. Reviewers justify findings with a specific consequence.
6. C6 verifies how all 31 skills load, what they promise, and whether an update preserves local edits.
7. C7 measures unaided first submissions against the frozen baseline and publishes failures alongside successes.

## Working rules

All commands run from the repo root. Use the [trial guide](../../../../evals/suites/first-pass.md) to prepare a workspace, run checks, seal the submission, grade a follow-up and compare results. Start each slice with its verification case. Install the new test in the harness first so the initial failure identifies the defect. A missing command, dependency, or device counts as blocked. Record the command, observed before and after results, and evidence path under each check. Existing behavior must pass both times. Start each refactor with passing coverage and rerun it before changing behavior.

Each slice ends with a confirmation stop. Update this table and the completed checkboxes as work proceeds. For each skill change, compare the original and revised instructions on the same case in slice 7. Local checks establish that the grader catches a defect. Keep routine design checks internal. Record a decision when it changes how someone implements, verifies, or later modifies the feature.

## Assumptions

Use the checkout at `8ea425e` as the baseline. The installed copies differ, so isolate every run from user-level skills. Use fresh Codex subagents for [slice 7](07-compare-first-attempts.md). Terra does the work, Sol grades it blind and Luna tries the follow-up. The [completed comparison](../../../../evals/baselines/runs/first-pass.md) was inconclusive. Keep the existing baselines.

## Out of scope

Leave personal installations, existing user projects, and production services unchanged. They aren’t needed to prove the skills work in isolated projects. Preserve explicit invocation for optional modes. A plain rewrite or brainstorming request shouldn’t trigger a development workflow.
