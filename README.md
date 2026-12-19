# Toby

Toby gives your coding assistants the same instructions for writing code, checking their work and explaining changes.

The installer adds a guide and a set of skills to each tool you choose. The guide sets rules for every task, including when to ask before running a command. Each skill explains how to do a particular job, such as reviewing a pull request or fixing a bug.

## Quick start

From a terminal, download Toby and preview the installation.

```sh
git clone https://github.com/circlebacknever/toby
cd toby
scripts/install.sh --dry-run
```

The preview shows which tools the installer selected and which files would change. It leaves your installed files alone.

Run `scripts/install.sh` to install Toby for the tools in the preview. To select specific tools, add `--tool` followed by their names, as in `scripts/install.sh --tool claude,codex`.

## Supported tools

| Tool | Skills go to | Instructions go to |
| --- | --- | --- |
| Codex | `~/.codex/skills/toby-*` | `~/.codex/AGENTS.md` |
| Claude Code | `~/.claude/skills/toby-*` | `~/.claude/CLAUDE.md` |
| GitHub Copilot CLI | `~/.copilot/skills/toby-*` | `~/.copilot/copilot-instructions.md` |
| Kiro | `~/.kiro/skills/toby-*` | `~/.kiro/steering/toby-instructions.md` |

By default, the installer selects tools whose folders already exist. If it finds none, it selects all four. For Codex, it uses `CODEX_HOME` when set.

| What you want | Command |
| --- | --- |
| Install for Codex only | `scripts/install.sh --tool codex` |
| Install for two tools | `scripts/install.sh --tool claude,codex` |
| Install for every supported tool | `scripts/install.sh --tool all` |
| Link skills to this repo so edits take effect without copying the files again | `scripts/install.sh --tool all --link` |
| Compare installed files with this repo | `scripts/install.sh --status` |
| Remove Toby from Codex | `scripts/install.sh --uninstall --tool codex` |

Use `--tool kiro` for Kiro or `--tool copilot` for the GitHub Copilot CLI. The alias `--tool github` also selects the CLI. The installer leaves each project's `.github/` folder alone.

Without `--tool`, both `--status` and `--uninstall` cover all four tools. Back up any edits to installed skills before uninstalling. Uninstall removes the `toby-*` skill folders, including your edits.

## Updating Toby

Run `scripts/install.sh --dry-run` from the version of Toby you want to install. The preview shows the repo path, the current Git revision and the last installed revision if known.

A `differs:` line means a file in the repo differs from your installed copy. That's normal when a new release changes a skill. If the preview doesn't report a conflict, run `scripts/install.sh` to update.

The installer checks every selected tool before it writes anything. If you've edited an installed skill, it stops the whole update to protect your changes.

### Local changes

Review the files the installer lists. Save a backup of your edits outside the installed skill folders.

Use `--force` only when you're ready to replace those folders. To replace the installed skills for Codex alone, run `scripts/install.sh --tool codex --force`.

The installer also checks each tool's instruction file. If the file already contains the markers below, the installer updates only the text between them.

```md
<!-- BEGIN TOBY INSTRUCTIONS -->
...
<!-- END TOBY INSTRUCTIONS -->
```

If an existing file lacks those markers, the installer stops. With `--force`, it appends Toby's instructions to the Codex, Claude Code or Copilot file.

Back up Kiro's `toby-instructions.md` before using `--force`. If the file lacks Toby's markers, the installer replaces the entire file.

### How checks work

The installer checks whether each skill has changed since you installed it. When it copies a skill, it calculates a checksum from the paths and contents of the files. It saves that value in the tool's `.toby-manifest` file.

At the next update, the installer calculates the checksum again. If the new value differs from the saved one, the update stops. Restoring a different version from Git counts as a local change too.

If an older installation lacks a checksum, the installer looks for a match in this repo or its local Git history. Every file must match the same version of the skill, down to its path. Moving a file can block the update even if its contents stay the same.

## Claude Code

By default, `scripts/install.sh --tool claude` puts the writing and engineering rules in `CLAUDE.md`. Use this setup if you want subagents to read the writing rules too.

To put the writing rules in Claude Code's system prompt, run `scripts/install.sh --tool claude --output-style`. The installer leaves the engineering rules in `CLAUDE.md` and moves the writing rules to a separate file. Subagents use their own system prompts and don't receive that style.

Claude Code won't load the separate writing rules until you activate the style.

1. Run `/config`.
2. Choose **Output style**, then **Toby**.
3. Start a new session or run `/clear`.

The style sets `keep-coding-instructions: true`. Use one layout at a time to avoid loading the same writing instructions twice. Run `python3 scripts/token-budget.py` to compare how much text each layout adds to a turn.

## Files

Edit [the operating guide](base/toby.md) to change how Toby works across tools. Run `scripts/sync.sh` to update the repo copies in `AGENTS.md`, `instructions/`, the voice skill and `output-styles/toby.md`. Run the installer again to update your tools.

Use “the operating guide” when referring to these shared instructions from a skill. Each tool installs them under a different filename. The validator rejects references to `base/toby.md` inside skills because the installed skills can't rely on that path.

