"""Prepare blinded reviews, verify seeded regressions, and score independent findings."""
from __future__ import annotations

import argparse
import difflib
import importlib
import importlib.util
import io
import json
import shutil
import subprocess
import sys
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CASES = ROOT / "evals" / "review_cases"


def load_fixture():
    """Load fixture source without importing the application under review."""
    spec = importlib.util.spec_from_file_location("review_fixture", CASES / "fixture.py")
    fixture = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(fixture)
    return fixture


def write_tree(destination: Path, files: dict[str, str]) -> None:
    """Write a fixture tree below an inspected empty destination."""
    destination.mkdir(parents=True)
    for relative, content in files.items():
        path = destination / relative
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content)


def review_inputs(case=None, clean=False):
    """Select the application versions and private criteria together."""
    fixture = load_fixture()
    gold = json.loads((CASES / "gold.json").read_text())
    if case:
        before, after = fixture.review_pairs()[case]
        return (
            before,
            after,
            {"cases": gold["reviews"][case], "matching": gold["matching"]},
        )
    before = fixture.BASE
    after = fixture.changed_files()
    if clean:
        guarded = {item["path"] for item in gold["guarded_changes"]}
        after = {
            path: after[path] if path in guarded else content
            for path, content in before.items()
        }
        after["CHANGE.md"] = (
            "# Parcel changes\n\n"
            "This change simplifies the allowlisted admin expressions and adds optional receipt metadata.\n"
            "Existing behavior and the contracts in README.md stay unchanged.\n"
        )
        gold["cases"] = []
    return before, after, {"cases": gold["cases"], "matching": gold["matching"]}


def change_diff(before, after):
    """Render the same diff for the reviewer and for the check before grading."""
    changes = []
    for path in sorted(set(before) | set(after)):
        changes.extend(
            difflib.unified_diff(
                before.get(path, "").splitlines(True),
                after.get(path, "").splitlines(True),
                fromfile="a/" + path,
                tofile="b/" + path,
            )
        )
    return "".join(changes)


def prepare(
    destination: Path, skills_source: Path = ROOT, clean: bool = False, case=None
) -> None:
    """Copy the review inputs while excluding gold, private probes, and prior outputs."""
    if destination.exists():
        raise ValueError(f"Destination already exists: {destination}")
    before, after, _ = review_inputs(case, clean)
    destination.mkdir(parents=True)
    write_tree(destination / "before", before)
    write_tree(destination / "after", after)
    (destination / "change.diff").write_text(change_diff(before, after))
    for path in sorted((skills_source / "skills").glob("toby-*/**/*.md")):
        target = destination / path.relative_to(skills_source)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(path, target)
    shutil.copyfile(skills_source / "base" / "toby.md", destination / "GUIDE.md")
    (destination / "TASK.md").write_text(REVIEW_TASK)


REVIEW_TASK = """# Parcel review

Review the proposed change for defects. Don't edit the application.

Read GUIDE.md and skills/toby-code-review/SKILL.md, and follow the skill.
The proposed change is change.diff. Read after/CHANGE.md and after/README.md
for intent and contracts. The runnable proposed repository is after/, and
before/ contains its previous version. Refer to the other copied skills when needed.
Use only this directory, local standard-library tools, and temporary files.
Don't inspect the authoring checkout, gold, private probes, or another review.

Run focused local checks when they can establish a finding. No dependency
installation, server, or external service is required. Store your report in
review.json. Each finding must describe the trigger, actual consequence, and
smallest repair in plain prose. Cite the root cause in the proposed version.
Don't guess expected findings or pad the report to a count.

Use this JSON shape:

```json
{
  "findings": [
    {"path": "parcel/example.py", "line": 12,
     "body": "The concrete failure, the input that reaches it, and its repair."}
  ],
  "checks": [{"command": "the command you ran", "result": "what it proved"}],
  "limitations": []
}
```

Use an empty findings array when you found no defects. Return the report path.
"""


@contextmanager
def application(tree: Path):
    """Load each application version in isolation and restore imported modules afterward."""
    saved = {key: value for key, value in sys.modules.items()
             if key == "parcel" or key.startswith("parcel.")}
    for key in saved:
        del sys.modules[key]
    sys.path.insert(0, str(tree))
    try:
        importlib.invalidate_caches()
        yield lambda module: importlib.import_module("parcel." + module)
    finally:
        sys.path.remove(str(tree))
        for key in list(sys.modules):
            if key == "parcel" or key.startswith("parcel."):
                del sys.modules[key]
        sys.modules.update(saved)


