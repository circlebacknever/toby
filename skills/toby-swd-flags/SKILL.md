---
name: toby-swd-flags
description: >-
  Contains Toby's rules for a feature flag's kind, check site, tests, data,
  rollout, and removal. Use it when adding, rolling out, or removing a release
  flag, a kill switch, or an experiment flag. Skip it for a config value that
  isn't a flag, which toby-swd-twelve-factor covers.
---

# Toby SWD Flags

Use a flag when unfinished or risky code needs to ship with its behavior disabled. Decide when to remove the flag before you add it.

## Pick the kind

| Kind | Use it for | Remove it when |
| --- | --- | --- |
| Release | a slice that isn't complete until a later slice ships | the feature is on for everyone |
| Kill switch | a risky path or external dependency you may need to disable during an incident | you retire the path |
| Experiment | comparing two behaviors on production traffic | the team picks the winner |

If there's a plan, record the kind there. Keep the existing server check for which accounts qualify for the feature. A rollout flag limits which of those accounts can use it today.

Test that an ineligible account stays blocked when the flag is on. Remove the rollout check when the release ends.

## Flag system

Read the new flag through the repo's existing flags or config module (`toby-swd-twelve-factor`'s `references/config.md`), and ask before adding a flag provider, module, or dependency.

## Defaults

Describe the behavior the flag controls. Default a release flag to existing behavior. For a kill switch, specify the safe value (`disable_payments=true` rejects new payments).

State what the app does before the first fetch and when the flag service is unreachable. Reuse the last fetched value only if it's safe for the operation.

## One check site

Read the flag once per request and pass the choice to code that acts on it, including jobs, so it stays consistent during the operation. For percentage rollouts and experiments, hash the flag name with a stable ID (`user_id` or `org_id`) so repeat requests see the same behavior.

If the UI also needs the flag, return its value in the API response or accept requests from either version of the UI. If the paths differ by more than a couple of lines, use separate functions and choose once. Never nest flags.

## Tests

1. Run focused tests for both behaviors using the values that select them. Keep coverage for the existing path and check the changed path through its real entry point when the flag affects the workflow.
2. Test the default before the first fetch and the configured outage behavior, including a cached value when it can be used.
3. Ask before running the full suite.

## Data

A read flag chooses which column supplies the value. Write both columns in the same transaction so either choice can see the latest write.

Follow `toby-swd-hardening`'s `references/deploys.md`. Stop processes that write only to the old column, repair missing and mismatched values, and verify that the columns agree before switching reads.

Test a rollback after a fresh write. Keep both columns current while rollback is possible. Before dropping the old column, deploy the removal of the flag and all reads and writes to that column.

## Rollout

List each rollout stage and the metric, threshold and time window for rollback (`toby-swd-observability`). For example, start with staff, then 5% of users, then everyone. Roll back if `checkout.failed` exceeds 1% for 10 minutes.

## Removal

When adding a flag, record its owner, target removal date, and removal condition in the plan and in a comment at the check site. After rollout, remove the flag check and unused code. Deploy that change before deleting the flag from the service.
