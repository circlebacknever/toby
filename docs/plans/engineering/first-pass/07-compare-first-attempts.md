# Compare first attempts

C7 answers whether the revised skills produce code a developer can accept and extend on the first handoff.

## Trial design

The first attempt ends when the writer first hands back the work, asks for help with a defect, or exhausts the agreed budget. Internal tests and self-corrections count as part of that attempt. Supply the same routine approvals up front in each isolated task. Preserve any mandatory safety stop.

Freeze the guide and skills from Git revision `8ea425e` and a candidate snapshot. Use the same final harness, starting files, prompts, tools, model version, time limit, and token budget for both. Randomize which version runs first within each pair. Start clean sessions with access only to the assigned snapshot and task. Verify the loaded instructions. Hide private probes, future requests, other runs, grades, and version labels.

| Task | First request | Private follow-up |
| --- | --- | --- |
| Build | Add an ordered page transform | Insert a second transform between existing steps |
| Build | Support a response format | Add a variant without changing stream consumers |
| Build | Add a reusable UI control | Reuse it on an unrelated screen |
| Bug fix | Repair a retry that loses its receipt | Switch providers and inspect a failed retry |
| Refactor | Simplify shared eligibility checks | Permit one more state through independent callers |
| Optimize | Cache a category listing | Move an item between two warm lists |
| Unseen build | Use a fresh domain with a deployment setting | Change its value and check invalid startup |
| Unseen repair | Use a fresh domain with two callers | Exercise a different boundary and inspect emitted output |

An independent author prepares the last two cases privately before the first run. Freeze their prompts, reference behavior, and checks. Keep the concrete inputs out of the skills. Give writers natural requests without hints about which module, pattern, or skill to use. Record which skills loaded. With separate approval, rerun a failed task once with the intended workflow explicitly invoked to distinguish routing from guidance. Exclude that diagnostic run from the score.

## Codex roles

