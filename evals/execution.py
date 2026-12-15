"""Prepare isolated agent tasks and grade their executable report behavior."""

from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CASES = Path(__file__).resolve().parent / "execution_cases"
GRADER = Path(__file__).resolve().with_name("execution_grader.py")
CASE_DIRECTORIES = {"build": "build", "bug-fix": "bug_fix"}


def snapshot_digest(workspace: Path) -> str:
    """Identify the instructions a writer received, independent of the task and temp path."""
    digest = hashlib.sha256()
    skills = workspace / ".toby-skills"
    files = sorted(path for path in skills.rglob("*") if path.is_file())
    if not files:
        raise ValueError("empty skill snapshot")
    for path in [workspace / "AGENTS.md", *files]:
        digest.update(path.relative_to(workspace).as_posix().encode() + b"\0")
        digest.update(hashlib.sha256(path.read_bytes()).digest())
    return digest.hexdigest()


def copy_instructions(skills_source: Path, workspace: Path) -> None:
    """Install the same guide and skill tree for an archive or trial task."""
    guide = skills_source / "base" / "toby.md"
    skills = skills_source / "skills"
    if not guide.is_file() or not skills.is_dir():
        raise ValueError("skills source must contain base/toby.md and skills/")
    shutil.copyfile(guide, workspace / "AGENTS.md")
    shutil.copytree(
        skills,
        workspace / ".toby-skills",
        ignore=shutil.ignore_patterns("__pycache__", "*.pyc", ".DS_Store"),
    )


def prepare(case: str, skills_source: Path, parent: Path) -> dict[str, str]:
    """Copy one baseline and one skill snapshot into a new temporary workspace."""
    workspace = Path(tempfile.mkdtemp(prefix=f"toby-{case}-", dir=parent)).resolve()
    shutil.copytree(CASES / "common", workspace, dirs_exist_ok=True)
    shutil.copytree(CASES / CASE_DIRECTORIES[case], workspace, dirs_exist_ok=True)
    copy_instructions(skills_source, workspace)
    (workspace / ".execution-case").write_text(case + "\n")
    return {
        "case": case,
        "workspace": str(workspace),
        "prompt": str(workspace / "TASK.md"),
        "snapshot": snapshot_digest(workspace),
    }


def grade(case: str, workspace: Path) -> int:
    """Run checks outside the candidate workspace against its actual behavior."""
    marker = workspace / ".execution-case"
    if not marker.is_file() or marker.read_text().strip() != case:
        raise ValueError("workspace doesn't match the requested execution case")
    result = subprocess.run(
        [sys.executable, str(GRADER), str(workspace.resolve())],
        cwd=workspace,
        timeout=30,
        check=False,
    )
    return result.returncode


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    create = commands.add_parser("prepare", help="create a fresh fixture and skill snapshot")
    create.add_argument("case", choices=CASE_DIRECTORIES)
    create.add_argument("--skills-source", type=Path, default=ROOT)
    create.add_argument("--parent", type=Path, default=Path("/private/tmp"))
    check = commands.add_parser("grade", help="run independent behavioral and diagnostic checks")
    check.add_argument("case", choices=CASE_DIRECTORIES)
    check.add_argument("workspace", type=Path)
    args = parser.parse_args()
    try:
        if args.command == "prepare":
            print(
                json.dumps(prepare(args.case, args.skills_source.resolve(), args.parent.resolve()))
            )
            return 0
        return grade(args.case, args.workspace.resolve())
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        parser.exit(2, f"{exc}\n")


if __name__ == "__main__":
    sys.exit(main())
