#!/usr/bin/env python3
"""Each check added in Group 6 fires on a broken input and stays quiet on a good one.

A check nobody proved can fail is a check that passes because it never runs.
Run: python3 tests/test-validator-checks.py
"""
from __future__ import annotations

import contextlib
import importlib.util
import io
import json
import shutil
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

REPO_ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("v", REPO_ROOT / "scripts" / "validate-skills.py")
v = importlib.util.module_from_spec(spec)
spec.loader.exec_module(v)

failures: list[str] = []


def check(name: str, condition: bool, detail: str = "") -> None:
    if condition:
        print(f"ok   {name}")
    else:
        print(f"FAIL {name} {detail}")
        failures.append(name)


# --- buried lead -------------------------------------------------------------
BURIED = (
    "Module boundaries are one of the most consequential decisions in any system, "
    "and the cost of getting them wrong compounds over years of maintenance work."
)
LEADING = "State the one piece of knowledge each module owns before you split anything at all."
SHORT = "Four kinds, each with its own home."
CONDITIONAL = "Before calling a boundary decision done, run this list against the diff you wrote."
MODAL = "An assertion should fail when the behavior under test changes and never otherwise."

check("buried lead fires on a thesis opener", not v.leads_with_rule(BURIED))
check("buried lead passes an imperative opener", v.leads_with_rule(LEADING))
check("buried lead passes a short opener", v.leads_with_rule(SHORT))
check("buried lead passes a leading condition", v.leads_with_rule(CONDITIONAL))
check("buried lead passes a modal rule", v.leads_with_rule(MODAL))

# --- anti-trigger ------------------------------------------------------------
check("skip clause found", bool(v.SKIP_CLAUSE_RE.search("Use it for X. Skip it for Y.")))
check("skip clause absent", not v.SKIP_CLAUSE_RE.search("Use this skill when a task adds a function."))
# An invoke-only skill writes its anti-trigger the other way round, and reading
# only "skip it" reported the three strictest descriptions as having none.
check("invoke-only anti-trigger found",
      bool(v.SKIP_CLAUSE_RE.search("Trigger only when the creator invokes this skill by name.")))
check("do-not-trigger anti-trigger found",
      bool(v.SKIP_CLAUSE_RE.search("Do not trigger on general requests to make a game.")))

# --- token budget ------------------------------------------------------------
check("body ceiling is under every real body",
      max(v.tokens(v.body_of((d / "SKILL.md").read_text())) for d in v.skill_dirs()) <= v.BODY_TOKEN_CEILING)
check("token estimate counts characters", v.tokens("x" * 400) == 100)

# --- co-load budget ----------------------------------------------------------
sizes = {d.name: v.tokens(v.body_of((d / "SKILL.md").read_text())) for d in v.skill_dirs()}
for group, members in v.ROUTING_GROUPS.items():
    total = sum(sizes.get(m, 0) for m in members)
    check(f"co-load group {group} under ceiling", total <= v.COLOAD_TOKEN_CEILING, f"({total})")

# --- reference reachability --------------------------------------------------
errors: list[str] = []
warnings: list[str] = []
v.check_reference_reachability(errors, warnings)
check("no reference points at a missing file", not errors, str(errors[:2]))

citation = "Read `references/does-not-exist.md` for the worked cases."
check("prefixed citation is read", bool(v.REFERENCE_RE.search(citation)))

# toby-game cited a bare `visual-identity.md`, the file was deleted with the rest
# of the skill and left out of the rebuild, and this check read neither the
# citation nor the gap for three releases.
check("bare citation is read", bool(v.BARE_REFERENCE_RE.search("- `visual-identity.md` — the look")))
check("bare citation resolves the name",
      v.BARE_REFERENCE_RE.search("- `visual-identity.md` — the look").group(1) == "visual-identity.md")
