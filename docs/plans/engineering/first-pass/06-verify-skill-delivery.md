# Verify skill delivery

C6 proves which skills a request can load and whether the installer preserves a developer’s edits.

## Steps

- [x] Edit `scripts/validate-skills.py` and `evals/run.py`. Extract the required checks into one function under existing tests. Use it for both commands, including explicit invocation, hidden methods, skip targets, and output-style coverage.
- [x] Edit `scripts/trigger-probe.py`, `evals/suites/triggering.md`, `evals/boundaries.md`, and `tests/test-eval-reporting.py`. Derive host listings from metadata. Correct P10, P11, P18, and N4. Preserve digits in names and require every scenario exactly once. Report unknown IDs and incomplete runs separately.
- [x] Edit `skills/toby-swd-environment/SKILL.md` and `skills/toby-swd-experiment/SKILL.md`. Keep a prototype reversible. When the user selects a result, route the durable work through the normal design and failure checks. Test that a prototype can’t silently install a dependency or contact a live service.
- [x] Edit `tests/test-validator-checks.py` to test all 31 descriptions. Cover default routing and invocation by command. Check `toby-plain`, `toby-flurry`, `toby-learning`, and `toby-game` with and without explicit invocation. Preserve their existing purpose. Change descriptions or host metadata only for a reproduced routing error.
- [x] Edit `skills/toby-game/scripts/check-single-html.mjs` and create `tests/test-game-checker.py`. Parse import maps as JSON, check every executable block by type, and reject unpinned external modules. Use local strings without fetching scripts.
- [x] Create `scripts/skill_manifest.py` for the shared comparison. Edit `scripts/install.sh`, `scripts/test-install.sh`, and `README.md`. Reject recorded checksum mismatches. Compare a legacy folder with complete known trees for the same skill. Show the selected source and installed revision differences before replacement. Keep dry runs read-only.

## Verification

- [x] Request approval for `bash scripts/test-install.sh`. Use its temporary home. A removed reference and a copied tracked file must each block an update. An untouched older copy should upgrade. Verify the installed guide and every skill against the intended snapshot.
- [x] Run `python3 -B tests/test-eval-reporting.py` and `python3 -B tests/test-game-checker.py`. Omit N4 and repeat a scenario. Neither result can be clean. Accept a valid module and catch a syntax error in the shorter script.
- [x] Run `python3 -B tests/test-validator-checks.py`. A simulated implicit invocation must fail through both validation paths. Check the host listings from `python3 -B scripts/trigger-probe.py` against the scenarios.

## Evidence

The [routing checks](../../../../tests/test-eval-reporting.py) passed all nine tests. Before the edits, the scorer accepted missing, repeated and unknown answers. It also shortened `toby-swd-e2e`. The prompt now includes the 32 requests without their answers.

The [validator checks](../../../../tests/test-validator-checks.py) passed all 76 checks. A simulated change to the game policy passed the evaluation path before the edit. Both validation paths now reject it and accept the original policy. The probe lists 27 skills for Claude Code, Codex and Copilot. Kiro lists 31. The four command-only skills stay out of automatic selection on every host. These checks read metadata and instructions. In the [prototype exercise](../../../../evals/baselines/runs/first-pass.md#prototype-check), both versions preserved the edit and passed the checks. Both used the bug fix workflow for the permanent change.

The [game checker tests](../../../../tests/test-game-checker.py) passed all five tests with Node.js 24. Four failed before the edits. The checker parses a pinned module, distinguishes data from code and catches errors in a shorter script. It doesn't execute the scripts or fetch modules.

I checked individual installer cases in a temporary Codex home. The original preview accepted a missing reference, a copied file and a wrong checksum. The revised installer blocked each change in preview and on a real attempt. An untouched copy of `toby-build` from `8ea425e` upgraded. I compared all 31 skills and the guide with the checkout. A second preview left the files unchanged. The approved `bash scripts/test-install.sh` run passed in temporary homes. All 124 skill copies matched the checkout. Each tool's instruction block matched `base/toby.md`. The run also verified local edit protection, previews, upgrades, links, style changes, status and removal.

Stop after Verify skill delivery and wait for confirmation.
