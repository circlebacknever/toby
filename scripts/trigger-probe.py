#!/usr/bin/env python3
"""Print the skill names and descriptions available for a host or command."""

from __future__ import annotations

import argparse
import importlib.util
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location(
    "validate_skills", REPO_ROOT / "scripts" / "validate-skills.py"
)
validate = importlib.util.module_from_spec(spec)
spec.loader.exec_module(validate)

# Claude Code and Copilot drop a skill with `disable-model-invocation: true`
# from the listing, and Codex drops one with `policy.allow_implicit_invocation:
# false` in `agents/openai.yaml`. Kiro reads neither field, so it lists every
# skill. The trigger eval reads the listing a host would show.
HOSTS = ["Claude Code", "Codex", "Copilot", "Kiro"]


def listing(host: str) -> list[str]:
    return [d.name for d in validate.skill_dirs() if not validate.hidden_on(host, d)]


def eligible(host: str, command: str | None = None) -> list[str]:
    """Apply the guide's command requirement even when the host displays the skill."""
    if command:
        if command not in {d.name for d in validate.skill_dirs()}:
            raise ValueError(f"Unknown command: {command}")
        return [command]
    return [name for name in listing(host) if name not in validate.INVOKE_ONLY_SKILLS]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--host", choices=HOSTS)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--automatic", action="store_true")
    mode.add_argument("--command", choices=[d.name for d in validate.skill_dirs()])
    args = parser.parse_args()
    # Hosts that list the same skills share one section, so a reader sees each
    # distinct listing once.
    groups: dict[tuple[str, ...], list[str]] = {}
    for host in [args.host] if args.host else HOSTS:
        names = (
            eligible(host, args.command)
            if args.automatic or args.command
            else listing(host)
        )
        groups.setdefault(tuple(names), []).append(host)
    for names, hosts in groups.items():
        unit = "skill" if len(names) == 1 else "skills"
        print(f"# {', '.join(hosts)}: {len(names)} {unit}\n")
        for name in names:
            path = REPO_ROOT / "skills" / name / "SKILL.md"
            desc = validate.description_text(path.read_text())
            print(f"### {name}\n{desc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
