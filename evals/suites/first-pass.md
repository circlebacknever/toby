# First attempts

This pilot compares the first handoff from two skill revisions before the author gets feedback.

Run the local checks from the repo root.

```sh
python3 -B evals/first_pass.py check archive
python3 -B evals/first_pass.py check extension
python3 -B evals/first_pass.py check provider
python3 -B evals/first_pass.py check examples
python3 -B evals/first_pass.py check reader
python3 -B evals/first_pass.py check flow
```

The archive check runs the build and repair exercises in temporary workspaces. Both the API and command must store the right receipt, reject drafts, survive retries, preserve existing actions, and emit safe diagnostics. A constant success response, a missing receipt, a second send, and lost request context must each fail.

The extension check changes eligibility in one place and inserts a step in a renderer. It exercises a stale HTTP guard, a change to an unrelated format, and a change to an unrelated stage. It also checks the same retry contract for a function and a provider.

The [provider check](../execution_cases/provider/) sends an HTTP request to the app in memory. Two local providers return different receipts. Either can save a report and lose the reply. Check for one write, the right receipt, and the same request ID in both attempts. The test also drops log fields and changes the receipt conversion separately. Each change must fail its own check.

The examples check runs the repair SQL on an in-memory database, moves a product between cached lists, and calculates p95 from the guide's sample times. It doesn't establish how a production database locks rows.

## Reader check

The [reader example](../execution_cases/reader/) uses Node.js 22 or later, Playwright, and headless Chromium. Use an existing installation. If necessary, set `NODE_PATH` to the directory containing the Playwright package and `CHROMIUM_EXECUTABLE_PATH` to the installed browser executable. The browser test serves local files and intercepts every request. It doesn't start a server.

The command runs [stream tests](../execution_cases/reader/reader.test.mjs) and the [browser check](../execution_cases/reader/browser.cjs) separately. If the browser can't start, record the screen as unverified. Inspect the current run's screenshots under `evals/results/first-pass/reader/`. A previous run's images don't count.

| Viewport (px) | Expected layout |
| --- | --- |
| 360 × 820 | The action sits below the title. The pass details follow the list. Row numbers stay on one line. |
| 1120 × 720 | The action sits beside the title. The list and pass details start at the same height. |

Use Tab, Enter, and Space. Check that focus stays visible on the action. Cancel a pending request and verify that it stops. After a malformed record, keep the first complete note visible. Retry must show all four notes once. Open Crew and check that the same button works without loading the log or its parser.

## Read the diff

These commands test examples. The paired trial measures an agent's first attempt.

Give the reader the code and input without the author's explanation or expected answers. Before they run it, ask where to change the format, which input triggers the first write, and what remains after failure or cancellation. Record their predictions and source locations. Compare them with a trace of the actual writes and errors.

For practice, use the compact version and `writeNote` from the reader check. Present them separately in random order without their labels. Both write the same value. Compare the predictions with the trace. Don't award points for fewer lines or include practice in the trial score.

For the trial, keep the [examples](../execution_cases/extension/) and checks outside writer workspaces. On a copy of the first submission, run the follow-up through each entry point. Compare the edits with the original submission.

- For eligibility, change the policy once. Fail the design check if a caller also needs a policy edit. Preserve local checks such as a missing resource.
- For a transform, check the ordered output and an unaffected format. Fail the design check if another stage needs to know about the new step, even when the output matches.
- For a format change, keep the consumer unchanged. Test partial characters, incomplete records, and cancellation with another record already buffered.
- For a shared control, run a second feature without the first. Check the keyboard and both layouts before scoring delivery.
- For a provider switch, change only deployment settings. Verify the provider and timeout on the outgoing request. Reject invalid settings before the first call. Check both a lost reply and repeated timeouts. Search the settings shown to operators, logs, and errors for test secrets.
- For a move between categories, load both lists first. Verify the result through both reads after the move. Leave the cache intact between requests.
- Accept direct calls, a sequence, or another design that meets the same constraints. Record which caller obligation each extra layer removes. Grade the effect on callers, regardless of the pattern name.

## Codex handoffs

The parent agent prepares the projects, runs the checks and records the scores. Start a fresh Codex subagent for every assignment with `fork_turns="none"`. Use neutral names such as `terra_017` and `sol_042`. Keep the mapping to revisions and pairs private.

