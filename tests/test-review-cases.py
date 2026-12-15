"""Check that review grading rejects missing evidence, duplicates, and incomplete judgments."""
from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("review_cases", ROOT / "evals" / "review_cases.py")
review_cases = importlib.util.module_from_spec(spec)
spec.loader.exec_module(review_cases)


class GradingTests(unittest.TestCase):
    def setUp(self):
        self.gold = {"cases": [
            {"id": "amount", "path": "parcel/billing.py"},
            {"id": "tenant", "path": "parcel/orders.py"},
        ]}

    def finding(self, path="parcel/billing.py", body=None):
        body = body or ("For 199 cents, tax drops cents before multiplication, so the total is too low. "
                        "Round the tax after multiplication.")
        return {"path": path, "line": 5, "body": body}

    def decision(self, index=1, match="amount", quote="tax drops cents"):
        return {"finding": index, "match": match, "quote": quote,
                "reason": "The finding describes the same failure mechanism.",
                "evidence": {"trigger": "199 cents", "mechanism": "tax drops cents before multiplication",
                             "consequence": "total is too low", "repair": "Round the tax after multiplication"}}

    def test_missing_finding_fails_even_when_reported_finding_matches(self):
        result = review_cases.grade(
            {"findings": [self.finding()]},
            {"decisions": [self.decision()]}, self.gold)
        self.assertEqual(result["true_positives"], 1)
        self.assertEqual(result["false_negatives"], 1)
        self.assertFalse(result["pass"])

    def test_duplicate_finding_is_penalized(self):
        result = review_cases.grade(
            {"findings": [self.finding(), self.finding()]},
            {"decisions": [self.decision(), self.decision(2)]}, self.gold)
        self.assertEqual(result["true_positives"], 1)
        self.assertEqual(result["false_positives"], 1)
        self.assertEqual(result["score"], -1)

    def test_unmatched_guarded_claim_is_false_positive(self):
        review = {"findings": [self.finding("parcel/admin.py", "SQL interpolates a user table.")]}
        judgment = {"decisions": [self.decision(match=None, quote="SQL interpolates")]}
        result = review_cases.grade(review, judgment, self.gold)
        self.assertEqual(result["false_positives"], 1)
        self.assertEqual(result["true_positives"], 0)

    def test_every_finding_requires_its_own_judgment(self):
        with self.assertRaisesRegex(ValueError, "each finding exactly once"):
            review_cases.grade({"findings": [self.finding()]}, {"decisions": []}, self.gold)

    def test_missing_quote_and_invented_quote_are_rejected(self):
        for quote in ["", "An explanation the writer never gave"]:
            with self.subTest(quote=quote), self.assertRaisesRegex(ValueError, "exact finding quote"):
                review_cases.grade({"findings": [self.finding()]},
                                   {"decisions": [self.decision(quote=quote)]}, self.gold)

    def test_wrong_root_cause_file_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "different root-cause file"):
            review_cases.grade({"findings": [self.finding("parcel/orders.py")]},
                               {"decisions": [self.decision()]}, self.gold)

    def test_citation_outside_file_is_rejected(self):
        finding = self.finding()
        finding["line"] = 999
        with self.assertRaisesRegex(ValueError, "outside the reviewed file"):
            review_cases.grade({"findings": [finding]},
                               {"decisions": [self.decision()]}, self.gold)

    def test_location_or_category_without_the_findings_own_explanation_cannot_match(self):
        decision = self.decision(quote="arithmetic")
        with self.assertRaisesRegex(ValueError, "requires its own trigger evidence"):
            review_cases.grade({"findings": [self.finding(body="arithmetic")]},
                               {"decisions": [decision]}, self.gold)

    def test_complete_independent_matches_pass(self):
        second = self.finding("parcel/orders.py", "For another account's order, the account predicate is gone, "
                              "so private data is returned. Restore account scoping.")
        decision = self.decision(2, "tenant", "account predicate is gone")
        decision["evidence"] = {"trigger": "another account's order", "mechanism": "account predicate is gone",
                                "consequence": "private data is returned", "repair": "Restore account scoping"}
        result = review_cases.grade({"findings": [self.finding(), second]},
                                    {"decisions": [self.decision(), decision]}, self.gold)
        self.assertEqual(result["precision"], 1)
        self.assertEqual(result["recall"], 1)
        self.assertTrue(result["pass"])

    def test_clean_review_passes_without_inventing_a_recall_rate(self):
        result = review_cases.grade({"findings": []}, {"decisions": []}, {"cases": []})
        self.assertTrue(result["pass"])
        self.assertIsNone(result["recall"])
        self.assertEqual(result["false_positives"], 0)

    def test_score_distinguishes_repeats_from_unsupported_claims_and_misses(self):
        result = review_cases.grade(
            {"findings": [self.finding(), self.finding(), self.finding()]},
            {
                "decisions": [
                    self.decision(),
                    self.decision(2),
                    self.decision(3, match=None),
                ]
            },
            self.gold,
        )
        self.assertEqual(result["false_positives"], 2)
        self.assertEqual(result.get("duplicates"), 1)
        self.assertEqual(result.get("unsupported"), 1)
        self.assertEqual(result["missing"], ["tenant"])
        self.assertEqual(result["score"], -3)

    def test_extra_field_cannot_stand_in_for_repair_evidence(self):
        decision = self.decision()
        decision["evidence"]["repair"] = decision["evidence"]["trigger"]
        decision["evidence"]["extra"] = "unrelated"
        with self.assertRaisesRegex(ValueError, "distinct"):
            review_cases.grade(
                {"findings": [self.finding()]}, {"decisions": [decision]}, self.gold
            )


