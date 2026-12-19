---
name: toby-swd-experiment
description: >-
  Runs a short, reversible discovery loop while the user is still choosing the
  behavior. Use it when the user says spike, prototype, proof of concept,
  throwaway, try a few values, compare options, tweak settings, or let me test.
  Use it whenever the request says throwaway, even when it also names retries,
  timeouts, or tests. Skip it for work the user intends to keep, which
  toby-build covers. Skip it for starting or stopping a server alone, which
  toby-swd-environment covers.
---

# Toby SWD Experiment

Use an experiment to answer a question the code alone can't settle.

Open `toby-swd-environment` before the first command or edit. Check for the user's changes and decide how to undo yours. Use installed tools and sample data. For physical devices, paid services or external systems, try a local substitute first. Ask before using the real system.

## Loop

1. Inspect the current behavior. Pick the smallest safe change.
2. State which values or behaviors you'll try and how you'll compare them. Change one parameter or branch per trial, or use a scratch script.
3. For each trial, say what changed and what the user should observe. Use the same inputs so you can tell whether the candidate caused a difference.
4. Run the smallest check that shows what happened and record the result. If measurement can settle the question, run every agreed comparison.
5. If the choice depends on the user's judgment, tell them what to look for and wait for their feedback. If the user is judging animation timing, show one candidate and pause.

## Scratch code

Use a local script, a debug panel for development or a labeled block in a nearby file. Keep temporary state separate from production data. Leave the user's settings alone. Prefix scratch files and identifiers with `experiment`, `poc`, `spike`, `scratch`, `debug` or `temp` so you can find them later.

## Finish

When the user chooses a result to keep, open `toby-build`. Use the observed result as the first acceptance criterion. Check the design, callers and failure paths before you move the behavior into the project. Write tests for the chosen behavior when the repo has a test harness. Report any check you couldn't run.

Record the inputs, random seeds and library versions. Restore temporary settings and preserve the user's edits. Remove your scratch code, debug routes, temporary files and notes. Search the diff for the prefixes above.

## Red flags

Report any scratch code left in production, trials that changed multiple variables at once or permanent tests for an option the user hasn't chosen. Say if you requested feedback before explaining what to look for.
