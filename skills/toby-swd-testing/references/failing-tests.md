# Failing and flaky tests

Open this file before you edit, skip, or delete a failing or intermittent test.

## Classify the failure

Classify a failing test using these cases before changing it:

1. **The behavior is still valid, and production broke it.** Fix the production code.
2. **The behavior changed on purpose.** Update the test to describe the new behavior.
3. **The behavior is obsolete.** Ask before removing the test. State why in the commit message if creating a commit.
4. **The test checks internal details or unrelated fields.** Rewrite the test to check the public behavior through the module's interface.
5. **The setup or assertion is faulty.** Repair it so the test detects the same product failure and passes when the product behaves correctly.

Read any test you can't classify until you understand what it checks. Ask before deleting or weakening a test. If approved, report its name, the behavior it checked, why it is obsolete, and what replaces it. If a failing test was already deleted, inspect the previous version and classify the failure before proposing a repair.

## Flaky tests

A flaky test passes and fails on the same code. Find the cause before editing it. Check async waits first, then concurrency, then test-order dependencies. Replace fixed sleeps with a wait on an observable event or condition, and check the production code for a race.