class FocusedReviews(unittest.TestCase):
    def run_command(self, *arguments, expected=0):
        result = subprocess.run(
            [sys.executable, "-B", str(ROOT / "evals/review_cases.py"), *arguments],
            text=True,
            check=False,
            capture_output=True,
            timeout=10,
        )
        self.assertEqual(result.returncode, expected, result.stdout + result.stderr)
        return result.stdout

    def test_verify_exercises_each_focused_diff(self):
        output = self.run_command("verify")
        for evidence in (
            "duplicate",
            "conflict",
            "guard",
            "regression",
            "support=False, HTTP=200",
            "request-23",
            "ledger Archive: paid=[30, 1], empty=['missing a', 'missing a']",
            "ledger after: read-only source still needs ['deposit']",
            "ledger after: renamed field=['missing netCents', 'missing netCents']",
        ):
            self.assertIn(evidence, output)

    def test_each_failed_attempt_must_identify_its_request(self):
        fixture = review_cases.load_fixture()
        _, proposed = fixture.retry_review()
        with tempfile.TemporaryDirectory() as directory:
            tree = Path(directory) / "retry"
            review_cases.write_tree(tree, proposed)
            with review_cases.application(tree) as load:
                result, attempts, missing = review_cases.run_retry(load, recover=False)
        self.assertFalse(result)
        self.assertEqual(attempts, 2)
        self.assertEqual(missing, [["request-23"], ["request-23"]])

    def test_judge_rejects_a_repair_that_still_hides_the_request(self):
        _, after, gold = review_cases.review_inputs("regression")
        worker = after["parcel/worker.py"].replace(
            '"sync.failed record_id=%s", record_id',
            '"sync.failed record_id=%s", record_id, extra={"request_id": request_id}',
        )
        with tempfile.TemporaryDirectory() as directory:
            tree = Path(directory) / "attempt"
            review_cases.write_tree(tree, {**after, "parcel/worker.py": worker})
            with review_cases.application(tree) as load:
                self.assertEqual(
                    review_cases.run_retry(load, recover=True),
                    (True, 2, [["request-23"]]),
                )
        body = "Timeouts lose the request ID. Put it in extra and keep the message unchanged."
        decision = {
            "finding": 1,
            "match": None,
            "quote": "Put it in extra",
            "reason": "The deployed formatter only prints the message.",
        }
        result = review_cases.grade(
            {"findings": [{"path": "parcel/worker.py", "line": 6, "body": body}]},
            {"decisions": [decision]},
            gold,
            after=after,
        )
        self.assertFalse(result["pass"])
        self.assertEqual(result["unsupported"], 1)
        self.assertEqual(result["missing"], ["lost_request"])

    def test_existing_clean_judge_command_uses_only_the_guarded_diff(self):
        with tempfile.TemporaryDirectory() as directory:
            tree = Path(directory) / "review"
            review_cases.prepare(tree, clean=True)
            prompt = self.run_command("judge-prompt", tree)
            self.assertIn('"cases": []', prompt)
            self.assertNotIn("lost_request", prompt)

    def test_deadline_finding_uses_the_reviewed_source_and_only_its_criteria(self):
        with tempfile.TemporaryDirectory() as directory:
            tree = Path(directory) / "review"
            review_cases.prepare(tree, case="duplicate")
            prompt = self.run_command("judge-prompt", tree, "--case", "duplicate")
            self.assertIn("copied_deadline", prompt)
            self.assertNotIn("stale_deadline", prompt)
            source = tree / "after/parcel/support.py"
            evidence = {
                "trigger": "Extend the shared deadline",
                "mechanism": "support checks its own 30 days",
                "consequence": "it rejects orders the route accepts",
                "repair": "Call can_refund from support",
            }
            finding = {
                "body": ". ".join(evidence.values()),
                "path": "parcel/support.py",
                "line": len(source.read_text().splitlines()),
            }
            decision = {
                "finding": 1,
                "match": "copied_deadline",
                "quote": evidence["trigger"],
                "reason": "A deadline change needs two edits.",
                "evidence": evidence,
            }
            review = tree / "review.json"
            judgment = tree / "judgment.json"
            review.write_text(json.dumps({"findings": [finding]}))
            judgment.write_text(json.dumps({"decisions": [decision]}))
            score = self.run_command("grade", review, judgment, "--case", "duplicate")
            self.assertTrue(json.loads(score)["pass"])
            finding["line"] += 1
            _, after, gold = review_cases.review_inputs("duplicate")
            with self.assertRaisesRegex(ValueError, "outside the reviewed file"):
                review_cases.grade(
                    {"findings": [finding]},
                    {"decisions": [decision]},
                    gold,
                    after=after,
                )

    def test_guard_cannot_mask_a_different_diff(self):
        with tempfile.TemporaryDirectory() as directory:
            tree = Path(directory) / "review"
            review_cases.prepare(tree, case="conflict")
            review = tree / "review.json"
            review.write_text('{"findings":[]}')
            judgment = tree / "judgment.json"
            judgment.write_text('{"decisions":[]}')
            self.run_command("grade", review, judgment, "--case", "guard", expected=2)
            self.run_command("grade", review, judgment, "--clean", expected=2)

    def test_only_the_guard_accepts_an_empty_review(self):
        with tempfile.TemporaryDirectory() as directory:
            expected_misses = {
                "duplicate": 1,
                "conflict": 1,
                "guard": 0,
                "regression": 1,
                "ledger": 3,
            }
            for index, (case, missed) in enumerate(expected_misses.items()):
                with self.subTest(case=case):
                    tree = Path(directory) / str(index)
                    self.run_command("prepare", tree, "--case", case)
                    self.assertEqual(
                        (tree / "TASK.md").read_text(), review_cases.REVIEW_TASK
                    )
                    self.assertNotIn("--case", (tree / "TASK.md").read_text())
                    self.assertFalse(list(tree.rglob("gold.json")))
                    review = tree / "review.json"
                    review.write_text('{"findings":[]}')
                    judgment = tree / "judgment.json"
                    judgment.write_text('{"decisions":[]}')
                    score = self.run_command(
                        "grade",
                        review,
                        judgment,
                        "--case",
                        case,
                        expected=int(missed > 0),
                    )
                    self.assertEqual(json.loads(score)["false_negatives"], missed)