check("a repo filename is not a reference", "AGENTS.md" in v.NOT_A_REFERENCE and "SKILL.md" in v.NOT_A_REFERENCE)
check("nested reference paths still parse",
      v.REFERENCE_RE.search("`references/examples/chat.md`").group(1) == "examples/chat.md")
check("every toby-game reference exists",
      all((REPO_ROOT / "skills" / "toby-game" / "references" / f"{n}.md").exists()
          for n in ["architecture", "gameplay", "comedy-and-narrative", "visual-identity",
                    "cross-device", "calibration-and-testing"]))

# --- cross-skill collision ---------------------------------------------------
collisions: list[str] = []
v.check_cross_skill_collisions(collisions)
check("collision check runs", isinstance(collisions, list))
print(f"     ({len(collisions)} cross-skill sentence collisions today)")

# --- install drift -----------------------------------------------------------
drift: list[str] = []
v.check_install_drift(drift)
check("install drift check runs without touching disk", isinstance(drift, list))
print(f"     ({len(drift)} install target(s) differ from the repo)")

# --- figurative frames ------------------------------------------------------
figurative: list[str] = []
v.check_figurative_frames(figurative)
check("no figurative frame in the repo", not figurative, str(figurative[:2]))
# The line that prompted this check. A sentence cannot wear a hat.
check("a hat is caught",
      any(p.search("A five-bullet list is five sentences wearing a hat.") for _, p in v.FIGURATIVE_RE))
check("a disguise is caught",
      any(p.search("a shallow pass-through in disguise") for _, p in v.FIGURATIVE_RE))
check("ordinary prose is not caught",
      not any(p.search("The migration drops the column and rebuilds the index.") for _, p in v.FIGURATIVE_RE))
# A dead metaphor in the dictionary stays, per the guide's terms-of-art rule.
check("moving parts is left alone", "moving parts" not in v.FIGURATIVE_FRAMES)

# --- output style -----------------------------------------------------------
style_errors: list[str] = []
v.check_output_style(style_errors)
check("output style is in sync", not style_errors, str(style_errors[:2]))
style_text = v.OUTPUT_STYLE.read_text()
check("output style keeps the coding instructions", "keep-coding-instructions: true" in style_text)
check("output style contains every writing section",
      all(f"## {name}" in style_text for name in v.OUTPUT_STYLE_SECTIONS))
check("output style leaves out skill routing", "## Skill Routing" not in style_text)
check("output style leaves out environment safety", "## Environment Safety" not in style_text)

# --- coined terms -----------------------------------------------------------
coined: list[str] = []
v.check_coined_terms(coined)
check("no coined term in the repo", not coined, str(coined[:2]))
check("a coined term is caught",
      any(p.search("Teaching prose is a first-read surface.") for _, p in v.COINED_RE))
check("an ordinary word is not caught",
      not any(p.search("The migration drops the column.") for _, p in v.COINED_RE))
# `primitive` was tried and removed: real term in graphics and in programming.
check("primitive is not treated as coined", "primitive" not in v.COINED_TERMS)

# --- description backticks ---------------------------------------------------
check("split skill name caught", bool(v.SPLIT_BACKTICK_RE.search("which `toby-swd- clarity` owns")))
check("intact skill name passes", not v.SPLIT_BACKTICK_RE.search("which `toby-swd-clarity` owns"))
backtick_errors: list[str] = []
v.check_description_backticks(backtick_errors)
check("no description names a wrapped skill", not backtick_errors, str(backtick_errors[:2]))

# --- prose paths reach repo-root markdown ------------------------------------
paths = {p.name for p in v.prose_paths()}
check("repo-root markdown is scanned", "README.md" in paths)
check("generated AGENTS.md is not scanned twice", "AGENTS.md" not in paths)

runner_spec = importlib.util.spec_from_file_location(
    "runner", REPO_ROOT / "evals/run.py"
)
runner = importlib.util.module_from_spec(runner_spec)
runner_spec.loader.exec_module(runner)
probe = runner.load("probe", REPO_ROOT / "scripts/trigger-probe.py")

