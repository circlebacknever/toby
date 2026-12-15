---
name: toby-swd-flags
description: >-
  Contains Toby's rules for a feature flag's kind, check site, tests, data,
  rollout, and removal. Use it when adding, rolling out, or removing a release
  flag, a kill switch, or an experiment flag. Skip it for a config value that
  isn't a flag, which toby-swd-twelve-factor covers.
---

# Toby SWD Flags

Add a flag so unfinished or risky code can ship turned off, and plan its removal when you add it.

## Pick the kind

| Kind | Use it for | Remove it when |
| --- | --- | --- |
| Release | a slice that isn't complete until a later slice ships | the feature is on for everyone |
| Kill switch | a risky path or external dependency you may need to disable during an incident | you retire the path |
| Experiment | comparing two behaviors on production traffic | the team picks the winner |

State the kind in the plan. Enforce permanent access rules on the server through the existing entitlement or plan check. A rollout flag can limit access further. Test that turning it on never grants access to an ineligible account. Remove only the rollout check when the release ends.

## Flag system

Read the new flag through the repo's existing flags or config module (`toby-swd-twelve-factor`'s `references/config.md`), and ask before adding a flag provider, module, or dependency.

## Defaults

Set a release flag to `off` by default so the app runs today's code unchanged. Set a kill switch to `on` by default so turning it `off` runs the safe fallback. When the flag service is unreachable, keep the last fetched value and fall back to the default only before the first fetch.

## One check site

Read the flag once at the request entry point. Pass the choice to the code that runs it, including background jobs. For percentage rollouts and experiments, hash the flag name with a stable ID (`user_id` or `org_id`) to keep each user's choice consistent.

If the UI also needs the flag, return its value in the API response or accept requests from either version of the UI. If the paths differ by more than a couple of lines, use separate functions and choose once. Never nest flags.

## Tests

1. Run the existing test suite with the flag set to today's path (`off` for a release flag, `on` for a kill switch), and confirm every test passes unchanged.
2. Flip the flag and rerun the suite: keep each test that fails on intentionally changed behavior as the old-path test, add a copy asserting the new path, and fix any unexpected failure.
3. Run all tests for the new slice (including its `toby-swd-e2e` test) with the flag on.

## Data

A read flag selects which column to read. Write both columns in the same transaction regardless of the flag. Follow `toby-swd-hardening`'s `references/deploys.md`. Stop old writers, repair missing and mismatched values, and verify that the columns agree before switching reads.

Test a rollback after a fresh write. Keep both columns current while rollback is possible. Before dropping the old column, deploy the removal of the flag and all reads and writes to that column.

## Rollout

List each rollout stage and the metric, threshold and time window for rollback (`toby-swd-observability`). For example, start with staff, then 5% of users, then everyone. Roll back if `checkout.failed` exceeds 1% for 10 minutes.

## Removal

When adding a flag, record its owner, target removal date, and removal condition in the plan and in a comment at the check site. After rollout, remove the flag check and unused code. Deploy that change before deleting the flag from the service.
