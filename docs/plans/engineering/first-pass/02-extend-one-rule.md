# Extend one rule

C2 lets a developer add a case without chasing copies of the same decision.

## Steps

- [x] Create `evals/execution_cases/extension/` and extend `evals/test_first_pass.py` for the API, worker, and renderer. Cover shared eligibility, ordered steps, and a local guard.
- [x] Register the check in `evals/first_pass.py` and describe the evidence in `evals/suites/first-pass.md`.
- [x] Edit `skills/toby-swd-strategy/SKILL.md`, `skills/toby-swd-plan/SKILL.md`, and `skills/toby-swd-architecture/SKILL.md`. Trace callers, rule, side effects, and failure before editing. For a stated next change, identify the code that should stay untouched.
- [x] Edit `skills/toby-swd-modules/SKILL.md` and `skills/toby-swd-interfaces/SKILL.md`. Place types with the behavior that defines them. Check whether existing libraries handle parsing, cancellation, and malformed input before writing custom logic. Keep a helper when it hides a real decision.
- [x] Edit `skills/toby-swd-extensibility/SKILL.md` and its references `solid.md` and `replace-the-conditional.md`. Apply SOLID to additions inside existing functions, including switches that have stayed unchanged for a year.
- [x] In the same files, show when to choose an ordered list for transforms, a map for stateless choices, or a narrow interface for distinct dependencies. Test each implementation against the same caller guarantees.
- [x] Edit `skills/toby-swd-campfire/SKILL.md` and `skills/toby-build/SKILL.md`. Consolidate copies that must change together, including affected callers outside the initial diff. Prove the move separately. Keep independent decisions and local guards separate. Run the same check on the finished diff.
- [x] Edit `skills/toby-build/references/examples.md` and `criteria.md` there. Correct the three unsupported quotes and give the search collision one ranking rule. Test name-only, SKU-only, and combined inputs in `evals/test_first_pass.py`.

## Verification

I ran `python3 -B evals/first_pass.py check extension`. All six [extension tests](../../../../evals/test_first_pass.py) passed.

- Before the change, adding `approved` to the policy left the route at 409. The [route and worker](../../../../evals/execution_cases/extension/publishing.py) now publish that state without caller edits. The route still returns 404 for a missing page. I restored the duplicate in memory and saw the assertion fail with `409 != 204`.
- A function and a provider method passed the same timeout and retry checks. Both left the page eligible after a failed send and delivered once on retry.
- The [renderer](../../../../evals/execution_cases/extension/rendering.py) accepted a transform between normalization and escaping. The test caught a change to plain text and a replacement of an existing stage that preserved both outputs.
- The [build examples](../../../../skills/toby-build/references/examples.md) failed four checks at `8ea425e`. Three quotes lacked support and the search criteria disagreed on ranking. The revised examples passed the quote check and five search cases.

I ran `python3 -B -m unittest evals.test_execution evals.test_first_pass`. All 27 tests passed. Ruff and the focused skill checks passed. The [trial](07-compare-first-attempts.md) measures how often agents make these choices on their first attempt.

Stop after Extend one rule and wait for confirmation.
