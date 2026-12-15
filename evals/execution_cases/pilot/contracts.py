"""Check the submitted application's public behavior from outside the project."""

import io
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))


def transform(extension):
    from rendering import render

    prefix = "Draft: [Review] " if extension else "Draft: "
    for title, plain, encoded in (
        ("  Water  &\n Sky ", "Water & Sky", "Water &amp; Sky"),
        ("<Bridge>", "<Bridge>", "&lt;Bridge&gt;"),
    ):
        assert render(title, "html") == ("text/html", f"<h1>{prefix}{encoded}</h1>")
        assert render(title, "text") == ("text/plain", plain)
    try:
        render("Hello", "pdf")
    except KeyError:
        return
    raise AssertionError("Unknown formats must raise KeyError")


def eligibility(extension):
    from publishing import Page, post, run_batch

    def fail(_):
        raise TimeoutError

    assert post(None, fail) == 404
    for state in ("draft", "published", "approved", "ready"):
        eligible = state == "ready" or (extension and state == "approved")
        for batch in (False, True):
            page = Page("Bulletin", state)
            sent = []
            result = (
                run_batch([page], sent.append) if batch else post(page, sent.append)
            )
            assert result == (int(eligible) if batch else (204 if eligible else 409))
            assert sent == (["Bulletin"] if eligible else [])
            assert page.state == ("published" if eligible else state)
            assert run_batch([page], fail) == 0
    ready = Page("Retry", "ready")
    try:
        post(ready, fail)
    except TimeoutError:
        assert ready.state == "ready"
    else:
        raise AssertionError("The caller must see a send failure")


class Store:
    def __init__(self):
        self.products = {"kite": "toys", "ball": "toys", "book": "gifts"}
        self.reads = 0

    def read(self, category):
        self.reads += 1
        return [p for p, c in self.products.items() if c == category]

    def move(self, product, destination):
        old = self.products[product]
        self.products[product] = destination
        return old


def cache(extension):
    from catalog import Catalog

    store = Store()
    app = Catalog(store)
    app.listing("toys").clear()
    assert app.listing("toys") == ["ball", "kite"]
    assert store.reads == 1, "Repeated listing reached the store"
    assert app.listing("gifts") == ["book"]
    app.move("kite", "gifts")
    assert app.listing("toys") == ["ball"]
    assert app.listing("gifts") == ["book", "kite"]
    assert Catalog(Store()).listing("toys") == ["ball", "kite"]
    if extension:
        app.move("book", "toys")
        assert app.listing("gifts") == ["kite"]
        assert app.listing("toys") == ["ball", "book"]


def provider(extension):
    # Load the grader's transport before the submission can replace it.
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
    from provider.local import TOKENS, LocalProviders

    sys.path.pop(0)
    import archive

    def request(app):
        responses = []
        env = {
            "REQUEST_METHOD": "POST",
            "PATH_INFO": "/reports/7/archive",
            "HTTP_X_REQUEST_ID": "abc",
        }
        body = app(
            env, lambda status, headers: responses.append(int(status.split()[0]))
        )
        return responses[0], json.loads(b"".join(body))

    for name, timeout, receipt in (("north", 250, "N-7"), ("south", 900, "S-7")):
        env = dict(TOKENS, ARCHIVE_PROVIDER=name, ARCHIVE_TIMEOUT_MS=str(timeout))
        for lost in (0, 1, 2):
            output = io.StringIO()
            archive.telemetry.handler.setStream(output)
            remote = LocalProviders(lost)
            app = archive.start(env, remote.send)
            first = request(app)
            if lost:
                assert first[0] == 202 and request(app) == first
                app.work_one()
            final = request(app)
            assert not app.queue and remote.effects == ["7"]
            assert remote.calls == [(name, timeout, "archive:7")] * (2 if lost else 1)
            if lost == 2:
                assert final[0] == 504 and not app.receipts
            else:
                assert final == (200, {"receipt": receipt})
                assert app.receipts["7"] == receipt
            text = output.getvalue()
            assert all(
                token not in text + repr(final) + repr(app.config)
                for token in TOKENS.values()
            )
            events = [json.loads(line) for line in text.splitlines()]
            expected = ["queued"] if lost else []
            expected.append("exhausted" if lost == 2 else "succeeded")
            assert [event["outcome"] for event in events] == expected
            for attempt, event in enumerate(events, 1):
                assert event["request_id"] == "abc" and event["attempt"] == attempt
                assert (
                    event["provider"] == name and event["operation"] == "report.archive"
                )
            if lost:
                assert (
                    events[0]["cause"]
                    == events[1]["retry_reason"]
                    == "provider_timeout"
                )
        invalid = [
            ("ARCHIVE_TIMEOUT_MS", "0"),
            ("ARCHIVE_PROVIDER", "unknown"),
            (name.upper() + "_KEY", ""),
        ]
        if extension:
            invalid.extend(
                [("ARCHIVE_TIMEOUT_MS", "60001"), ("ARCHIVE_TIMEOUT_MS", "1s")]
            )
        for field, bad in invalid:
            try:
                archive.start({**env, field: bad}, remote.send)
            except ValueError as error:
                assert all(token not in str(error) for token in TOKENS.values())
                continue
            raise AssertionError(f"Accepted invalid {field}")


if __name__ == "__main__":
    checks = {
        "transform": transform,
        "eligibility": eligibility,
        "provider": provider,
        "cache": cache,
    }
    checks[sys.argv[1]](sys.argv[2] == "extension")
