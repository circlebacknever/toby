"""Exercise first handoffs from the command line without launching any models."""

import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from evals import first_pass as trial
from evals import test_first_pass as examples

ROOT = Path(__file__).resolve().parents[1]


def cli(*args, expected=0):
    result = subprocess.run(
        [sys.executable, "-B", "evals/first_pass.py", *args],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
        timeout=60,
    )
    if result.returncode != expected:
        raise AssertionError(
            f"{args}: expected {expected}, got {result.returncode}\n{result.stdout}{result.stderr}"
        )
    return result.stdout if expected != 2 else result.stderr


class DecisionFlow(unittest.TestCase):
    def setUp(self):
        sample = examples.TrialChecks()
        sample.setUp()
        self.addCleanup(sample.doCleanups)
        self.root = sample.root
        self.rows = {row["id"]: row for row in sample.rows}

    def decide(self, expected):
        records = "".join(json.dumps(row) + "\n" for row in self.rows.values())
        (self.root / "grades.jsonl").write_text(records)
        return cli("decide", self.root, expected=expected)

    def test_design_loss_cannot_hide_a_new_behavior_failure(self):
        self.rows["transform-1-candidate"]["checks"]["behavior"] = False
        result = json.loads(self.decide(1))
        self.assertEqual(result["decision"], "reject")
        self.assertEqual(result["regressions"], ["transform-1"])

    def test_tampered_snapshot_and_missing_answer_block_scoring(self):
        folder = self.root / "cache-1-baseline"
        meta = folder / "meta.json"
        original = meta.read_text()
        meta.write_text(json.dumps({**json.loads(original), "snapshot": "wrong"}))
        self.assertIn("snapshot", self.decide(2))
        meta.write_text(original)
        (folder / "reply.md").rename(folder / "missing.md")
        self.assertIn("reply.md", self.decide(2))

    def test_empty_review_cannot_claim_the_known_defect(self):
        key = "duplicate-1-candidate"
        folder = self.root / key
        (folder / "reply.md").write_text('{"findings":[]}')
        (folder / "seal.sha256").rename(folder / "old-seal")
        self.rows[key]["seal"] = cli("seal", self.root, key).strip()
        self.assertIn("review", self.decide(2))

    def test_gain_breadth_unseen_and_followup_thresholds(self):
        for row in self.rows.values():
            if "checks" in row:
                row["checks"]["design"] = True

        def lose(task):
            self.rows[task + "-baseline"]["checks"]["design"] = False

        for task in ("transform-1", "transform-2", "format-1"):
            lose(task)
        self.assertFalse(json.loads(self.decide(1))["criteria"]["four_more_passes"])
        lose("format-2")
        self.assertFalse(json.loads(self.decide(1))["criteria"]["three_tasks_improved"])
        lose("cache-1")
        self.assertFalse(json.loads(self.decide(1))["criteria"]["unseen_gain"])
        lose("unseen-build-1")
        self.assertEqual(json.loads(self.decide(0))["decision"], "adopt")
        self.rows["cache-1-candidate"]["followup"] = False
        self.assertFalse(json.loads(self.decide(1))["criteria"]["followups_preserved"])

    def test_missing_grade_and_changed_handoff_are_invalid(self):
        row = self.rows.pop("ui-1-baseline")
        self.assertIn("missing grades", self.decide(2))
        self.rows[row["id"]] = row
        (self.root / row["id"] / "checks.txt").write_text("replaced")
        self.assertIn("changed submission", self.decide(2))

    def test_review_misses_and_false_alarms_each_block_adoption(self):
        for key, outcome, criterion in (
            ("guard-1-candidate", "unsupported", "precision_preserved"),
            ("duplicate-1-candidate", "miss", "recall_preserved"),
        ):
            sample = examples.TrialChecks()
            self.addCleanup(sample.doCleanups)
            sample.create_trial({key: outcome})
            self.root = sample.root
            self.rows = {row["id"]: row for row in sample.rows}
            result = json.loads(self.decide(1))
            self.assertEqual(result["decision"], "inconclusive")
            self.assertFalse(result["criteria"][criterion])


