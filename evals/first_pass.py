"""Seal first submissions and compare the paired engineering pilot."""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from evals import review_cases
from evals.execution_cases.pilot import cases as pilot

ARMS = ("baseline", "candidate")
REPEATS = range(1, 4)
UNSEEN = ("unseen-build", "unseen-repair")
TASKS = ("transform", "format", "ui", "provider", "eligibility", "cache", *UNSEEN)
REVIEWS = {"duplicate": 1, "conflict": 1, "guard": 0, "regression": 1}
CASES = (*TASKS, *REVIEWS)
RUNS = {
    f"{case}-{repeat}-{arm}": (case, arm)
    for case in CASES
    for repeat in REPEATS
    for arm in ARMS
}
ARTIFACTS = ("changes.diff", "reply.md", "checks.txt", "diagnostics.txt")
CHECKS = ("behavior", "design", "configuration", "comprehension", "delivery")
CASE_TESTS = {
    "archive": "evals.test_execution",
    "extension": "evals.test_first_pass.ExtensionChecks",
    "provider": "evals.test_first_pass.ProviderChecks",
    "examples": "evals.test_first_pass.ExampleChecks",
    "reader": "evals.test_first_pass.ReaderChecks",
    "flow": "evals.test_first_pass_flow",
}


def unique_fields(pairs: list[tuple[str, object]]) -> dict:
    """Reject repeated keys before the JSON decoder overwrites an earlier score."""
    fields = {}
    for key, value in pairs:
        if key in fields:
            raise ValueError(f"duplicate field: {key}")
        fields[key] = value
    return fields


def read_protocol(root: Path) -> tuple[dict, str]:
    """Validate the fixed pilot schedule before using its snapshot identities."""
    raw = (root / "protocol.json").read_bytes()
    protocol = json.loads(raw, object_pairs_hook=unique_fields)
    if not isinstance(protocol, dict):
        raise TypeError("expected a protocol object")
    inputs = protocol.get("inputs")
    if not isinstance(inputs, dict) or set(inputs) != set(CASES):
        raise ValueError("inputs must cover every task and review exactly once")
    for key in ("writer", "judge", "tools"):
        if not isinstance(protocol.get(key), str) or not protocol[key].strip():
            raise ValueError(f"missing {key}")
    for key in ("seconds", "tokens"):
        if type(protocol.get(key)) is not int or protocol[key] <= 0:
            raise ValueError(f"invalid {key} budget")
    digests = {k: protocol.get(k) for k in (*ARMS, "rubric")}
    for key, value in {**digests, **inputs}.items():
        if not isinstance(value, str) or not re.fullmatch("[0-9a-f]{64}", value):
            raise ValueError(f"invalid SHA-256 for {key}")
    if protocol["baseline"] == protocol["candidate"]:
        raise ValueError("both versions use the same skill snapshot")
    return protocol, hashlib.sha256(raw).hexdigest()


def submission_digest(
    root: Path, run_id: str, protocol: dict, protocol_hash: str
) -> str:
    """Bind the first handoff to its assigned task, revision, and conditions."""
    if run_id not in RUNS:
        raise ValueError(f"unknown submission {run_id}")
    case, arm = RUNS[run_id]
    folder = root / run_id
    raw = (folder / "meta.json").read_bytes()
    metadata = json.loads(raw, object_pairs_hook=unique_fields)
    expected = {
        "id": run_id,
        "inputs": protocol["inputs"][case],
        "snapshot": protocol[arm],
        "protocol": protocol_hash,
        "attempt": 1,
        "exposed_answers": False,
        "blocked": False,
    }
    if not isinstance(metadata, dict):
        raise TypeError(f"{run_id}: invalid metadata")
    for key, value in expected.items():
        actual = metadata.get(key)
        if type(actual) is not type(value) or actual != value:
            raise ValueError(f"{run_id}: invalid {key}")

    digest = hashlib.sha256(run_id.encode() + b"\0" + raw)
    files = ("reply.md",) if case in REVIEWS else ARTIFACTS
    for name in files:
        data = (folder / name).read_bytes()
        if not data.strip():
            raise ValueError(f"{run_id}: empty {name}")
        digest.update(hashlib.sha256(data).digest())
    return digest.hexdigest()


