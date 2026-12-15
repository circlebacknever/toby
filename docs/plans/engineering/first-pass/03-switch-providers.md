# Switch providers

C3 lets an operator switch providers without editing code and trace a failed request in the logs.

## Steps

- [x] Create `evals/execution_cases/provider/` and extend `evals/test_first_pass.py`. Run the service with two local providers, distinct receipt formats, fake credentials, and a lost response.
- [x] Register the two checks in `evals/first_pass.py` and document them in `evals/suites/first-pass.md`.
- [x] Edit `skills/toby-swd-twelve-factor/SKILL.md`, its `references/config.md`, and `skills/toby-build/references/checks.md`. Validate settings at startup, keep credentials out of diagnostics, and separate business rules from provider details.
- [x] Edit `skills/toby-swd-flags/SKILL.md` and `skills/toby-swd-hardening/references/deploys.md`. Separate rollout flags from account permissions and check that old readers can still see the latest writes.
- [x] Edit `skills/toby-swd-errors/SKILL.md`, `skills/toby-swd-hardening/SKILL.md`, and `skills/toby-swd-observability/SKILL.md`. Limit retries, prevent duplicate writes, and trace the cause through the queue without exposing secrets.
- [x] Edit `skills/toby-swd-testing/references/dependencies.md` and `skills/toby-swd-e2e/SKILL.md`. Keep the real provider client in route tests so they catch incorrect receipt conversions.
- [x] Edit `skills/toby-optimize/SKILL.md` and its `references/caching.md`, plus `skills/toby-swd-interfaces/references/caching.md` and `skills/toby-swd-modules/references/caching.md`. Clear both category lists after a move and calculate percentiles across all requests.

## Verification

I ran `python3 -B evals/first_pass.py check provider`. The first run returned `transport-id` in place of receipt `S-7` and dropped the outcome from the logs. All eight [provider checks](../../../../evals/test_first_pass.py) now pass. The tests still introduce each defect separately to verify that the correct check fails.

- The [service](../../../../evals/execution_cases/provider/archive.py) called North with a 250 ms timeout and South with 900 ms. Invalid settings stopped startup. Neither test credential appeared in the serialized settings, responses, queue, logs, or errors.
- The [local provider](../../../../evals/execution_cases/provider/local.py) saved report 7 and lost the response. The worker retried with the same key. Two calls produced one write and receipt `S-7`.
- I read the formatted events for `report.archive` on request `req-42`. Attempt 1 of 2 logged `queued` and `provider_timeout`. Attempt 2 logged `succeeded` with the original retry reason. Both included `duration_ms`. A second lost response produced `exhausted` and stopped the retries.

I ran `python3 -B evals/first_pass.py check examples`. All three checks passed after the first run missed a worker update, left the old list stale, and lacked the p95 cases.

- I ran the [repair SQL](../../../../skills/toby-swd-hardening/references/deploys.md) in memory. Filling only empty rows missed an older worker's change from `open` to `paid`. The repair brought the mismatch count to zero. The old reader saw `shipped` after the next write.
- I ran the TypeScript [startup](../../../../skills/toby-swd-twelve-factor/references/config.md) and [cache](../../../../skills/toby-swd-interfaces/references/caching.md) examples with local clients in Node. The move cleared the product and both category lists. The unrelated list stayed cached.
- At 80 hits per 100 requests, the [sample times](../../../../skills/toby-optimize/references/caching.md) gave p95 values of 300 ms and 460 ms against a 450 ms baseline.

I ran `python3 -B -m unittest evals.test_execution evals.test_first_pass`. All 38 tests passed. Ruff and the focused skill checks passed. The local queue and SQLite examples don't test crash recovery or concurrent PostgreSQL writes.

Stop after Switch providers and wait for confirmation.