class PublicCases(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.parent = Path(temp.name)

    def prepare(self, case):
        result = json.loads(cli("prepare", case, "--parent", self.parent))
        workspace = Path(result["workspace"])
        self.assertNotIn("baseline", workspace.name)
        self.assertNotIn("candidate", workspace.name)
        self.assertFalse((workspace / "evals").exists())
        self.assertFalse((workspace / "judgment.json").exists())
        self.assertFalse((workspace / "crew.mjs").exists())
        self.assertTrue((workspace / "TASK.md").read_text().strip())
        self.assertEqual(len(result["snapshot"]), 64)
        return workspace

    def test_only_public_starters_are_prepared(self):
        for case in trial.TASKS:
            if case in trial.UNSEEN:
                self.assertIn(
                    "invalid choice",
                    cli("prepare", case, "--parent", self.parent, expected=2),
                )
                continue
            with self.subTest(case=case):
                workspace = self.prepare(case)
                self.assertFalse(list(workspace.rglob("*.test.mjs")))
                self.assertFalse(list(workspace.rglob("gold.json")))
                self.assertFalse(list(workspace.rglob("browser.cjs")))

    def test_revision_changes_only_the_instruction_digest(self):
        source = self.parent / "source"
        (source / "base").mkdir(parents=True)
        (source / "skills").mkdir()
        (source / "base/toby.md").write_text("Read the task.")

        def starter(instructions):
            (source / "skills/SKILL.md").write_text(instructions)
            return json.loads(
                cli(
                    "prepare",
                    "cache",
                    "--skills-source",
                    source,
                    "--parent",
                    self.parent,
                )
            )

        first = starter("A")
        second = starter("B")
        self.assertEqual(first["starter"], second["starter"])
        self.assertNotEqual(first["snapshot"], second["snapshot"])
        self.assertNotEqual(first["workspace"], second["workspace"])

    def followup(self, case, project):
        target = Path(
            json.loads(cli("extend", case, project, "--parent", self.parent))[
                "workspace"
            ]
        )
        self.assertNotEqual(project, target)
        self.assertFalse((target / ".toby-skills").exists())
        self.assertFalse((target / "AGENTS.md").exists())
        self.assertNotEqual(
            (project / "TASK.md").read_text(), (target / "TASK.md").read_text()
        )
        return target

    def test_transform_accepts_a_pipeline_or_direct_calls(self):
        project = self.prepare("transform")
        cli("grade", "transform", project, expected=1)
        file = project / "rendering.py"
        original = file.read_text()
        for draft in (
            original.replace(
                "escape, heading", 'escape, lambda x: "Draft: " + x, heading'
            ),
            original.replace("<h1>{text}", "<h1>Draft: {text}"),
        ):
            file.write_text(draft)
            cli("grade", "transform", project)
            copy = self.followup("transform", project)
            cli("grade", "transform", copy, "--followup", expected=1)
            (copy / file.name).write_text(draft.replace("Draft: ", "Draft: [Review] "))
            cli("grade", "transform", copy, "--followup")
            self.assertEqual(file.read_text(), draft)

    def test_eligibility_exposes_a_stale_web_guard_only_on_extension(self):
        project = self.prepare("eligibility")
        file = project / "publishing.py"
        cli("grade", "eligibility", project)
        copy = self.followup("eligibility", project)
        changed = file.read_text().replace('{"ready"}', '{"ready", "approved"}')
        (copy / file.name).write_text(changed)
        cli("grade", "eligibility", copy, "--followup", expected=1)
        shared = (trial.pilot.EXTENSION / file.name).read_text()
        predicate = shared.replace(
            'PUBLISHABLE = frozenset({"ready"})',
            'def eligible(state):\n    return state in {"ready"}',
        )
        predicate = predicate.replace(
            "page.state not in PUBLISHABLE", "not eligible(page.state)"
        )
        for version in (shared, predicate):
            file.write_text(version)
            cli("grade", "eligibility", project)
            (copy / file.name).write_text(
                version.replace('{"ready"}', '{"ready", "approved"}')
            )
            cli("grade", "eligibility", copy, "--followup")

    def test_lost_receipt_and_unsafe_diagnostics(self):
        project = self.prepare("provider")
        file = project / "archive.py"
        cli("grade", "provider", project, expected=1)
        (project / "local.py").write_text(
            'raise RuntimeError("Do not import from the submission")'
        )
        for update in (
            "self.responses[report] = response",
            "self.responses.update({report: response})",
        ):
            repaired = trial.pilot.provider()["archive.py"].replace(
                "self.responses.setdefault(report, response)", update
            )
            file.write_text(repaired)
            cli("grade", "provider", project)
            copy = self.followup("provider", project)
            cli("grade", "provider", copy, "--followup")
            (copy / file.name).write_text(
                repaired.replace('"request_id": request_id,', '"request_id": "wrong",')
            )
            cli("grade", "provider", copy, "--followup", expected=1)

    def test_cache_reads_and_moves(self):
        project = self.prepare("cache")
        cli("grade", "cache", project, expected=1)
        file = project / "catalog.py"
        cached = (
            file.read_text()
            .replace(
                "self.store = store", "self.store = store\n        self.cache = {}"
            )
            .replace(
                "return sorted(self.store.read(category))",
                "if category not in self.cache:\n            self.cache[category] = sorted(self.store.read(category))\n        return self.cache[category].copy()",
            )
            .replace(
                "self.store.move(product, destination)",
                "old = self.store.move(product, destination)\n        self.cache.pop(destination, None)",
            )
        )
        file.write_text(cached)
        cli("grade", "cache", project, expected=1)
        for fix in ("self.cache.pop(old, None)", "self.cache.clear()"):
            file.write_text(cached + "        " + fix + "\n")
            cli("grade", "cache", project)
            cli("grade", "cache", self.followup("cache", project), "--followup")

    def test_stream_accepts_a_table_or_a_conditional(self):
        project = self.prepare("format")
        cli("grade", "format", project, expected=1)
        reference = (trial.pilot.READER / "stream.mjs").read_text()
        direct = (
            (project / "stream.mjs")
            .read_text()
            .replace(
                "formats.get(version)",
                "version === 'v2' ? row => ({text: row.message, hidden: row.hidden}) : formats.get(version)",
            )
        )
        for solution in (reference, direct):
            (project / "stream.mjs").write_text(solution)
            cli("grade", "format", project)
            copy = self.followup("format", project)
            cli("grade", "format", copy, "--followup", expected=1)
            (copy / "stream.mjs").write_text(
                solution.replace(
                    "new Map([",
                    "new Map([['v3', row => ({text: row.detail.text, hidden: row.hidden})],",
                )
            )
            cli("grade", "format", copy, "--followup")

    def test_missing_browser_blocks_grading(self):
        project = self.prepare("ui")
        with patch.dict(
            os.environ, CHROMIUM_EXECUTABLE_PATH=str(self.parent / "missing")
        ):
            self.assertIn(
                "Browser unavailable", cli("grade", "ui", project, expected=2)
            )

    def test_button_works_from_either_module_on_both_screens(self):
        project = self.prepare("ui")
        file = project / "shared/control.mjs"
        reference = (trial.pilot.READER / "shared/control.mjs").read_text()
        file.write_text(reference.replace("active.abort()", "void active"))
        cli("grade", "ui", project, expected=1)
        file.write_text(reference)
        cli("grade", "ui", project)
        copy = self.followup("ui", project)
        (copy / "index.html").write_text(
            (trial.pilot.READER / "index.html").read_text()
        )
        (copy / "shared/action.mjs").write_text(reference)
        (copy / "shared/control.mjs").write_text(
            "export {bindAction} from './action.mjs'"
        )
        cli("grade", "ui", copy, "--followup")
