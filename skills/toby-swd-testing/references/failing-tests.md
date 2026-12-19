# Failing and flaky tests

Find out why a test fails before you edit, skip, or delete it. The failure may point to production code, a test that needs to change, or setup that can't exercise the behavior.

## Classify the failure

Compare what the test checks with the behavior callers should get.

1. **The behavior is still valid, and production broke it.** Fix the production code.
2. **The behavior changed on purpose.** Update the test to describe the new behavior.
3. **The behavior is obsolete.** Ask before removing the test. State why in the commit message if creating a commit.
4. **The test checks internal details or unrelated fields.** Rewrite the test to check the public behavior through the module's interface.
5. **The setup or assertion is faulty.** Repair it so the test detects the same product failure and passes when the product behaves correctly.

Read any test you can't classify until you understand what it checks.

Ask before deleting or weakening a test. If approved, report its name, the behavior it checked, why it is obsolete, and what replaces it. If a failing test was already deleted, inspect the previous version and classify the failure before proposing a repair.

## Flaky tests

A flaky test passes and fails on the same code. Find the cause before editing it.

Check first whether the assertion runs before async work finishes. Then check concurrency and whether an earlier test leaves data behind. Replace fixed sleeps with a wait for an observable result, and check the production code for a race.