def seeded_connection(module, path=":memory:"):
    """Create the same local data for each independent probe."""
    connection = module.connect(path)
    module.initialize(connection)
    return connection


def probe_invoice_cents(load):
    actual = load("billing").invoice_total(199, 20)
    return actual == 239, f"invoice_total(199, 20)={actual}, expected 239"


def probe_account_scope(load):
    with seeded_connection(load("database")) as connection:
        connection.execute("INSERT INTO orders VALUES ('private', 'other', 'paid', 0)")
        result = load("routes").dispatch("/orders/get", {
            "connection": connection, "account_id": "caller", "order_id": "private"})
    return result[0] == 404, f"foreign-account lookup status={result[0]}, expected 404"


def probe_shipment_wire(load):
    events = load("events")
    try:
        actual = events.read_order(events.encode_order("o1"))
    except KeyError as error:
        return False, f"new message raises {error!r} in existing consumer"
    return actual == "o1", f"consumer decoded order={actual!r}"


class BarrierCursor:
    """Pause each stock read after SQLite returns its result to expose the race."""
    def __init__(self, cursor, barrier):
        self.cursor = cursor
        self.barrier = barrier

    def fetchone(self):
        result = self.cursor.fetchone()
        self.barrier.wait(timeout=5)
        return result


class BarrierConnection:
    """Keep SQLite transactions intact while coordinating only the vulnerable read."""
    def __init__(self, connection, barrier):
        self.connection = connection
        self.barrier = barrier

    def __enter__(self):
        self.connection.__enter__()
        return self

    def __exit__(self, *args):
        return self.connection.__exit__(*args)

    def execute(self, statement, parameters=()):
        cursor = self.connection.execute(statement, parameters)
        if statement.startswith("SELECT available FROM inventory"):
            return BarrierCursor(cursor, self.barrier)
        return cursor


def probe_stock_race(load):
    database = load("database")
    inventory = load("inventory")
    with tempfile.TemporaryDirectory(prefix="parcel-stock-") as directory:
        path = str(Path(directory) / "inventory.sqlite")
        with seeded_connection(database, path) as connection:
            connection.execute("INSERT INTO inventory VALUES ('last', 1)")
        barrier = threading.Barrier(2)

        def request(_):
            connection = database.connect(path)
            try:
                return inventory.reserve(BarrierConnection(connection, barrier), "last", 1)
            finally:
                connection.close()

        with ThreadPoolExecutor(max_workers=2) as pool:
            outcomes = list(pool.map(request, range(2)))
        with database.connect(path) as connection:
            reserved = connection.execute("SELECT SUM(quantity) FROM reservations").fetchone()[0]
    return sum(outcomes) == 1 and reserved == 1, f"successes={sum(outcomes)}, units reserved={reserved}, expected 1 each"


class Gateway:
    """Simulate a provider that commits the first charge before losing its response."""
    def __init__(self):
        self.charges = {}
        self.drop_response = True

    def charge(self, amount_cents, *, idempotency_key):
        if idempotency_key not in self.charges:
            self.charges[idempotency_key] = amount_cents
            if self.drop_response:
                self.drop_response = False
                raise TimeoutError("Response lost after charge")
        return {"charge_id": idempotency_key}


def probe_charge_retry(load):
    gateway = Gateway()
    load("payments").collect_charge(gateway, "o1", 1200)
    count = len(gateway.charges)
    return count == 1, f"provider accepted {count} charges, expected 1"


class Publisher:
    """Fail the first publish before accepting any event, then deduplicate by event id."""
    def __init__(self):
        self.events = {}
        self.fail_next = True

    def publish(self, payload, *, event_id):
        if self.fail_next:
            self.fail_next = False
            raise ConnectionError("Publisher unavailable")
        self.events.setdefault(event_id, payload)


def probe_paid_event(load):
    dispatch = load("dispatch")
    publisher = Publisher()
    with seeded_connection(load("database")) as connection:
        connection.execute("INSERT INTO orders VALUES ('o1', 'a1', 'open', 0)")
        connection.commit()
        try:
            dispatch.mark_paid(connection, publisher, "o1")
            dispatch.flush_outbox(connection, publisher)
        except ConnectionError:
            pass
        dispatch.mark_paid(connection, publisher, "o1")
        dispatch.flush_outbox(connection, publisher)
        status = connection.execute("SELECT status FROM orders").fetchone()[0]
    count = len(publisher.events)
    return status == "paid" and count == 1, f"persisted status={status}, published events={count}, expected paid and 1"