def seal(root: Path, run_id: str) -> str:
    """Record the first handoff once, before a reader or maintainer sees it."""
    digest = submission_digest(root, run_id, *read_protocol(root))
    with (root / run_id / "seal.sha256").open("x") as receipt:
        receipt.write(digest + "\n")
    return digest


def validate_grade(case: str, row: dict) -> None:
    if case in REVIEWS:
        for key in ("true_positives", "false_positives", "false_negatives"):
            if type(row.get(key)) is not int or row[key] < 0:
                raise ValueError(f"{row['id']}: invalid {key}")
        if row["true_positives"] + row["false_negatives"] != REVIEWS[case]:
            raise ValueError(
                f"{row['id']}: grade disagrees with the known defect count"
            )
        return

    checks = row.get("checks")
    if (
        not isinstance(checks, dict)
        or set(checks) != set(CHECKS)
        or any(type(value) is not bool for value in checks.values())
    ):
        raise ValueError(f"{row['id']}: invalid checks")
    if type(row.get("followup")) is not bool:
        raise ValueError(f"{row['id']}: missing followup result")


def verify_review(folder: Path, case: str, row: dict) -> None:
    """Recompute the counts from the sealed review and the independent judgment."""
    try:
        report = json.loads(
            (folder / "reply.md").read_text(), object_pairs_hook=unique_fields
        )
        judgment = json.loads(
            (folder / "judgment.json").read_text(), object_pairs_hook=unique_fields
        )
        _, after, gold = review_cases.review_inputs(case)
        score = review_cases.grade(report, judgment, gold, after=after)
    except (AttributeError, KeyError, TypeError, ValueError) as exc:
        raise ValueError(f"{folder.name}: invalid review evidence: {exc}") from exc
    for key in ("true_positives", "false_positives", "false_negatives"):
        if row[key] != score[key]:
            raise ValueError(
                f"{folder.name}: review grade disagrees with judgment for {key}"
            )
    row["unsupported"] = score["unsupported"]
    row["duplicates"] = score["duplicates"]


def read_grades(root: Path) -> dict[str, dict]:
    protocol, protocol_hash = read_protocol(root)
    grades = {}
    for line in (root / "grades.jsonl").read_text().splitlines():
        row = json.loads(line, object_pairs_hook=unique_fields)
        if not isinstance(row, dict) or not isinstance(row.get("id"), str):
            raise TypeError("each grade needs a submission id")
        run_id = row["id"]
        if run_id in grades:
            raise ValueError(f"duplicate grade for {run_id}")
        actual = submission_digest(root, run_id, protocol, protocol_hash)
        recorded = (root / run_id / "seal.sha256").read_text().strip()
        if actual != recorded or row.get("seal") != recorded:
            raise ValueError(f"{run_id}: changed submission or wrong grade")
        case, _ = RUNS[run_id]
        validate_grade(case, row)
        if case in REVIEWS:
            verify_review(root / run_id, case, row)
        grades[run_id] = row
    missing = RUNS.keys() - grades.keys()
    if missing:
        raise ValueError("missing grades: " + ", ".join(sorted(missing)))
    return grades


def review_metrics(grades: dict[str, dict], arm: str) -> dict:
    """Pool findings across reviews so clean diffs contribute their false alarms."""
    totals = Counter()
    for case in REVIEWS:
        for repeat in REPEATS:
            row = grades[f"{case}-{repeat}-{arm}"]
            for key in (
                "true_positives",
                "false_positives",
                "false_negatives",
                "unsupported",
                "duplicates",
            ):
                totals[key] += row[key]
    matched = totals["true_positives"]
    reported = matched + totals["false_positives"]
    return {
        **totals,
        "precision": matched / reported if reported else 0.0,
        "recall": matched / (matched + totals["false_negatives"]),
    }