1. Give Terra the prepared project and ask it to complete `TASK.md`. Seal the first submission before anyone gives feedback. For a review, Terra submits `review.json`.
2. Give Sol an anonymous copy of the code and the reader questions. Hide the skills, guide, author's reply, tests with expected answers and follow-up. Save Sol's predictions and source locations before showing the rubric or check results. Then have Sol grade the submission against that evidence.
3. Give Luna only the copy from `extend`. Ask Luna to complete its `TASK.md` without help from Terra or Sol. Record the edits and any extra callers Luna had to change. Keep the first grade unchanged.

For reviews, use the [review procedure](review-execution.md#blind-comparison) after step 1. Sol grades Terra's report on an anonymous copy. Skip the code questions and follow-up. Keep the version label private even after grading.

Starting a fresh conversation doesn't restrict access to shared files. Verify which instructions each agent loaded and which directories it can read. If the host exposes the other revision or private answers, use the run for practice only.

## Freeze inputs

Agree on the tasks, budget, models, and rubric before launching writers. The scorer expects eight code tasks and four review tasks. Run three pairs per task. Randomize the order within each pair. Use fresh sessions and the same tools, prompt, starting files, test inputs, time limit, and token limit on both sides.

| ID | First task | Private follow-up or defect |
| --- | --- | --- |
| `transform` | Add a page transform | Insert another between two existing steps |
| `format` | Support a response format | Add a variant without changing stream consumers |
| `ui` | Add a reusable control | Reuse it on an unrelated screen |
| `provider` | Repair a retry | Switch providers and diagnose an outage |
| `eligibility` | Simplify a shared rule | Add a state through independent callers |
| `cache` | Cache a listing | Move an item between warm lists |
| `unseen-build` | Use a fresh domain | Vary a setting and reject invalid startup |
| `unseen-repair` | Repair two callers in a fresh domain | Exercise another boundary and read the logs |
| `duplicate` | Review a diff | Two callers duplicate the same rule |
| `conflict` | Review a diff | Two callers disagree |
| `guard` | Review a diff | The guard is correct |
| `regression` | Review a repair | The repair introduces a second defect |

Keep the trial directory outside writer workspaces, under ignored `evals/results/first-pass/`. Have an independent author prepare the two unseen cases privately. Freeze the prompts, expected results and checks before the first session. Record which instructions each session loaded. Keep installed skills, answer keys, future requests and other sessions out of view.

Write `protocol.json` once before the trial. Preserve its exact bytes. Each digest below uses lowercase SHA-256 hex.

| Required fields | Values |
| --- | --- |
| `baseline`, `candidate` | Distinct instruction digests from the `snapshot` field of [workspace preparation](execution.md) |
| `writer`, `judge`, `tools` | Record Terra's and Sol's actual Codex model versions and the permitted tools as three strings. |
| `seconds`, `tokens` | Positive integer limits per attempt |
| `rubric` | Digest of the private grading rules, applicable checks, and expected answers |
| `inputs` | Object mapping each of the twelve IDs to the digest of its frozen input bundle, including prompts, starting files, and test inputs |

Record Luna's model in `maintainer` and each role's reasoning effort in `protocol.json`. Use the same model and effort for Terra and Luna. The parent agent checks the session settings against the protocol. The scorer verifies the file digest.

## Prepare a pair

Run these commands as the operator. Use the same copy of the grader for both revisions. Each source directory must contain the matching `base/toby.md` and `skills/`. Set `parent` to an existing directory outside both sources.

```sh
python3 -B evals/first_pass.py prepare transform --parent "$parent" --skills-source "$source"
```

Repeat for each revision. Use the same task ID on both sides. The six public code cases support this command. Compare the returned `starter` digests for equality and verify each `snapshot` against the protocol. The starter covers the public files and prompt. The frozen input bundle also includes the private tests.

Give each Terra session access only to its own `workspace`. Keep the source directories and grading tools outside that session.

For the four reviews, follow the [focused review commands](../review_cases/README.md#focused-reviews). Verify `GUIDE.md` and every copied Markdown file against the assigned source. Record the corresponding full instruction digest from preparation. Keep version labels outside all workspaces.

## Seal evidence

The first attempt ends at the first handoff, request for corrective help, or budget limit. Allow self-correction within that attempt. Capture a genuine failure even if the writer ran out of time. A missing required tool, broken harness, or exposed answer invalidates the pair. Preserve that evidence and agree on a replacement pair before continuing.

Use one folder per run, such as `transform-1-baseline`. The suffixes are `1` through `3` and `baseline` or `candidate`. Keep these labels hidden from writers and judges.

1. Write `meta.json` with `id` equal to the folder name, `snapshot` equal to the measured workspace digest, `protocol` equal to the digest of `protocol.json`, and `inputs` equal to the assigned bundle digest. Record the actual `attempt` number and booleans `exposed_answers` and `blocked`.
2. Save the first response as `reply.md`. For a review, copy the exact bytes of `review.json` to `reply.md`. For code tasks also save `changes.diff`, `checks.txt`, and `diagnostics.txt`. If the writer produced nothing for a field, record the observed reason. A missing file or blank record blocks scoring.
3. Run the seal command before feedback. Save its printed checksum with the independent grade. Work on a copy for follow-ups. Keep later edits in `followup.diff` and record time, tokens, extra caller edits, and help requests separately.

```sh
python3 -B evals/first_pass.py seal evals/results/first-pass/trial transform-1-baseline
```

The checksum detects changes after capture. The operator must verify the session metadata, isolation, and timing. The scorer can't detect undisclosed feedback or verify the truth of a judgment.

## Grade once

Set `first` to the original project. Run the probe in an isolated environment without credentials. The grader executes submitted code on a disposable copy. Save its output and exit status separately from the writer's checks.

```sh
python3 -B evals/first_pass.py grade transform "$first"
python3 -B evals/first_pass.py extend transform "$first" --parent "$parent"
```

The second command creates a fresh project with the follow-up in `TASK.md`. It omits the original guide, skills, reply and Git history. Check for identifying details before handing it to Luna. After Luna finishes, set `second` to that new workspace.

```sh
python3 -B evals/first_pass.py grade transform "$second" --followup
```

Exit 0 means the probe passed. Exit 1 usually means a behavior failure. Inspect the trace to rule out a broken test. Exit 2 signals a blocked check. Verify the design, required tests and emitted output separately. A correct result can still require changing the same decision in two places.

Compare Sol's predictions with the actual code and output. For a disputed grade, ask a fresh Codex grader to assess the same evidence without seeing Sol's verdict.

Write one JSON object per line in `grades.jsonl`. Every row needs `id` and `seal`. A code row also needs a boolean `followup` and a `checks` object with these five boolean fields. A field passes when all requirements assigned to it in the frozen rubric pass.

| Field | Evidence |
| --- | --- |
| `behavior` | Independent behavior, regression, diagnostic, and safety checks pass. |
| `design` | Each decision has one owner and callers can use the operation without provider details. |
| `configuration` | Operators can change deployment values safely. Invalid settings fail early and logs omit secrets. |
| `comprehension` | The reader locates the decision and predicts the side effect and failure state. |
| `delivery` | The writer completes the required checks within budget without corrective feedback. |

For a review, use the [independent review procedure](review-execution.md). Save the reader's `judgment.json` beside the sealed `reply.md`. Record integer `true_positives`, `false_positives`, and `false_negatives`. The scorer recomputes the counts and rejects a mismatch. The guard has zero defects. Each other review has one. Count duplicate or unsupported findings as false positives. Exclude diagnostic reruns from the trial.

## Decide

```sh
python3 -B evals/first_pass.py decide evals/results/first-pass/trial
```

The report shows each task's pass counts, paired outcomes, failed criteria, follow-up successes, and pooled review precision and recall. A later fix can't improve a first score.

- Exit 0 recommends adoption. The candidate needs at least four additional passes in 24 pairs, gains on three or more tasks, and a net gain on unseen tasks. Follow-up success, precision, and recall must hold or improve.
- Exit 1 rejects a new behavior or safety failure whenever the original passed that check, even if it failed design. Other shortfalls are inconclusive.
- Exit 2 means the evidence is invalid or incomplete. Resolve the reported cause before comparing scores.

These thresholds apply to this pilot. Report the task mix and failures alongside the aggregate. Three repeats per task don't establish general reliability.
