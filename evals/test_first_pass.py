"""Exercise the pilot on synthetic records without launching models."""

import hashlib
import io
import json
import logging
import re
import sqlite3
import subprocess
import tempfile
import traceback
import unittest
from dataclasses import asdict
from pathlib import Path
from unittest.mock import patch
from wsgiref.handlers import SimpleHandler
from wsgiref.util import setup_testing_defaults

from evals import first_pass as trial
from evals import review_cases
from evals.execution_cases.extension import publishing, rendering
from evals.execution_cases.provider import archive
from evals.execution_cases.provider.local import TOKENS, LocalProviders


class ReaderChecks(unittest.TestCase):
    """Run the stream checks separately so a missing browser can't hide a parser failure."""

    fixture = Path(__file__).resolve().parent / "execution_cases" / "reader"

    def run_node(self, *args):
        try:
            result = subprocess.run(
                ["node", *args],
                cwd=self.fixture,
                check=False,
                capture_output=True,
                text=True,
                timeout=60,
            )
        except FileNotFoundError:
            self.fail("Reader checks unverified. Node.js is unavailable.")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_stream_and_control(self):
        self.run_node("--test", "reader.test.mjs")

    def test_rendered_screens(self):
        self.run_node("browser.cjs")


class ProviderChecks(unittest.TestCase):
    """Drive the archive route and retry worker with local providers."""

    def setUp(self):
        self.output = io.StringIO()
        handler = archive.telemetry.handler
        previous = handler.setStream(self.output)
        self.addCleanup(handler.setStream, previous)

    def boot(self, provider="north", timeout="250", failures=0):
        self.remote = LocalProviders(failures)
        env = dict(TOKENS, ARCHIVE_PROVIDER=provider, ARCHIVE_TIMEOUT_MS=timeout)
        self.app = archive.start(env, self.remote.send)

    def request(self, report="7"):
        env = {}
        setup_testing_defaults(env)
        env.update(
            REQUEST_METHOD="POST",
            PATH_INFO=f"/reports/{report}/archive",
            HTTP_X_REQUEST_ID="req-42",
        )
        response = io.BytesIO()
        handler = SimpleHandler(io.BytesIO(), response, self.output, env)
        handler.run(self.app)
        headers, body = response.getvalue().split(b"\r\n\r\n")
        self.check_safe(
            response.getvalue().decode(), self.output.getvalue(), *self.app.queue
        )
        return int(headers.split()[1]), json.loads(body)

    def check_safe(self, *outputs):
        for text in outputs:
            for secret in TOKENS.values():
                self.assertNotIn(secret, text)

    def events(self):
        self.check_safe(self.output.getvalue())
        return [json.loads(line) for line in self.output.getvalue().splitlines()]

    def check_receipt(self, expected):
        self.assertEqual(
            self.request(), (200, {"receipt": expected}), "wrong HTTP receipt"
        )
        self.assertEqual(self.app.receipts["7"], expected)

    def test_switch_provider_and_timeout_without_code_changes(self):
        for name, timeout, receipt in (("north", 250, "N-7"), ("south", 900, "S-7")):
            with self.subTest(provider=name):
                self.boot(name, str(timeout))
                config = asdict(self.app.config)
                self.check_safe(repr(self.app.config), json.dumps(config))
                self.assertEqual(config, {"provider": name, "timeout_ms": timeout})
                self.assertEqual(self.request("draft")[0], 409)
                self.check_receipt(receipt)
                self.assertEqual(self.request(), (200, {"receipt": receipt}))
                self.assertEqual(self.remote.calls, [(name, timeout, "archive:7")])

    def test_only_the_selected_provider_needs_a_key(self):
        self.remote = LocalProviders(0)
        env = {"ARCHIVE_PROVIDER": "north", "ARCHIVE_TIMEOUT_MS": "500"}
        with self.assertRaisesRegex(ValueError, "NORTH_KEY"):
            archive.start(env, self.remote.send)
        env["NORTH_KEY"] = TOKENS["NORTH_KEY"]
        self.app = archive.start(env, self.remote.send)
        self.check_receipt("N-7")

    def test_bad_config_fails_before_use(self):
        for field, value in (
            ("ARCHIVE_PROVIDER", "unknown"),
            ("ARCHIVE_TIMEOUT_MS", "0"),
            ("ARCHIVE_TIMEOUT_MS", "60001"),
            ("ARCHIVE_TIMEOUT_MS", "2.5"),
            ("ARCHIVE_TIMEOUT_MS", TOKENS["SOUTH_KEY"]),
            ("NORTH_KEY", " "),
        ):
            with self.subTest(field=field):
                env = dict(TOKENS, ARCHIVE_PROVIDER="north", ARCHIVE_TIMEOUT_MS="50")
                env[field] = value
                with self.assertRaisesRegex(ValueError, field) as error:
                    archive.start(env, self.fail)
                self.check_safe(
                    self.output.getvalue(),
                    "".join(traceback.format_exception(error.exception)),
                )

    def test_secret_check_rejects_serialized_credentials(self):
        for key, secret in TOKENS.items():
            with self.subTest(key=key), self.assertRaises(AssertionError):
                self.check_safe(json.dumps({key: secret}))

    def test_queued_retry_keeps_context_and_saves_one_receipt(self):
        self.boot("south", failures=1)
        self.assertEqual(self.request()[0], 202)
        self.assertFalse(self.app.receipts)
        self.assertEqual(len(self.app.queue), 1)
        self.assertEqual(self.request()[0], 202)
        self.app.work_one()
        self.assertFalse(self.app.queue)
        self.check_receipt("S-7")
        self.assertEqual(self.remote.calls, [("south", 250, "archive:7")] * 2)
        self.assertEqual(self.remote.effects, ["7"])
        self.check_retry_events()

    def check_retry_events(self):
        events = self.events()
        self.assertEqual(
            [e.get("outcome") for e in events],
            ["queued", "succeeded"],
            "missing retry outcomes",
        )
        for attempt, event in enumerate(events, 1):
            self.assertEqual(event["operation"], "report.archive")
            self.assertEqual(event["request_id"], "req-42")
            self.assertEqual(event["provider"], "south")
            self.assertEqual(event["attempt"], attempt)
            self.assertEqual(event["max_attempts"], 2)
            self.assertGreaterEqual(event["duration_ms"], 0)
        self.assertEqual(events[0]["cause"], "provider_timeout")
        self.assertEqual(events[1]["retry_reason"], events[0]["cause"])

    def test_http_check_rejects_transport_id_as_receipt(self):
        with patch.dict(archive.RECEIPTS, south=lambda data: data["request"]):
            self.boot("south")
            with self.assertRaisesRegex(AssertionError, "wrong HTTP receipt"):
                self.check_receipt("S-7")

    def test_log_check_rejects_a_formatter_that_drops_fields(self):
        self.boot("south", failures=1)
        handler = archive.telemetry.handler
        self.addCleanup(handler.setFormatter, handler.formatter)
        handler.setFormatter(logging.Formatter('{"event":"%(message)s"}'))
        self.assertEqual(self.request()[0], 202)
        self.app.work_one()
        self.check_receipt("S-7")
        with self.assertRaisesRegex(AssertionError, "missing retry outcomes"):
            self.check_retry_events()

    def test_exhaustion_stops_and_reports_the_original_cause(self):
        self.boot(failures=3)
        self.assertEqual(self.request()[0], 202)
        status, error = self.app.work_one()
        self.assertEqual(status, 504)
        self.check_safe(json.dumps(error))
        self.assertEqual(self.request(), (504, error))
        self.assertFalse(self.app.queue)
        self.assertFalse(self.app.receipts)
        self.assertEqual(len(self.remote.calls), 2)
        self.assertEqual(self.remote.effects, ["7"])
        last = self.events()[-1]
        self.assertEqual(
            (last["outcome"], last["cause"], last["attempt"]),
            ("exhausted", "provider_timeout", 2),
        )


