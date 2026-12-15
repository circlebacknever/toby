"""Check that eval commands distinguish syntax checks from reader understanding."""

from __future__ import annotations

import importlib.util
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


spec = importlib.util.spec_from_file_location("runner", ROOT / "evals/run.py")
runner = importlib.util.module_from_spec(spec)
spec.loader.exec_module(runner)


class EvalReportingTests(unittest.TestCase):
    def command(self, *arguments: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, "-B", *arguments],
            cwd=ROOT,
            text=True,
            capture_output=True,
            check=False,
            timeout=20,
        )

    def test_corporate_wording_doesnt_receive_a_readability_verdict(self):
        with tempfile.TemporaryDirectory() as directory:
            draft = Path(directory) / "draft.md"
            draft.write_text(
                "The system improves operational efficiency through centralized workflow management.\n"
            )
            result = self.command("scripts/score-voice.py", str(draft))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("defect score 0", result.stdout)
        self.assertIn("syntax checks passed", result.stdout)
        self.assertNotIn("\n  clear\n", result.stdout)

    def test_explanation_judge_requires_source_facts(self):
        result = self.command("evals/run.py", "prompt", "readability-judge")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("--facts", result.stderr)

    def test_explanation_judge_compares_understanding_with_facts(self):
        with tempfile.TemporaryDirectory() as directory:
            facts = Path(directory) / "facts.md"
            facts.write_text("A failed upload retries three times.\n")
            result = self.command(
                "evals/run.py", "prompt", "readability-judge", "--facts", str(facts)
            )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn(str(facts), result.stdout)
        self.assertIn("Misread:", result.stdout)

    def test_isolated_sentence_check_is_explicit(self):
        result = self.command(
            "evals/run.py", "prompt", "readability-judge", "--sentences"
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertNotIn("Misread:", result.stdout)

    def compare(self, *, omit=(), extra=()):
        lines = [
            f"{key} fired: {', '.join(sorted(row.get('Required', ()))) or 'none'}"
            for key, row in runner.expected_sets().items()
            if key not in omit
        ]
        with tempfile.TemporaryDirectory() as directory:
            report = Path(directory) / "routing.txt"
            report.write_text("\n".join([*lines, *extra]))
            return self.command("evals/run.py", "compare", "triggering", str(report))

    def test_incomplete_duplicate_and_unknown_answers_are_invalid(self):
        for omit, extra, message in (
            (["N4"], [], "unanswered: N4"),
            ([], ["P1 fired: none"], "repeated: P1"),
            (["N4"], ["Z99 fired: none"], "unknown: Z99"),
        ):
            with self.subTest(message=message):
                result = self.compare(omit=omit, extra=extra)
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(message, result.stdout)
                self.assertNotIn("Clean.", result.stdout)

    def test_routing_prompt_includes_the_questions_without_the_answers(self):
        result = self.command("evals/run.py", "prompt", "triggering")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Update the billing module README", result.stdout)
        self.assertNotIn("Required:", result.stdout)
        self.assertNotIn("Forbidden:", result.stdout)
        self.assertNotIn("Should load:", result.stdout)

    def test_every_answer_counts_once(self):
        result = self.compare()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Clean.", result.stdout)

    def test_digits_and_workflow_choices(self):
        self.assertEqual(runner.SKILL_NAME_RE.findall("toby-swd-e2e"), ["toby-swd-e2e"])
        cases = runner.expected_sets()
        for name, required in {
            "P10": {"toby-swd-docs", "toby-voice"},
            "P11": {"toby-build", "toby-swd-interfaces"},
            "P18": {"toby-explain", "toby-swd-modules"},
            "N4": {"toby-build"},
        }.items():
            self.assertLessEqual(required, cases[name].get("Required", set()))
            self.assertFalse(required & cases[name]["Forbidden"])

    def test_implicit_command_and_unknown_skill_fail(self):
        for name in (
            "toby-plain",
            "toby-game",
            "toby-learning",
            "toby-flurry",
            "toby-fake",
        ):
            with self.subTest(name=name):
                result = self.compare(
                    omit=["P1"], extra=["P1 fired: toby-build, " + name]
                )
                self.assertNotEqual(result.returncode, 0)
                self.assertIn(name, result.stdout)


if __name__ == "__main__":
    unittest.main()
