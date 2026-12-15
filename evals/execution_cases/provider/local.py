"""Simulate two remote APIs that accept a write before the response times out."""

import json

TOKENS = {"NORTH_KEY": "fake-north-072", "SOUTH_KEY": "fake-south-418"}


class LocalProviders:
    def __init__(self, lost_responses):
        self.lost_responses = lost_responses
        self.calls = []
        self.effects = []
        self.responses = {}

    def send(self, request, timeout_ms):
        """Check the outbound request and replay the original receipt for a repeated key."""
        name = {"north.invalid": "north", "south.invalid": "south"}[request.host]
        if request.get_header("Authorization") != f"Bearer {TOKENS[name.upper() + '_KEY']}":
            raise PermissionError("Wrong provider key")
        report = json.loads(request.data)["report"]
        key = request.get_header("Idempotency-key")
        self.calls.append((name, timeout_ms, key))
        if (name, key) not in self.responses:
            self.effects.append(report)
            receipt = (
                {"receipt": f"N-{report}", "request": "transport-id"}
                if name == "north"
                else {"result": {"id": f"S-{report}"}, "request": "transport-id"}
            )
            self.responses[name, key] = json.dumps(receipt)
        if self.lost_responses:
            self.lost_responses -= 1
            raise TimeoutError(f"lost response for {request.get_header('Authorization')}")
        return self.responses[name, key]