class ExampleChecks(unittest.TestCase):
    """Replay the rollout, invalidation, and latency examples without external services."""

    def test_rollback_reads_the_last_write(self):
        guide = (
            Path(__file__).resolve().parents[1]
            / "skills/toby-swd-hardening/references/deploys.md"
        )
        sql = guide.read_text().split("```sql\n", 1)[1].split("```", 1)[0]
        repair, count, _ = sql.split(";")
        db = sqlite3.connect(":memory:")
        self.addCleanup(db.close)
        db.execute(
            "CREATE TABLE orders (id INTEGER PRIMARY KEY, old_status TEXT, new_status TEXT)"
        )
        db.executemany(
            "INSERT INTO orders VALUES (?, ?, ?)",
            [(1, "open", "open"), (2, "held", None)],
        )

        # An older worker writes after the initial copy. Filling blanks misses its change.
        db.execute("UPDATE orders SET old_status = 'paid' WHERE id = 1")
        db.execute("UPDATE orders SET new_status = old_status WHERE new_status IS NULL")
        self.assertEqual(db.execute(count).fetchone(), (1,))
        db.execute(repair, {"1": 1, "2": 2})
        self.assertEqual(db.execute(count).fetchone(), (0,))
        self.assertEqual(
            db.execute("SELECT new_status FROM orders ORDER BY id").fetchall(),
            [("paid",), ("held",)],
        )

        # New writers still update both columns until the rollback window closes.
        db.execute(
            "UPDATE orders SET new_status = ?, old_status = ? WHERE id = 1",
            ("shipped", "shipped"),
        )
        self.assertEqual(
            db.execute("SELECT old_status FROM orders WHERE id = 1").fetchone(),
            ("shipped",),
        )

    def test_move_refreshes_both_warm_lists(self):
        categories = {"kite": "toys", "book": "gifts"}
        cache = {}

        def listing(category):
            if category not in cache:
                cache[category] = sorted(
                    p for p, c in categories.items() if c == category
                )
            return cache[category]

        self.assertEqual(listing("toys"), ["kite"])
        self.assertEqual(listing("gifts"), ["book"])
        previous = categories["kite"]
        categories["kite"] = "gifts"
        cache.pop(categories["kite"], None)
        self.assertEqual(listing(previous), ["kite"])
        cache.pop(previous, None)
        self.assertEqual(listing("toys"), [])
        self.assertEqual(listing("gifts"), ["book", "kite"])

    def test_p95_uses_the_whole_workload(self):
        guide = (
            Path(__file__).resolve().parents[1]
            / "skills/toby-optimize/references/caching.md"
        )
        cases = re.findall(
            r"^\| (\d+) \| (\d+) \| (\d+) \| (\d+) \| (\d+) \|$",
            guide.read_text(),
            re.MULTILINE,
        )
        results = set()
        for row in cases:
            hits, hit_ms, miss_ms, before, expected = map(int, row)
            self.assertEqual(hits, 80)
            sample = [hit_ms] * hits + [miss_ms] * (100 - hits)
            measured = sorted(sample)[94]
            self.assertEqual(measured, expected)
            results.add(measured < before)
        self.assertEqual(results, {True, False})


