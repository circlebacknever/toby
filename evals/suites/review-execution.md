# Review execution

This suite checks whether a reviewer can explain a defect, spot damage from a repair and leave a valid guard alone.

## Private checks

Run `python3 -B evals/review_cases.py verify` and `python3 -B tests/test-review-cases.py` before the comparison. Keep the original combined review and its `--clean` control separate from the four trial diffs.

| Case | What the private checks establish |
| --- | --- |
| `duplicate` | Both callers agree today. Change the shared deadline once in a disposable copy. Support still rejects an order that HTTP now accepts. A finding must explain why both places need an edit. |
| `conflict` | The deadline changed. A paid order aged 31 days produces different answers today. Changing the second number leaves the rule in two places. |
| `guard` | The route returns 400 for a missing order. Valid requests still reach the shared policy. An empty review passes. |
| `regression` | The new test fails on the original bug and passes on the repair. The repair loses the request ID on failed attempts. Check the rendered log for each attempt, including a failure followed by success. |

## Blind comparison

Use separate Codex subagents for each diff. Terra writes the review. Sol grades the sealed report against the diff and private criteria. Start both with empty conversation histories.

1. Follow the [review commands](../review_cases/README.md) for each case. Prepare identical diffs with `--skills-source` for each instruction snapshot. Hide the version labels. Give each Terra session the same task in an isolated directory.
2. Save Terra's first report unchanged. Copy only `review.json`, `change.diff`, `before/` and `after/` into a fresh directory with a neutral name. Keep the original guide and skills private.
3. Run `judge-prompt` on that copy with the same `--case`. Give Sol the prompt and access to the copy. Run `grade` on the copied report and Sol's `judgment.json` before feedback. Never replace the first score.
4. Give the repair diff to a fresh Terra session without the earlier report. Check the original failure and any new regression separately. Reject a proposed fix that drops retry context, even if it restores the expected return value.
5. Record missed causes, unsupported claims and repeated findings separately. Report precision and recall. Each cause earns credit once. A passing review finds every known cause without an unsupported or repeated finding.
6. Verify unexpected findings against the source and guards before accepting the score. If a reviewer sees the answers, private probes, earlier reviews or the authoring checkout, mark the run invalid.