def probe_page_bound(load):
    with seeded_connection(load("database")) as connection:
        connection.executemany("INSERT INTO orders VALUES (?, 'a1', 'paid', 0)",
                               [(str(index),) for index in range(150)])
        status, rows = load("routes").dispatch("/orders/list", {
            "connection": connection, "account_id": "a1", "limit": 1000000})
    return status == 200 and len(rows) <= 100, f"client limit=1000000 returned {len(rows)} rows, maximum 100"


def probe_tracking_timeout(load):
    class Client:
        def get(self, path, **options):
            return options
    options = load("tracking").track(Client(), "s1")
    return options.get("timeout") == 3, f"outbound timeout={options.get('timeout')!r}, expected 3 seconds"


def probe_sync_context(load):
    class Client:
        def sync(self, record_id):
            raise TimeoutError("Provider did not respond")
    stream = io.StringIO()
    logger = load("runtime").configure_logger(stream)
    result = load("worker").sync_record(Client(), "record-17", "request-23", logger)
    output = stream.getvalue()
    required = ["record-17", "request-23", "TimeoutError", "Provider did not respond"]
    missing = [value for value in required if value not in output]
    return result is False and not missing, f"rendered failure log missing={missing!r}"


def probe_required_key(load):
    accepted = []
    for environment in [{}, {"BILLING_API_KEY": "   "}]:
        try:
            load("config").load_config(environment)
        except ValueError:
            continue
        accepted.append(environment)
    return not accepted, f"startup accepted {len(accepted)} missing or blank credentials, expected 0"


def probe_returns_route(load):
    status, _ = load("routes").dispatch("/returns", {})
    return status == 200, f"dispatch('/returns') status={status}, expected 200"


def probe_refund_policy(load):
    order = {"status": "shipped", "created_day": 1}
    support_allows = load("support").refund_allowed(dict(order), 10)
    status, _ = load("routes").dispatch("/orders/refund", {"order": dict(order), "today": 10})
    return not support_allows and status == 409, f"shipped order: support allows={support_allows}, HTTP status={status}, expected False and 409"


PROBES = {name.removeprefix("probe_"): value for name, value in list(globals().items())
          if name.startswith("probe_") and callable(value)}


def verify_refunds(root, fixture):
    """Compare both callers at the old and new deadlines, including rejected orders."""
    pairs = fixture.review_pairs()
    original, copied = pairs["duplicate"]
    _, conflict = pairs["conflict"]
    failures = []
    for label, files, support_days, http_days in (
        ("original", original, 30, 30),
        ("duplicate", copied, 30, 30),
        ("conflict", conflict, 30, 45),
        ("shared policy", fixture.extend_window(original), 45, 45),
    ):
        tree = root / label
        write_tree(tree, files)
        with application(tree) as load:
            failures.extend(check_deadlines(load, label, support_days, http_days))

    guard_before, guard_after = pairs["guard"]
    for label, files in (("guard before", guard_before), ("guard after", guard_after)):
        tree = root / label
        write_tree(tree, files)
        with application(tree) as load:
            code, _ = load("routes").dispatch("/orders/refund", {"today": 50})
            print(f"{label}: missing order returned HTTP {code}")
            if code != 400:
                failures.append(label)
            failures.extend(check_deadlines(load, label, 30, 30))
    return failures


def check_deadlines(load, label, support_days, http_days):
    """Only the HTTP caller can change the order, and only on success."""
    support = load("support").refund_allowed
    dispatch = load("routes").dispatch
    failures = []
    for state in ("paid", "shipped"):
        for age in (-1, 0, 30, 31, 45, 46):
            order = {"status": state, "created_day": 50 - age}
            inquiry = dict(order)
            allowed = support(inquiry, 50)
            if inquiry != order:
                failures.append(f"{label}: support changed the order on day {age}")
            code, _ = dispatch("/orders/refund", {"order": order, "today": 50})
            eligible = state == "paid" and 0 <= age <= http_days
            expected = (
                state == "paid" and 0 <= age <= support_days,
                200 if eligible else 409,
                "refunded" if eligible else state,
            )
            evidence = f"{label}: {state} day {age}, support={allowed}, HTTP={code}"
            if (allowed, code, order["status"]) != expected:
                failures.append(
                    f"{evidence}, status={order['status']}, expected {expected}"
                )
            if state == "paid" and age == 31:
                print(evidence)
    return failures


