# Grade a submission

C1 makes a misleading result visible before anyone uses it to judge the skills.

## Steps

- [x] Edit `evals/test_execution.py` and `evals/execution_grader.py`. Extract the API assertions under the existing passing tests, then apply them to the command independently.
- [x] Test full receipts, provider call counts, repeat calls, draft rejection, failure and retry, publishing, and unknown actions. Add broken candidates for constant success, a missing ID, a duplicate send, and a dropped log field.
- [x] Edit `evals/execution.py` to reuse its isolated workspace preparation. Create `evals/first_pass.py` and `evals/test_first_pass.py` for case selection, evidence validation, and scoring. Keep expected answers and probes outside the writer’s workspace.
- [x] Create `evals/suites/first-pass.md` with the trial rules in slice 7. Freeze each task, test input, rubric, model, tool allowance, and snapshot digest before scoring. Store the first diff, final reply, test transcript, actual emitted output, and subsequent edits separately under ignored `evals/results/first-pass/`.
- [x] Add `check CASE` for local reference and deliberately broken solutions. Add `decide DIRECTORY` for recorded trials. Reject duplicate IDs, missing evidence, mixed revisions, exposed answers, and attempts replaced after feedback. Preserve genuine failed attempts.

## Verification

I ran `python3 -B evals/first_pass.py check archive`. All eight fixture tests passed. Before the change, the grader accepted all four broken commands. It now rejects each one. The reference repair passed 17/17 contract checks. Constant success failed eight, including the draft rejection and missing identifiers.

I ran `python3 -B -m unittest evals.test_execution evals.test_first_pass -v`. All 21 tests passed. Removing a grade, duplicating a field, or changing sealed evidence blocked scoring. Reordering records preserved the score.

I also ran `seal` and `decide` on synthetic evidence. The scorer returned 0 for adoption, 1 for a new behavior failure, and 2 after I changed the first diff. These results test the scorer. The [trial guide](../../../../evals/suites/first-pass.md) explains what the operator must verify independently.

Stop after Grade a submission and wait for confirmation.
