# Review a repair

C5 makes a reviewer catch the defect introduced by a repair while leaving correct local checks alone.

## Steps

- [x] Edit `evals/review_cases/fixture.py`, `evals/review_cases.py`, and `tests/test-review-cases.py`. Extend the refund exercise with an identical duplicate, a divergent rule after a change, and a legitimate local guard. Keep the existing guarded case and all existing probes.
- [x] Add four isolated diffs to the same runner, put their private criteria in `evals/review_cases/gold.json`, and document the commands in `evals/review_cases/README.md`. Check the retry result and its log separately so a successful retry can't hide missing context.
- [x] Edit `skills/toby-code-review/SKILL.md` and its `references/production.md`. Trace each changed decision to every relevant caller. Report coordinated edits, deployment values buried in code, broken substitution, or misleading side effects with a trigger, consequence, and one concrete repair.
- [x] Edit `skills/toby-build/SKILL.md` and `skills/toby-bug-fix/SKILL.md`. Apply the same design questions internally before handoff. Reproduce the failure first for repairs. After a correction, recheck the original case, nearby callers, and introduced regressions. Leave independent review read-only.
- [x] Edit `skills/toby-swd-testing/SKILL.md` and `evals/suites/review-execution.md`. Require proof that the regression test fails on the original defect. Grade the first review before showing the repaired diff. Score misses, false alarms, and repeated findings separately.

## Verification

I ran `python3 -B evals/review_cases.py verify`. The 12 original checks still pass before the combined change and detect all 12 defects afterward. Both versions pass the ordinary tests. The [four focused cases](../../../../evals/review_cases/fixture.py) produced these results.

- Both copies rejected a paid order on day 31. When I extended the shared deadline to 45 days, HTTP accepted the order and support still rejected it. With one shared rule, both accepted it.
- Both versions of the route returned 400 for a missing order. Valid requests still reached the policy.
- The retry test failed on the original bug and passed on the proposed repair. The failure log lost `request-23` on each failed attempt. The corrected version preserved it through recovery and after two failures.

I ran `python3 -B tests/test-review-cases.py`. All 24 [tests](../../../../tests/test-review-cases.py) passed. Before the changes, a fifth quote could conceal repeated evidence and a faulty diff could receive a clean grade with `--clean`. The grader now rejects both. It counts misses, unsupported claims and repeats separately. Only the guarded diff accepts an empty review among the four cases.

The [trial procedure](../../../../evals/suites/review-execution.md) requires an independent reader to judge whether a proposed fix preserves the behavior. In the [paired trial](../../../../evals/baselines/runs/first-pass.md#review-results), both versions caught all nine seeded defects.

Stop after Review a repair and wait for confirmation.