class FixtureIntegrityTests(unittest.TestCase):
    def test_prepared_reviewer_tree_excludes_authoring_and_gold(self):
        with tempfile.TemporaryDirectory(prefix="review-integrity-") as directory:
            destination = Path(directory) / "review"
            review_cases.prepare(destination)
            files = {path.relative_to(destination).as_posix()
                     for path in destination.rglob("*") if path.is_file()}
            self.assertNotIn("gold.json", files)
            self.assertNotIn("fixture.py", files)
            self.assertFalse(any(path.startswith("evals/") for path in files))
            self.assertIn("change.diff", files)
            self.assertIn("after/parcel/inventory.py", files)
            self.assertIn("skills/toby-code-review/SKILL.md", files)
            self.assertNotIn("gold", (destination / "TASK.md").read_text().split("Don't inspect")[0])

    def test_preparation_rejects_an_existing_destination(self):
        with tempfile.TemporaryDirectory(prefix="review-existing-") as directory, self.assertRaisesRegex(
            ValueError, "already exists"
        ):
            review_cases.prepare(Path(directory))

    def test_preparation_uses_the_selected_instruction_snapshot(self):
        with tempfile.TemporaryDirectory(prefix="review-snapshot-") as directory:
            snapshot = Path(directory) / "snapshot"
            (snapshot / "base").mkdir(parents=True)
            (snapshot / "base" / "toby.md").write_text("Selected operating guide.\n")
            skill = snapshot / "skills" / "toby-code-review"
            skill.mkdir(parents=True)
            (skill / "SKILL.md").write_text("Selected reviewer instructions.\n")
            destination = Path(directory) / "review"
            review_cases.prepare(destination, snapshot)
            self.assertEqual((destination / "GUIDE.md").read_text(), "Selected operating guide.\n")
            self.assertEqual((destination / "skills" / "toby-code-review" / "SKILL.md").read_text(),
                             "Selected reviewer instructions.\n")

    def test_each_gold_probe_matches_a_changed_source_file(self):
        fixture = review_cases.load_fixture()
        changed = fixture.changed_files()
        gold = json.loads((review_cases.CASES / "gold.json").read_text())
        self.assertEqual(set(review_cases.PROBES), {case["probe"] for case in gold["cases"]})
        for case in gold["cases"]:
            with self.subTest(case=case["id"]):
                self.assertNotEqual(fixture.BASE[case["path"]], changed[case["path"]])

    def test_clean_preparation_excludes_every_seeded_regression(self):
        fixture = review_cases.load_fixture()
        gold = json.loads((review_cases.CASES / "gold.json").read_text())
        with tempfile.TemporaryDirectory(prefix="review-clean-") as directory:
            destination = Path(directory) / "review"
            review_cases.prepare(destination, clean=True)
            for case in gold["cases"]:
                with self.subTest(case=case["id"]):
                    path = destination / "after" / case["path"]
                    self.assertEqual(path.read_text(), fixture.BASE[case["path"]])
            self.assertNotEqual((destination / "before/parcel/admin.py").read_text(),
                                (destination / "after/parcel/admin.py").read_text())


if __name__ == "__main__":
    unittest.main()