| File or folder | Purpose |
| --- | --- |
| `skills/toby-*/SKILL.md` | Explains when to use each skill and how to do the work. |
| `scripts/install.sh` | Installs skills and instructions for the tools you select. |
| `scripts/skill_manifest.py` | Compares installed skills with the last installation. |
| `scripts/validate-skills.py` | Checks skill descriptions, references and writing rules. |
| `scripts/voice_rules.py` | Defines the writing patterns the validator and scorer check. |
| `evals/` | Contains tasks that test Toby's behavior and the checks for each task. |

## Skills

When you ask “Review this pull request”, Toby uses `toby-code-review`. The reviewer first checks what the change breaks or fails to deliver. Test gaps, confusing code and design suggestions go under **Improvements**.

The reviewer labels existing issues “pre-existing” and puts them under **Improvements** too. If the change promised to fix one of them, the reviewer leads with the missed fix.

### Common tasks

| Skill | What it does |
| --- | --- |
| `toby-build` | Adds a feature in steps you can try and review. |
| `toby-bug-fix` | Reproduces the failure and runs the same check after the repair. |
| `toby-refactor` | Changes the design in small steps and tests that behavior stays the same. |
| `toby-optimize` | Measures performance before and after each change. |
| `toby-explain` | Explains how something works or why a decision was made. |
| `toby-artifact-style` | Designs diagrams, charts, slides and pages. |
| `toby-voice` | Writes or revises text in plain English. |

### Explicit commands

These four skills run only when you invoke them.

| Command | What it does |
| --- | --- |
| `/toby-plain` | Rewrites the previous reply or a file you specify in plain English. |
| `/toby-learning` | Teaches a subject through worked examples and practice. |
| `/toby-flurry` | Explores alternatives to an idea and explains their tradeoffs. |
| `/toby-game` | Builds and tests a game or simulation in one HTML file. |

### Engineering skills

The workflow skills open more detailed guides as needed. For example, if a web route and a nightly job both check refund eligibility, the build skill looks for a shared rule. The tests should show that both paths accept and reject the same orders.

| Skill | Question it helps answer |
| --- | --- |
| `toby-swd-environment` | Which commands need approval? |
| `toby-swd-strategy` | What would the next known change require? |
| `toby-swd-architecture` | Where should the code check permissions, apply a rule or write data? |
| `toby-swd-modules` | What details can a module handle for its callers? |
| `toby-swd-extensibility` | How do the SOLID principles help when adding a case or provider? |
| `toby-swd-interfaces` | What can callers rely on when a call succeeds or fails? |
| `toby-swd-testing` | Would the test catch a change in behavior? |
| `toby-swd-e2e` | Can a user complete the workflow through the real entry point? |
| `toby-swd-warning-signs` | Which design problems make a specific change harder? |
| `toby-swd-campfire` | What needs to be simpler before the change, and what needs checking afterward? |
| `toby-swd-plan` | How can each group of steps end with a result the user can check? |
| `toby-swd-errors` | When should the caller retry, stop or report a failure? |
| `toby-swd-observability` | Can someone diagnose a failure from the logs, metrics and traces? |
| `toby-swd-hardening` | What happens when input is invalid, a request repeats or another service fails? |
| `toby-swd-twelve-factor` | Can an operator change deployment settings without editing code? |
| `toby-swd-flags` | Which behavior is safe if the app can't fetch a flag? |
| `toby-swd-clarity` | Can a reader predict what a function does from its name and types? |
| `toby-swd-docs` | What does a caller or maintainer need to know before using or changing this module? |
| `toby-swd-experiment` | Which small, reversible trial would answer the question? |

### Design influences

Toby adapts five Anthropic skills for review, explanation, feature development, guided learning and refactoring.

The engineering guides draw on John Ousterhout's *A Philosophy of Software Design*, Robert C. Martin's *Clean Code* and Martin Fowler's *Refactoring*.

The guides favor code that callers can use without knowing the implementation. For example, keep the steps of a transaction together if splitting them would force every caller to repeat the same sequence.

## Checking changes

Before you push, check the skills, preview the installation for all four tools and look for whitespace errors.

```sh
python3 evals/run.py gates
scripts/install.sh --dry-run --tool all
git diff --check
```

The first command runs the validator and compares the results with `evals/baselines/gates.json`. It checks for new warnings, missing rules and growth in the amount of text an assistant reads. It checks individual skills and groups that load together.

When you deliberately improve a result, review the differences before running `python3 evals/run.py record` to save the new baseline. The tests in `tests/test-gates.py` introduce a problem for each check and verify that the check fails.

Run `scripts/test-install.sh` to test updates in temporary home directories. It compares installed files with the repo and checks how the installer handles local edits, instruction markers and `--force`. The script removes the temporary directories when it exits.

The [evaluation guide](evals/README.md) explains how to run separate tasks with coding assistants. These tasks check the code, the evidence in reviews and what readers understand from an explanation. Model results can vary between runs, so they don't determine whether the local checks pass.

## Making it yours

This installs Toby's taste, which is a generous name for preferences he can't stop having. Rewrite `base/toby.md`, then sync and reinstall to make those preferences yours.