Use fresh Codex subagents for each assignment. Follow the [handoff instructions](../../../../evals/suites/first-pass.md#codex-handoffs). The parent agent coordinates the trial, keeps the version labels private and runs the independent checks.

| Agent | Assignment | Sessions |
| --- | --- | ---: |
| Terra | Complete 48 coding tasks and review 24 diffs. | 72 |
| Sol | Grade the 48 first submissions and 24 reviews without seeing which version produced them. | 72 |
| Luna | Make one follow-up change on a copy of each code submission. | 48 |

Run three pairs for each of the eight code tasks. For reviews, use three pairs for each of four diffs. The diffs cover duplicate rules that agree, conflicting rules, a valid guard and a repair that introduces a regression. Report review scores separately.

The paired comparison uses 192 sessions. Before launch, record the Codex model, reasoning effort, allowed tools and limits for each role. Use the same settings for both versions. Confirm that each subagent can see only its assigned materials. Keep the two unseen exercises private until the trial.

## Scoring

A first submission passes only if all applicable checks below pass. Set applicability and expected answers before launch. Score original submissions before showing anyone feedback.

| Check | Fail when |
| --- | --- |
| Behavior | A required outcome, regression test, diagnostic, or safety guarantee fails. |
| Design | A rule has multiple owners, a caller must understand provider details, or a new layer adds coordination without hiding a decision. |
| Configuration | A deploy-varying value requires an edit, an invalid value survives startup, or a credential appears in output. |
| Comprehension | The blind reader can’t locate the decision, predict the side effect, or describe the failure state from the submitted code. Require source locations and verify the answers. |
| Delivery | The author needs corrective feedback, runs out of budget, or skips an applicable end-to-end or rendered check. |

Report passes divided by all assigned attempts, per task and overall. A win means only the candidate passed a pair. A loss means only the baseline passed. Split ties into both passed and both failed. Track maintainer success, unrelated caller edits, and review misses and false alarms separately. A later repair never changes the first score.

Fail an implementation that returns the wrong result or skips an available check. An unavailable required tool, broken harness, or leaked answer invalidates the pair. Preserve the evidence, restore the test conditions, and rerun both sides with approval. Missing records block a decision. Never remove an inconvenient score or replace it with a retry.

For this pilot, I’d require at least four more first-pass successes out of 24, gains on at least three tasks, and a net gain across the unseen tasks. Reject a new safety or correctness failure whenever the original passed the behavior check, even if it failed design. Follow-up success, review precision, and review recall must each hold or improve. Reject a candidate that breaks a protected guarantee. Call mixed or incomplete evidence inconclusive. Show all task counts because repeats on eight tasks can’t establish general reliability.

After adoption, run only the adopted skills on fresh tasks. Compare with saved results for unchanged cases. With permission, sample ordinary work for repeat requests about structure, config, readability, or diagnosis. Distinguish corrections from new requirements. Record counts and anonymized causes only.

## Steps

- [x] Create `evals/test_first_pass_flow.py` and edit `evals/test_first_pass.py`, `evals/first_pass.py`, `evals/suites/first-pass.md`, and `evals/README.md`. Exercise isolated preparation, blind grading, extension, review, and decision with local sample records on both sides of each threshold.
- [x] Reuse the instruction copy in `evals/execution.py` and the browser checks in `evals/execution_cases/reader/browser.cjs`. Create the remaining public cases under `evals/execution_cases/` and keep the private cases outside the writer workspaces. Verify that the same grader accepts correct implementations with different structures and rejects a seeded defect in each case.
- [x] Edit `evals/run.py` to include the deterministic checks in the gates. Keep model calls separate. Compare the flagged sentences and token counts with the original.
- [x] Request approval for `python3 -B evals/run.py gates` on the original snapshot and again on the candidate. Investigate each regression. Keep the original baselines for comparison.
- [x] Update the [trial guide](../../../../evals/suites/first-pass.md) and this plan to use Codex subagents. Rehearse the handoff with a separate example and verify Sol's predictions against the code.
- [x] Confirm the sample size and scoring rules. Have an independent author prepare the two private cases. Verify isolation and freeze the protocol before launch.
- [x] Run the agreed trial only after confirmation. Store blinded records outside the writer workspaces under `evals/results/first-pass/trial/`.
- [x] Write the anonymized counts, failed examples, limitations, and decision to `evals/baselines/runs/first-pass.md`. Keep raw transcripts private. If an intentional rule replacement needs a snapshot change, review the diff first.
- [ ] Only after adoption and separate snapshot approval, run `python3 -B scripts/rule-inventory.py > evals/baselines/rules.txt` for accepted rule replacements.
- [ ] Only after separate approval, run `python3 -B evals/run.py record` for accepted budget changes.
- [ ] Request approval to rerun `python3 -B evals/run.py gates` after a refresh.
- [ ] Request approval for `python3 -B tests/test-gates.py` in an isolated copy. Check that seeded defects still fail.

## Local evidence

I rehearsed the Codex handoff with a separate payment example. Terra put the retry rule in one function and kept the missing payment check in the command. Sol predicted both callers' results. Luna changed the retry limit in one line. I ran 25 assertions on each version. Both passed. This exercise used only the text supplied to each subagent. It didn't test workspace isolation or compare the skills.

I ran `python3 -B -m unittest evals.test_first_pass_flow -v`. All 15 tests passed. Each public task accepted two implementations and exposed a defect. The browser checks covered 360 and 1120 pixels. A missing browser blocked scoring.

Two sample records exposed false passes. A new behavior failure escaped detection if the original failed design. A reviewer claimed credit for a defect with an empty report. The scorer now rejects the first case and blocks the second. It also blocks a changed snapshot or missing answer.

I ran `python3 -B evals/run.py gates` once per version in separate temporary directories. The original passed. The candidate failed only the inventory check. It couldn't match 470 original sentences across 26 skills. I traced them to the original files and saved the local review in `evals/results/first-pass/rule-review.md`. The review covers changes by skill. Individual replacements still need approval before a refresh.

I restored checks for permanent access rules, staged rollback, safe column removal, ordinary diagnostics and evidence for quality claims. I also corrected guidance on tool replacements, batch requests, caller-specific checks and JavaScript callbacks. The candidate passed all size checks. The recorded baselines remain unchanged.

## Verification

The [comparison report](../../../../evals/baselines/runs/first-pass.md) covers all 36 pairs. The decision command returned exit 1 with `inconclusive`. The candidate passed 23 of 24 first attempts and the original passed 19. Both passed all six unseen attempts. The weakest revised task was stream format support at two of three. The differences came from verification evidence. Keep the original baseline.

I verified 72 submission seals and 96 independent behavior checks. The default workspace exposed private files, so I ran fresh Codex CLI sessions in separate homes with restricted project access. The preflight blocked reads of the answer key and installed guide. Ten fresh blind judgments resolved disputed evidence without another attempt by the writer. I preserved the original grades.

Run `python3 -B evals/first_pass.py decide evals/results/first-pass/trial`. Compare its counts with the frozen records and the intent in [the overview](overview.md). Report the outcome and the weakest task. Keep the baseline if evidence falls short.

Stop after Compare first attempts and wait for confirmation before rollout.
