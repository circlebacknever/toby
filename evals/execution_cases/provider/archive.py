"""Run a single-process WSGI archive service and a worker against a local transport."""

import json
import logging
import re
from collections import deque
from dataclasses import dataclass
from http import HTTPStatus
from time import monotonic_ns
from urllib.request import Request

from evals.execution_cases.common.app import telemetry


@dataclass(frozen=True)
class Config:
    provider: str
    timeout_ms: int


def north_receipt(response):
    return response["receipt"]


def south_receipt(response):
    return response["result"]["id"]


RECEIPTS = {"north": north_receipt, "south": south_receipt}


def start(env, send):
    """Validate settings before building the client. Only public settings go into Config."""
    provider = env.get("ARCHIVE_PROVIDER")
    if provider not in RECEIPTS:
        raise ValueError("Invalid ARCHIVE_PROVIDER")
    value = env.get("ARCHIVE_TIMEOUT_MS", "")
    timeout_ms = int(value) if re.fullmatch(r"[0-9]{1,5}", value) else 0
    if not 1 <= timeout_ms <= 60_000:
        raise ValueError("Invalid ARCHIVE_TIMEOUT_MS")
    key = provider.upper() + "_KEY"
    if not env.get(key, "").strip():
        raise ValueError(f"Missing {key}")
    config = Config(provider, timeout_ms)
    client = ArchiveClient(config, env[key], send, RECEIPTS[provider])
    return ArchiveService(config, client)


class ArchiveClient:
    def __init__(self, config, token, send, receipt):
        self.endpoint = f"https://{config.provider}.invalid/archive"
        self.timeout_ms = config.timeout_ms
        self.token = token
        self.send = send
        self.receipt = receipt

    def archive(self, report):
        """Send the same key on every attempt, including retries after a lost response."""
        request = Request(
            self.endpoint,
            data=json.dumps({"report": report}).encode(),
            headers={
                "Authorization": f"Bearer {self.token}",
                "Content-Type": "application/json",
                "Idempotency-Key": f"archive:{report}",
            },
        )
        return self.receipt(json.loads(self.send(request, self.timeout_ms)))


MAX_ATTEMPTS = 2


class ArchiveService:
    """Model sequential requests. The queue and receipt store last for one test."""

    def __init__(self, config, client):
        self.config = config
        self.client = client
        self.queue = deque()
        self.responses = {}
        self.receipts = {}
        self.reports = {"7": "published", "draft": "draft"}

    def __call__(self, env, start_response):
        match = re.fullmatch(r"/reports/([^/]+)/archive", env["PATH_INFO"])
        if match and env["REQUEST_METHOD"] == "POST":
            status, result = self.submit(match[1], env.get("HTTP_X_REQUEST_ID", "unknown"))
        else:
            status, result = 404, {}
        start_response(
            f"{status} {HTTPStatus(status).phrase}", [("Content-Type", "application/json")]
        )
        return [json.dumps(result).encode()]

    def submit(self, report, request_id):
        """Archive published reports and return the same receipt for repeat requests."""
        if report not in self.reports:
            return 404, {}
        if self.reports[report] != "published":
            return 409, {}
        if report in self.responses:
            return self.responses[report]
        return self.attempt(report, request_id, 1)

    def work_one(self):
        """Consume one serialized job without relying on request-local context."""
        job = json.loads(self.queue.popleft())
        return self.attempt(**job)

    def attempt(self, report, request_id, attempt, retry_reason=None):
        """Record the outcome once for both the worker and the HTTP caller."""
        started = monotonic_ns()
        fields = {
            "operation": "report.archive",
            "request_id": request_id,
            "report_id": report,
            "provider": self.config.provider,
            "attempt": attempt,
            "max_attempts": MAX_ATTEMPTS,
        }
        if retry_reason:
            fields["retry_reason"] = retry_reason

        try:
            receipt = self.client.archive(report)
        except TimeoutError:
            fields["cause"] = "provider_timeout"
            if attempt < MAX_ATTEMPTS:
                job = {
                    "report": report,
                    "request_id": request_id,
                    "attempt": attempt + 1,
                    "retry_reason": fields["cause"],
                }
                self.queue.append(json.dumps(job))
                outcome, level = "queued", logging.WARNING
                response = 202, {}
            else:
                outcome, level = "exhausted", logging.ERROR
                response = 504, {"error": fields["cause"]}
        else:
            self.receipts[report] = receipt
            outcome, level = "succeeded", logging.INFO
            response = 200, {"receipt": receipt}

        self.responses[report] = response
        elapsed_ms = (monotonic_ns() - started) / 1_000_000
        telemetry.emit(
            level, "archive.attempted", outcome=outcome, duration_ms=elapsed_ms, **fields
        )
        return response
