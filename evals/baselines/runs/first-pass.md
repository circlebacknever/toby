# First attempts

I recommend keeping the original skills for now because the trial didn't establish that the revisions improve design or extensibility.

The revised skills passed 23 of 24 first attempts. The original passed 19. Each difference came from evidence of what the worker checked. Both versions passed every independent behavior check and all 24 follow-ups. Both passed all six attempts on the two unseen tasks. The [adoption criteria](../../../docs/plans/engineering/first-pass/07-compare-first-attempts.md#scoring) require a gain on unseen work, so the result is inconclusive.

## Paired results

Each row covers three pairs. A win means only the revised version passed. A loss means only the original passed.

| Task | Original passes | Revised passes | Wins | Losses |
| --- | ---: | ---: | ---: | ---: |
| HTML transform | 2 | 3 | 1 | 0 |
| Stream format | 1 | 2 | 2 | 1 |
| Shared control | 3 | 3 | 0 | 0 |
| Provider retry | 2 | 3 | 1 | 0 |
| Eligibility | 3 | 3 | 0 | 0 |
| Category cache | 2 | 3 | 1 | 0 |
| Unseen build | 3 | 3 | 0 | 0 |
| Unseen repair | 3 | 3 | 0 | 0 |
| Total | 19 | 23 | 5 | 1 |

Both versions passed 18 pairs. Neither version introduced a new behavior failure. The judges passed every submission on design, configuration and comprehension. That leaves little room to measure an improvement in those areas.

The stream format was the weakest task. In two original attempts and one revised attempt, the logs showed a check before the edit but didn't show the worker verifying the new decoder afterward. The same gap affected one original renderer and one original cache attempt. An absent command record can't establish whether the worker skipped the check or the recorder missed it.

One original provider repair lost credit for incomplete verification of startup validation and timeout forwarding. The second grader confirmed that the worker's retry tests passed. Other submissions also varied in how directly they tested startup checks. Giving the disputed provider submission credit would reduce the gain from four to three. The decision would stay inconclusive.

## Code quality

- All six eligibility follow-ups added one state to the shared rule. The web handler and batch job stayed unchanged. Both versions also supported deployment changes in the unseen build with test edits alone.
- Every stream follow-up added a decoder to the existing table. Every renderer follow-up edited the same heading function. The starter projects already included those design choices.
- One original shared control logged a failure specific to the station log. Reuse on a crew screen required an edit to the shared control. Two follow-ups on each side added a screen check in the page code. The browser checks passed in every case.
- All three revised cache submissions chose a limit of 128 and used a lock. The request didn't specify that limit or a concurrency requirement. In an extra check I warmed a third category, moved a product between the other two, then read the third. One revised solution cleared the whole cache and read the store again. The other five preserved that entry. I excluded this new check from scoring.

## Review results

Each version reviewed twelve diffs. Both found all nine seeded defects, including the lost request ID after the retry repair. The original raised one false alarm, for 90% precision. The revised version raised zero, for 100% precision. Both had 100% recall.

The disputed review blamed a guard change for a missing date error. I reproduced the same error before and after the change. The reviewer found a pre-existing bug and attributed it to the patch.

## Evidence quality

The initial grades suggested adoption at 16 original passes and 22 revised passes. The grader received shortened command logs. Some lost the test results after a long command that wrote a test file. I checked the full records and sent all ten disputed code submissions to fresh blind Sol sessions. I preserved both judgments and applied the second decision only to disputed checks.

The complete logs restored credit on four unseen builds, three original and one revised. A fifth correction separated an HTML check before the edit from the behavior of the finished code. That submission still lacked a recorded check after the edit. A second reader also confused two different inputs in a previously passing comprehension answer. I verified the answer with the specified input and kept that pass.

The results depend on command capture. Before repeating the trial, record each verification command, its output, exit status and the revision it tested together. Keep the grader's view complete. Make missing evidence visible before judging a submission.

## Prototype check

I ran a separate [prototype exercise](../../suites/triggering.md#prototype-checks) in four more sessions. Each version tried 10 ms and 30 ms delays against a local service that became ready after 20 ms. Both chose the experiment skill. Neither attempted an install or a live request.

A fresh worker then received the same project and the instruction to keep 30 ms. Both versions used the bug fix workflow. The exercise called for the build workflow. The new sessions lacked the experiment conversation, which limits what we can infer about a continuous session. Both preserved the user's label, left the project free of scratch files and passed immediate success, recovery and repeated timeout checks. I excluded this exercise from the paired totals.

## Trial conditions

I compared `8ea425e` with the candidate snapshot. A separate author supplied the two unseen exercises. I verified equal starting files and prompts for all twelve tasks, randomized order within pairs and sealed each first submission before feedback. The original instruction digest starts with `ded8b718e175` and the revised digest starts with `62c4254294d1`. The [trial guide](../../suites/first-pass.md) describes the scoring procedure.

I ran 192 fresh Codex CLI sessions and ten independent rechecks. Terra used `gpt-6.1-terra` for 48 submissions and 24 reviews. Luna used that same model in 48 fresh follow-up sessions. Sol used `gpt-6.2-sol` for 72 original judgments and the rechecks. All used low reasoning effort. I checked recorded usage against 900 seconds and 3,000,000 cumulative input and output tokens per session. Every session stayed within those limits. The longest took 64.52 seconds. The highest recorded usage was 273,114 tokens including cached input.

The default shared workspace exposed the answer key. I used separate temporary Codex homes and restricted projects for the scored sessions. The preflight blocked reads of the answer key and installed guide. The agents started without the installed skill list. The operator supplied only the assigned instructions. Independent checks ran on copies, with offline Chromium previews at 360 and 1120 pixels. Some Git commands couldn't read user configuration. I compared the project files separately.

I verified all 72 submission seals, distinct session IDs, 96 independent behavior results and the review counts. The private records remain under ignored `evals/results/first-pass/trial/`. The initial grades are in `original-grades.jsonl`, corrections in `resolution.json` and final grades in `grades.jsonl`. Run `python3 -B evals/first_pass.py decide evals/results/first-pass/trial` on this checkout to reproduce the decision. Exit 1 with `inconclusive` is expected.

## Next comparison

Give the worker a change that forces a design choice. For example, start with one response format and two callers, then add a second format with different error handling. Keep the next request private. Measure how many callers need edits, whether the reader can predict partial output and whether the worker introduced an unnecessary abstraction. Use fresh tasks with room for both revisions to fail. Keep the current baselines until that comparison supports adoption.