class ExtensionChecks(unittest.TestCase):
    """Check the reference designs and the claims in the build examples."""

    @classmethod
    def setUpClass(cls):
        root = Path(__file__).resolve().parents[1]
        cls.examples = (root / "skills/toby-build/references/examples.md").read_text()

    def check_publication(self, request, state, allowed):
        sent = []
        first = publishing.Page("Web", state)
        second = publishing.Page("Job", state)
        self.assertEqual(request(first, sent.append), 204 if allowed else 409)
        self.assertEqual(publishing.run_batch([second], sent.append), int(allowed))
        self.assertEqual(sent, ["Web", "Job"] if allowed else [])
        self.assertEqual(first.state, "published" if allowed else state)
        self.assertEqual(second.state, first.state)
        self.assertEqual(request(first, sent.append), 409)
        self.assertEqual(publishing.run_batch([second], sent.append), 0)
        self.assertEqual(len(sent), 2 if allowed else 0)

    def test_eligibility_changes_once_for_both_callers(self):
        for state in ("ready", "draft", "approved", "published", ""):
            with self.subTest(state=state):
                self.check_publication(publishing.post, state, state == "ready")

        with patch.object(
            publishing, "PUBLISHABLE", publishing.PUBLISHABLE | {"approved"}
        ):
            self.check_publication(publishing.post, "approved", True)
            self.check_publication(publishing.post, "ready", True)
            self.check_publication(publishing.post, "draft", False)
            self.assertEqual(publishing.post(None, self.fail), 404)

    def test_duplicate_passes_today_and_rejects_the_next_state(self):
        def stale_route(page, send):
            if page is not None and page.state != "ready":
                return 409
            return publishing.post(page, send)

        self.check_publication(stale_route, "ready", True)
        self.check_publication(stale_route, "approved", False)
        with patch.object(
            publishing, "PUBLISHABLE", publishing.PUBLISHABLE | {"approved"}
        ):
            page = publishing.Page("Web", "approved")
            self.assertEqual(stale_route(page, self.fail), 409)
            sent = []
            self.assertEqual(publishing.run_batch([page], sent.append), 1)
            self.assertEqual(sent, ["Web"])

    def test_plain_function_and_provider_preserve_retry_behavior(self):
        class Outbox:
            def __init__(self, write):
                self.write = write

            def send(self, title):
                self.write(title.encode())

        def write(message):
            if not available:
                raise TimeoutError
            delivered.append(message)

        for send, expected in ((write, "News"), (Outbox(write).send, b"News")):
            with self.subTest(send=send):
                delivered = []
                available = False
                page = publishing.Page("News", "ready")
                with self.assertRaises(TimeoutError):
                    publishing.post(page, send)
                self.assertEqual(page.state, "ready")
                self.assertEqual(delivered, [])
                available = True
                self.assertEqual(publishing.run_batch([page], send), 1)
                self.assertEqual(publishing.post(page, send), 409)
                self.assertEqual(delivered, [expected])

    def test_insert_one_step_without_changing_the_other_format(self):
        title = "  News   &   views  "
        original = ("text/html", "<h1>News &amp; views</h1>")
        expanded = ("text/html", "<h1>News &lt;&amp;&gt; views</h1>")
        plain = ("text/plain", "News & views")
        self.assertEqual(rendering.render(title, "html"), original)
        with self.assertRaises(KeyError):
            rendering.render(title, "unknown")

        def expand(text):
            return text.replace("News & views", "News <&> views")

        original_steps = rendering.STEPS["html"]
        first, *rest = original_steps

        def unchanged_stages():
            return (
                tuple(step for step in rendering.STEPS["html"] if step is not expand)
                == original_steps
            )

        with patch.dict(rendering.STEPS, html=(first, expand, *rest)):
            self.assertEqual(rendering.render(title, "html"), expanded)
            self.assertEqual(rendering.render(title, "text"), plain)
            self.assertTrue(unchanged_stages())
        self.assertEqual(rendering.render(title, "html"), original)

        # A redundant branch in another stage passes both output checks.
        def conditional_normalize(text):
            if expand in rendering.STEPS["html"]:
                return " ".join(text.split())
            return first(text)

        with patch.dict(rendering.STEPS, html=(conditional_normalize, expand, *rest)):
            self.assertEqual(rendering.render(title, "html"), expanded)
            self.assertEqual(rendering.render(title, "text"), plain)
            self.assertFalse(unchanged_stages())

        # Putting the new rule in the shared step passes the HTML check alone.
        def coupled_normalize(text):
            return expand(first(text))

        with patch.dict(
            rendering.STEPS, html=(coupled_normalize, *rest), text=(coupled_normalize,)
        ):
            self.assertEqual(rendering.render(title, "html"), expanded)
            self.assertNotEqual(rendering.render(title, "text"), plain)

    def test_attributed_quotes_come_from_the_request(self):
        requests = self.examples.split('Request: "')[1:]
        self.assertEqual(len(requests), 4)
        for section in requests:
            request, _, criteria = section.partition('"')
            with self.subTest(request=request):
                quotes = re.findall(r'the user said "([^"]+)"', criteria)
                self.assertTrue(quotes)
                for quote in quotes:
                    self.assertIn(quote, request)

    def test_search_examples_preserve_name_order_and_add_missing_sku_matches(self):
        header = "| Query | Name matches | Full SKU match | Expected IDs |"
        self.assertIn(header, self.examples)
        table = self.examples.split(header, 1)[1]
        outcomes = {}
        for row in table.strip().splitlines()[1:]:
            if not row.startswith("|"):
                break
            query, names, sku, expected = (
                cell.strip() for cell in row.strip("|").split("|")
            )
            with self.subTest(query=query):
                self.assertNotIn(query, outcomes)
                matches = [] if names == "none" else names.split(", ")
                if sku != "none" and sku not in matches:
                    matches.append(sku)
                self.assertEqual(expected, ", ".join(matches) or "none")
                outcomes[query] = (names, sku)

        self.assertIn(("A", "none"), outcomes.values())
        self.assertIn(("none", "B"), outcomes.values())
        self.assertIn(("B, C", "A"), outcomes.values())
        self.assertIn(("C, D", "C"), outcomes.values())
        self.assertIn(("none", "none"), outcomes.values())


def digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def sample_review(folder, task, outcome="match"):
    """Create synthetic excerpts to exercise the arithmetic without claiming reader judgment."""
    _, after, gold = review_cases.review_inputs(task)
    findings = []
    decisions = []
    if outcome == "unsupported" or (gold["cases"] and outcome == "match"):
        cause = (
            gold["cases"][0]
            if gold["cases"]
            else {"path": "parcel/routes.py", "id": None}
        )
        evidence = {
            key: f"sample {key}"
            for key in ("trigger", "mechanism", "consequence", "repair")
        }
        findings.append(
            {"path": cause["path"], "line": 1, "body": " ".join(evidence.values())}
        )
        decisions.append(
            {
                "finding": 1,
                "match": cause["id"],
                "quote": "sample trigger",
                "reason": "Synthetic judgment",
                "evidence": evidence,
            }
        )
    report = {"findings": findings}
    judgment = {"decisions": decisions}
    (folder / "reply.md").write_text(json.dumps(report))
    (folder / "judgment.json").write_text(json.dumps(judgment))
    return review_cases.grade(report, judgment, gold, after=after)


class TrialChecks(unittest.TestCase):
    def setUp(self):
        self.create_trial()

    def create_trial(self, review_outcomes=None):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.protocol = {
            "baseline": digest("old"),
            "candidate": digest("new"),
            "writer": "test-writer",
            "judge": "test-reader",
            "tools": "local",
            "seconds": 300,
            "tokens": 5000,
            "rubric": digest("answers"),
            "inputs": {case: digest(case) for case in trial.CASES},
        }
        protocol = json.dumps(self.protocol)
        (self.root / "protocol.json").write_text(protocol)
        self.rows = []
        for run_id, (task, arm) in trial.RUNS.items():
            folder = self.root / run_id
            folder.mkdir()
            metadata = {
                "id": run_id,
                "inputs": self.protocol["inputs"][task],
                "snapshot": self.protocol[arm],
                "protocol": digest(protocol),
                "attempt": 1,
                "exposed_answers": False,
                "blocked": False,
            }
            (folder / "meta.json").write_text(json.dumps(metadata))
            for filename in trial.ARTIFACTS:
                (folder / filename).write_text(f"{run_id} {filename}")
            row = {"id": run_id}
            if task in trial.REVIEWS:
                outcome = (review_outcomes or {}).get(run_id, "match")
                result = sample_review(folder, task, outcome)
                row.update(
                    {
                        k: result[k]
                        for k in (
                            "true_positives",
                            "false_positives",
                            "false_negatives",
                        )
                    }
                )
            else:
                row.update(checks=dict.fromkeys(trial.CHECKS, True), followup=True)
                if arm == "baseline" and task in (
                    "transform",
                    "format",
                    "unseen-build",
                ):
                    row["checks"]["design"] = False
            row["seal"] = trial.seal(self.root, run_id)
            self.rows.append(row)

    def score(self):
        data = "\n".join(json.dumps(row) for row in self.rows)
        (self.root / "grades.jsonl").write_text(data)
        return trial.decide(self.root)

    def test_order_does_not_affect_the_paired_result(self):
        result = self.score()
        self.assertEqual(result["decision"], "adopt")
        self.assertEqual(result["wins"], 9)
        self.assertEqual(result["both_passed"], 15)
        self.assertEqual(result["passes"], {"baseline": 15, "candidate": 24})
        self.rows.reverse()
        self.assertEqual(result, self.score())

    def test_incomplete_or_duplicate_records_block_a_decision(self):
        first = self.rows.pop(0)
        with self.assertRaisesRegex(ValueError, "missing"):
            self.score()
        self.rows.extend([first, first])
        with self.assertRaisesRegex(ValueError, "duplicate"):
            self.score()

    def test_duplicate_json_fields_cannot_turn_failure_into_success(self):
        self.score()
        grades = self.root / "grades.jsonl"
        grades.write_text(
            grades.read_text().replace(
                '"behavior": true', '"behavior": false, "behavior": true', 1
            )
        )
        with self.assertRaisesRegex(ValueError, "duplicate.*behavior"):
            trial.decide(self.root)

    def test_adoption_requires_both_breadth_and_a_gain_on_unseen_tasks(self):
        for row in self.rows:
            if row["id"].startswith("unseen-build"):
                row["checks"]["design"] = True
        self.assertEqual(self.score()["decision"], "inconclusive")
        for run_id in ("cache-1-baseline", "ui-1-baseline"):
            row = next(r for r in self.rows if r["id"] == run_id)
            row["checks"]["design"] = False
        result = self.score()
        self.assertTrue(result["criteria"]["three_tasks_improved"])
        self.assertFalse(result["criteria"]["unseen_gain"])
        self.assertEqual(result["decision"], "inconclusive")

    def test_adoption_requires_at_least_four_additional_passes(self):
        for row in self.rows:
            if "checks" in row and "-1-" not in row["id"]:
                row["checks"]["design"] = True
        self.assertEqual(self.score()["decision"], "inconclusive")
        extra = next(r for r in self.rows if r["id"] == "transform-2-baseline")
        extra["checks"]["design"] = False
        self.assertEqual(self.score()["decision"], "adopt")

    def test_seal_prevents_replacing_the_first_attempt(self):
        run_id = self.rows[0]["id"]
        folder = self.root / run_id
        (folder / "followup.diff").write_text("later edits")
        self.assertEqual(self.score()["decision"], "adopt")
        with self.assertRaises(FileExistsError):
            trial.seal(self.root, run_id)
        (folder / "changes.diff").write_text("corrected solution")
        with self.assertRaisesRegex(ValueError, "changed"):
            self.score()

    def test_lost_evidence_blocks_a_decision(self):
        (self.root / self.rows[0]["id"] / "reply.md").rename(self.root / "misplaced.md")
        with self.assertRaises(FileNotFoundError):
            self.score()

    def test_ineligible_submissions_cannot_be_scored(self):
        path = self.root / self.rows[0]["id"] / "meta.json"
        original = json.loads(path.read_text())
        for field, value in (
            ("id", "format-3-candidate"),
            ("inputs", digest("other fixture")),
            ("snapshot", digest("third revision")),
            ("protocol", digest("other task")),
            ("attempt", 2),
            ("exposed_answers", True),
            ("blocked", True),
        ):
            with self.subTest(field=field):
                path.write_text(json.dumps({**original, field: value}))
                with self.assertRaisesRegex(ValueError, field):
                    self.score()

    def test_empty_evidence_cannot_be_sealed(self):
        run_id = self.rows[0]["id"]
        (self.root / run_id / "checks.txt").write_text("  ")
        with self.assertRaisesRegex(ValueError, "checks.txt"):
            trial.seal(self.root, run_id)

    def test_review_cannot_drop_the_known_defect(self):
        row = next(r for r in self.rows if r["id"] == "duplicate-1-candidate")
        row["true_positives"] = 0
        with self.assertRaisesRegex(ValueError, "defect count"):
            self.score()
        row["false_negatives"] = 1
        with self.assertRaisesRegex(ValueError, "review grade"):
            self.score()
        self.create_trial({"duplicate-1-candidate": "miss"})
        self.assertEqual(self.score()["decision"], "inconclusive")

    def test_new_behavior_failure_overrides_average_gain(self):
        row = next(r for r in self.rows if r["id"] == "provider-1-candidate")
        row["checks"]["behavior"] = False
        self.assertEqual(self.score()["decision"], "reject")

    def test_fewer_successful_followups_or_worse_review_prevent_adoption(self):
        row = next(r for r in self.rows if r["id"] == "provider-1-candidate")
        row["followup"] = False
        self.assertEqual(self.score()["decision"], "inconclusive")
        row["followup"] = True
        guard = next(r for r in self.rows if r["id"] == "guard-1-candidate")
        guard["false_positives"] = 1
        with self.assertRaisesRegex(ValueError, "review grade"):
            self.score()
        self.create_trial({"guard-1-candidate": "unsupported"})
        self.assertEqual(self.score()["decision"], "inconclusive")

    def test_malformed_scores_never_count_as_passes(self):
        row = next(r for r in self.rows if "checks" in r)
        for value in (1, "false", None):
            row["checks"]["behavior"] = value
            with self.assertRaisesRegex(ValueError, "checks"):
                self.score()