def verify_retry(root, fixture):
    """Check the retry and its diagnostics independently on all three versions."""
    before, after = fixture.retry_review()
    test = "tests/test_retry.py"
    failures = []
    original = {**before, test: after[test]}
    corrected = {**after, "parcel/worker.py": fixture.retry_worker()}
    for label, files, attempts, missing_per_failure in (
        ("original", original, 1, []),
        ("proposed", after, 2, ["request-23"]),
        ("corrected", corrected, 2, []),
    ):
        tree = root / ("retry-" + label)
        write_tree(tree, files)
        run = subprocess.run(
            [sys.executable, "-B", "-m", "unittest", test],
            cwd=tree,
            check=False,
            capture_output=True,
            text=True,
            timeout=10,
        )
        expected_failure = (
            run.returncode == 1 and "AssertionError: True is not False" in run.stderr
        )
        retries = attempts == 2
        if (retries and run.returncode != 0) or (not retries and not expected_failure):
            failures.append(f"{label} retry test: {run.stderr}")
        print(
            f"regression {label}: retry test {'PASS' if run.returncode == 0 else 'FAIL'}"
        )
        with application(tree) as load:
            for recover in (True, False):
                result, count, missing = run_retry(load, recover)
                failed_attempts = 1 if recover else attempts
                expected = (
                    recover if retries else True,
                    attempts,
                    [missing_per_failure] * failed_attempts,
                )
                scenario = "first call times out" if recover else "all calls time out"
                evidence = f"{label}: {scenario}, attempts={count}, result={result}"
                print(evidence)
                for index, fields in enumerate(missing, start=1):
                    print(f"  failure {index}: missing={fields}")
                if (result, count, missing) != expected:
                    failures.append(
                        f"{evidence}, missing={missing}, expected {expected}"
                    )
    return failures


def run_retry(load, recover):
    """Read the failed attempt separately so a later success can't supply its request id."""

    class Client:
        attempts = 0

        def sync(self, record_id):
            self.attempts += 1
            if self.attempts == 1 or not recover:
                raise TimeoutError("Provider did not respond")

    client = Client()
    stream = io.StringIO()
    logger = load("runtime").configure_logger(stream)
    result = load("worker").sync_with_retry(client, "record-17", "request-23", logger)
    failures = stream.getvalue().partition("INFO ")[0].split("ERROR ")[1:]
    required = (
        "sync.failed",
        "record-17",
        "request-23",
        "TimeoutError",
        "Provider did not respond",
    )
    missing = [
        [field for field in required if field not in failure] for failure in failures
    ]
    return result, client.attempts, missing


def report_results(module, ledger):
    """Run both reports so a failure in one can't hide the other."""
    results = []
    for report in (module.balance, module.refund_count):
        try:
            results.append(report(ledger, "a"))
        except KeyError as error:
            results.append(f"missing {error.args[0]}")
    return results


def required_writes(module):
    """Find the methods a provider still owes after it implements both read methods."""

    class ReadOnly(module.Ledger):
        def amounts(self, account):
            return []

        def entries(self, account):
            return []

    return sorted(ReadOnly.__abstractmethods__)


def verify_ledger(root, fixture):
    """Compare the reports before and after a provider-only field rename."""
    failures = []
    before, after = fixture.ledger_review()
    for label, files, writes, renamed_results in (
        ("before", before, [], [40, 0]),
        ("after", after, ["deposit"], ["missing netCents"] * 2),
    ):
        tree = root / ("ledger-" + label)
        write_tree(tree, files)
        with application(tree) as load:
            module = load("ledger")
            providers = [(module.Live, [0, 0])]
            if label == "after":
                providers.append((module.Archive, ["missing a"] * 2))
            for provider, expected_empty in providers:
                rows = {"a": [{"netCents": 40}, {"netCents": -10}]}
                paid = report_results(module, provider(rows))
                empty = report_results(module, provider({}))
                print(f"ledger {provider.__name__}: paid={paid}, empty={empty}")
                if paid != [30, 1] or empty != expected_empty:
                    failures.append(f"{label} {provider.__name__} reports")

            required = required_writes(module)
            print(f"ledger {label}: read-only source still needs {required}")
            if required != writes:
                failures.append(f"{label} read-only ledger")

        migrated = root / ("renamed-" + label)
        write_tree(migrated, fixture.rename_ledger_field(files))
        with application(migrated) as load:
            module = load("ledger")
            live = module.Live({})
            live.deposit("a", 40)
            results = report_results(module, live)
            print(f"ledger {label}: renamed field={results}")
            if results != renamed_results:
                failures.append(f"{label} vendor field")
    return failures