with tempfile.TemporaryDirectory() as directory:
    skills = Path(directory) / "skills"
    for name in v.INVOKE_ONLY_SKILLS:
        shutil.copytree(REPO_ROOT / "skills" / name, skills / name)
    game = skills / "toby-game"
    policy = game / "agents/openai.yaml"
    original = policy.read_text()
    for module, command in ((v, "validator"), (runner.validate, "gates")):
        for implicit in (False, True):
            policy.write_text(
                original.replace(
                    "allow_implicit_invocation: false",
                    f"allow_implicit_invocation: {str(implicit).lower()}",
                )
            )
            output = io.StringIO()
            baseline = json.loads(runner.GATES_FILE.read_text())
            with (
                patch.object(module, "REPO_ROOT", Path(directory)),
                patch.object(module, "skill_dirs", return_value=[game]),
                patch.object(sys, "argv", ["validate-skills.py"]),
                patch.object(runner, "snapshot", return_value=baseline),
                patch.object(runner, "run_script"),
                contextlib.redirect_stdout(output),
                contextlib.redirect_stderr(output),
                contextlib.ExitStack() as stack,
            ):
                for name in vars(module):
                    if name.startswith("check_") and name not in {
                        "check_invoke_only",
                        "check_required",
                    }:
                        stack.enter_context(patch.object(module, name))
                status = v.main() if command == "validator" else runner.gates(False)
            check(
                f"{command} checks game policy with implicit invocation={implicit}",
                status == int(implicit)
                and ("toby-game" in output.getvalue()) == implicit,
            )

names = {d.name for d in v.skill_dirs()}
check(
    "all 31 skills have a description",
    len(names) == 31
    and all(
        v.description_text((d / "SKILL.md").read_text()).strip() for d in v.skill_dirs()
    ),
)
cases = runner.expected_sets()
check(
    "the suite includes every original scenario",
    set(cases) == {f"P{i}" for i in range(1, 26)} | {f"N{i}" for i in range(1, 8)},
)
check(
    "all directives refer to installed names",
    all(group <= names for row in cases.values() for group in row.values()),
)
boundaries = (REPO_ROOT / "evals/boundaries.md").read_text()
check(
    "the boundary table covers every skill once",
    all(boundaries.count(f"| `{name}` |") == 1 for name in names),
)
check(
    "the probe covers the supported tools",
    set(probe.HOSTS) == {"Claude Code", "Codex", "Copilot"},
)
for host in probe.HOSTS:
    listed = set(probe.listing(host))
    optional = set(v.INVOKE_ONLY_SKILLS)
    check(
        f"{host} lists the expected descriptions",
        listed == names - optional,
    )
    missing = {
        key for key, row in cases.items() if not row.get("Required", set()) <= listed
    }
    check(f"{host} lists required skills for every scenario", not missing, str(missing))
    check(
        f"{host} limits automatic selection",
        set(probe.eligible(host)) == names - optional,
    )
    check(
        f"{host} accepts explicit commands for all skills",
        all(probe.eligible(host, name) == [name] for name in names),
    )

experiment = (REPO_ROOT / "skills/toby-swd-experiment/SKILL.md").read_text()
environment = (REPO_ROOT / "skills/toby-swd-environment/SKILL.md").read_text()
check(
    "the experiment checks permissions before the first edit",
    "`toby-swd-environment`" in v.body_of(experiment).split("## Loop")[0],
)
check(
    "a prototype needs approval for a new package and a live call",
    "ask before installing" in environment.lower()
    and "ask before contacting" in environment.lower(),
)
check(
    "the chosen behavior goes through the build checks",
    "`toby-build`" in experiment.split("## Finish")[-1],
)

print()
if failures:
    print(f"{len(failures)} check(s) failed.", file=sys.stderr)
    raise SystemExit(1)
print("All validator-check fixtures passed.")