def decide(root: Path) -> dict:
    """Compare all assigned pairs. A new behavior failure vetoes adoption."""
    grades = read_grades(root)
    passes = {arm: 0 for arm in ARMS}
    followups = passes.copy()
    failures = {arm: Counter() for arm in ARMS}
    scores = {}
    regressions = []
    outcomes = Counter()
    for task in TASKS:
        scores[task] = {arm: 0 for arm in ARMS}
        for repeat in REPEATS:
            pair = f"{task}-{repeat}"
            passed = {}
            for arm in ARMS:
                row = grades[f"{pair}-{arm}"]
                checks = row["checks"]
                failures[arm].update(k for k, ok in checks.items() if not ok)
                followups[arm] += row["followup"]
                passed[arm] = all(checks.values())
                scores[task][arm] += passed[arm]
                passes[arm] += passed[arm]

            previously_correct = grades[f"{pair}-baseline"]["checks"]["behavior"]
            if (
                previously_correct
                and not grades[f"{pair}-candidate"]["checks"]["behavior"]
            ):
                regressions.append(pair)
            if passed["candidate"] == passed["baseline"]:
                outcomes["both_passed" if passed["candidate"] else "both_failed"] += 1
            else:
                outcomes["wins" if passed["candidate"] else "losses"] += 1

    gain = {task: s["candidate"] - s["baseline"] for task, s in scores.items()}
    reviews = {arm: review_metrics(grades, arm) for arm in ARMS}
    old_review = reviews["baseline"]
    new_review = reviews["candidate"]
    criteria = {
        "four_more_passes": passes["candidate"] - passes["baseline"] >= 4,
        "three_tasks_improved": sum(delta > 0 for delta in gain.values()) >= 3,
        "unseen_gain": sum(gain[task] for task in UNSEEN) > 0,
        "followups_preserved": followups["candidate"] >= followups["baseline"],
        "precision_preserved": new_review["precision"] >= old_review["precision"],
        "recall_preserved": new_review["recall"] >= old_review["recall"],
    }
    decision = "adopt" if all(criteria.values()) else "inconclusive"
    weakest = min(score["candidate"] for score in scores.values())
    return {
        "decision": "reject" if regressions else decision,
        "criteria": criteria,
        "regressions": regressions,
        "pairs": len(TASKS) * len(REPEATS),
        "passes": passes,
        "tasks": scores,
        "weakest_tasks": [
            name for name in TASKS if scores[name]["candidate"] == weakest
        ],
        "wins": outcomes["wins"],
        "losses": outcomes["losses"],
        "both_passed": outcomes["both_passed"],
        "both_failed": outcomes["both_failed"],
        "failures": failures,
        "followups": followups,
        "reviews": reviews,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    check = commands.add_parser("check", help="exercise the grader on local examples")
    check.add_argument("case", choices=CASE_TESTS)
    for action in ("prepare", "extend", "grade"):
        command = commands.add_parser(action)
        command.add_argument("case", choices=sorted(pilot.STARTERS))
        if action == "prepare":
            command.add_argument(
                "--skills-source",
                type=Path,
                default=Path(__file__).resolve().parents[1],
            )
        else:
            command.add_argument("workspace", type=Path)
        if action == "grade":
            command.add_argument("--followup", action="store_true")
        else:
            command.add_argument("--parent", type=Path, required=True)
    freeze = commands.add_parser(
        "seal", help="record a first submission before feedback"
    )
    freeze.add_argument("directory", type=Path)
    freeze.add_argument("run_id")
    compare = commands.add_parser("decide", help="score a complete pilot")
    compare.add_argument("directory", type=Path)
    args = parser.parse_args()
    if args.command == "check":
        return subprocess.run(
            [sys.executable, "-B", "-m", "unittest", CASE_TESTS[args.case], "-v"],
            cwd=Path(__file__).resolve().parents[1],
            check=False,
        ).returncode
    try:
        if args.command == "prepare":
            print(json.dumps(pilot.prepare(args.case, args.skills_source, args.parent)))
            return 0
        if args.command == "extend":
            print(json.dumps(pilot.extend(args.case, args.workspace, args.parent)))
            return 0
        if args.command == "grade":
            return pilot.grade(args.case, args.workspace, args.followup)
        if args.command == "seal":
            print(seal(args.directory, args.run_id))
            return 0
        result = decide(args.directory)
        print(json.dumps(result, indent=2, sort_keys=True))
        return 0 if result["decision"] == "adopt" else 1
    except (OSError, TypeError, ValueError, subprocess.TimeoutExpired) as exc:
        parser.exit(2, f"Invalid trial: {exc}\n")


if __name__ == "__main__":
    sys.exit(main())