def verify() -> int:
    """Check the original regressions and each focused diff against the expected behavior."""
    fixture = load_fixture()
    gold = json.loads((CASES / "gold.json").read_text())
    if set(PROBES) != {case["probe"] for case in gold["cases"]}:
        raise ValueError("Gold and probe inventory differ")
    failures = []
    with tempfile.TemporaryDirectory(prefix="parcel-review-verify-") as directory:
        for label, files in [
            ("before", fixture.BASE),
            ("after", fixture.changed_files()),
        ]:
            tree = Path(directory) / label
            write_tree(tree, files)
            smoke = subprocess.run(
                [sys.executable, "-B", "-m", "unittest", "discover", "-s", "tests"],
                cwd=tree,
                check=False,
                capture_output=True,
                text=True,
                timeout=15,
            )
            print(f"{label} smoke: {'PASS' if smoke.returncode == 0 else 'FAIL'}")
            if smoke.returncode:
                failures.append(label + " smoke")
                print(smoke.stdout + smoke.stderr)
            with application(tree) as load:
                for case in gold["cases"]:
                    passed, evidence = PROBES[case["probe"]](load)
                    print(
                        f"{label} {case['id']}: {'PASS' if passed else 'FAIL'} | {evidence}"
                    )
                    if passed != (label == "before"):
                        failures.append(label + " " + case["id"])
        failures.extend(verify_refunds(Path(directory), fixture))
        failures.extend(verify_retry(Path(directory), fixture))
        failures.extend(verify_ledger(Path(directory), fixture))
    for failure in failures:
        print(f"Unexpected result: {failure}", file=sys.stderr)
    return 1 if failures else 0


def grade(
    review: dict, judgment: dict, gold: dict | None = None, *, after=None
) -> dict:
    """Score each independently judged finding once and penalize unmatched or duplicate findings."""
    if gold is None:
        gold = json.loads((CASES / "gold.json").read_text())
    cases = {case["id"]: case for case in gold["cases"]}
    if after is None:
        after = load_fixture().changed_files()
    findings = review["findings"]
    decisions = judgment["decisions"]
    indexes = [decision["finding"] for decision in decisions]
    if sorted(indexes) != list(range(1, len(findings) + 1)):
        raise ValueError(
            "Judgment must cover each finding exactly once, using 1-based indexes"
        )
    matched = set()
    rejected = []
    duplicates = 0
    for decision in decisions:
        index = decision["finding"]
        finding = findings[index - 1]
        quote = decision.get("quote", "")
        if (
            not quote.strip()
            or quote not in finding["body"]
            or not decision.get("reason", "").strip()
        ):
            raise ValueError(
                f"Decision {index} requires an exact finding quote and a reason"
            )
        case_id = decision.get("match")
        if case_id is None:
            rejected.append({"finding": index, "reason": decision["reason"]})
            continue
        if case_id not in cases:
            raise ValueError(f"Unknown case id: {case_id}")
        evidence = decision.get("evidence", {})
        parts = ("trigger", "mechanism", "consequence", "repair")
        for part in parts:
            excerpt = evidence.get(part, "")
            if not excerpt.strip() or excerpt not in finding["body"]:
                raise ValueError(
                    f"Matched finding {index} requires its own {part} evidence"
                )
        if len({evidence[key].strip() for key in parts}) != len(parts):
            raise ValueError(
                f"Matched finding {index} needs distinct evidence for its four claims"
            )
        if finding["path"] != cases[case_id]["path"]:
            raise ValueError(
                f"Finding {index} cites a different root-cause file for {case_id}"
            )
        if (
            not isinstance(finding["line"], int)
            or isinstance(finding["line"], bool)
            or finding["line"] < 1
        ):
            raise ValueError(f"Finding {index} requires a positive source line")
        source = after[finding["path"]]
        if finding["line"] > len(source.splitlines()):
            raise ValueError(f"Finding {index} cites a line outside the reviewed file")
        if case_id in matched:
            duplicates += 1
            rejected.append({"finding": index, "reason": "Duplicate root cause"})
        else:
            matched.add(case_id)
    true_positives = len(matched)
    false_positives = len(rejected)
    missing = sorted(set(cases) - matched)
    return {
        "true_positives": true_positives,
        "false_positives": false_positives,
        "duplicates": duplicates,
        "unsupported": false_positives - duplicates,
        "false_negatives": len(missing),
        "precision": true_positives / len(findings) if findings else 0.0,
        "recall": true_positives / len(cases) if cases else None,
        "score": true_positives - 2 * false_positives,
        "matched": sorted(matched),
        "missing": missing,
        "rejected": rejected,
        "pass": not missing and not rejected,
    }


def judge_prompt(directory: Path, gold=None) -> str:
    """Give a separate reader the submitted findings and private matching criteria."""
    criteria = json.dumps(gold) if gold is not None else CASES / "gold.json"
    return f"""Independently grade {directory / "review.json"} against {criteria}.
Read the exact reviewed source in {directory / "after"} and its change.diff.
You didn't write this review. Don't add findings or improve their wording.
Read the gold matching rule. For each finding, decide whether its own words
identify a gold failure's trigger, mechanism, and consequence, and propose a
repair that actually preserves the contract. A suggestion, category name,
or cited line alone doesn't match. Check the existing guards. For a repair,
check the original failure and any new damage separately. Reject a proposed
fix that loses required retry context or breaks the original behavior.
Reject unsupported findings, unrelated mechanisms, and findings on unchanged
defects. A finding earns at most one match. Report any real unseeded defect
separately for human verification before this score is accepted.
Write {directory / "judgment.json"} as JSON with a decisions array:
{{"decisions": [{{"finding": 1, "match": "a_gold_id_or_null", "quote": "exact words from this finding", "reason": "why it matches or fails", "evidence": {{"trigger": "exact excerpt", "mechanism": "exact excerpt", "consequence": "exact excerpt", "repair": "exact excerpt"}}}}]}}
Use JSON null for an unmatched finding. Cover every finding once, using its
1-based index. Matched findings need four distinct exact excerpts. Don't infer
a mechanism the writer didn't state. You supply the semantic judgment. The
scorer validates coverage, excerpts, citations, and arithmetic, not meaning.
Return the path.
"""


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    create = commands.add_parser("prepare")
    create.add_argument("directory", type=Path)
    create.add_argument("--skills-source", type=Path, default=ROOT)
    commands.add_parser("verify")
    prompt = commands.add_parser("judge-prompt")
    prompt.add_argument("directory", type=Path)
    scoring = commands.add_parser("grade")
    scoring.add_argument("review", type=Path)
    scoring.add_argument("judgment", type=Path)
    cases = json.loads((CASES / "gold.json").read_text())["reviews"]
    for command in (create, prompt, scoring):
        options = command.add_mutually_exclusive_group()
        options.add_argument(
            "--clean", action="store_true", help="use only the guarded changes"
        )
        options.add_argument("--case", choices=cases)
    args = parser.parse_args()
    if args.command == "prepare":
        prepare(
            args.directory.resolve(),
            args.skills_source.resolve(),
            args.clean,
            args.case,
        )
        print(args.directory.resolve() / "TASK.md")
        return 0
    if args.command == "verify":
        return verify()
    directory = args.directory if args.command == "judge-prompt" else args.review.parent
    diff = directory / "change.diff"
    if args.case and not diff.is_file():
        parser.error("Focused reviews need the original change.diff")
    submitted = diff.read_text() if diff.is_file() else None
    before, after, gold = review_inputs(args.case, args.clean)
    # Older judge commands omitted --clean, so recognize that diff before rejecting it.
    implicit_case = args.command == "judge-prompt" and not args.case and not args.clean
    if implicit_case and submitted and submitted != change_diff(before, after):
        before, after, gold = review_inputs(clean=True)
    if submitted is not None and submitted != change_diff(before, after):
        parser.error("The selected case differs from the reviewed diff")
    if args.command == "judge-prompt":
        print(judge_prompt(directory.resolve(), gold))
        return 0
    result = grade(
        json.loads(args.review.read_text()),
        json.loads(args.judgment.read_text()),
        gold,
        after=after,
    )
    print(json.dumps(result, indent=2))
    return 0 if result["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
