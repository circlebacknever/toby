---
name: toby-swd-observability
description: >-
  Checks whether production behavior can be diagnosed from logs, metrics,
  alerts, and traces. Use it for changed operations, writes, external calls,
  retries, or failure paths, including bug fixes, and for telemetry changes.
  Skip it for temporary debug output alone, which toby-bug-fix covers.
---

# Toby SWD Observability

Emit enough context for an engineer to identify the operation, affected request or record, outcome, and failure cause. Use the repo's logs, metrics, and traces for that task. Pure computations and local helpers don't need their own outcome logs.

## Use what the repo has

Use the repo's existing logger, metrics client, and tracer in their established format, and ask before adding a library or changing the repo's log formatter.

## Log lines

Keep the service’s event names, naming convention, and fields. If the service has no naming convention, choose a stable name such as `payment.failed`. Check what the formatter emits. Pass structured fields when it supports them (`references/python-logging.md`). If it prints only the message, follow the existing message format or use `key=value` pairs when there’s no convention.

```python
log.info("order.cancelled", order_id=order.id, user_id=user.id, refund_cents=refund, duration_ms=elapsed)
```

- Use one field name for each concept everywhere (`order_id`), and end numeric field names with their unit (`_ms`, `_seconds`, `_bytes`, `_cents`).
- Propagate `request_id` and `trace_id` across spawned async tasks, threads, outbound calls, and queued messages (`contextvars` or `AsyncLocalStorage`). When the repo sets neither, log the domain record ids and list request-id middleware as a follow-up.

## Levels

- `error`: a person must act or a request failed unexpectedly. Client 4xx validation errors are `info` or `warn`.
- `warn`: the code recovered from an unusual condition, such as a fallback or retry.
- `info`: a business state change completed (`order.created`, `order.cancelled`).
- `debug`: off in production, so never put diagnostics needed during an incident at `debug`.

## The outcome log

Log one summary event for each request or job that changes state or calls a service. Cover both success and failure. Include the operation, safe record ids, outcome, and `duration_ms`. Existing middleware can supply it only when its emitted fields identify the operation and relevant result. An access line with only method, URL, and status doesn't explain a failed business operation. Avoid a duplicate event when the existing event already supplies the required context.

## Other events

- Log each outbound service call with the target, `duration_ms`, and status or error.
- Log consequential decisions needed to explain an outcome, such as a fallback or retry exhaustion. Use bounded reason codes and counts, and avoid a line for every branch or loop iteration.
- At the handler that responds to an unexpected failure, log the cause and stack trace once. Remove secrets and raw payloads from exception text and chained errors before they reach the log.
- Inside a batch loop, rate-limit or sample item-failure logs under high volume, and log one summary line after the loop with `succeeded_count`, `failed_count`, and `duration_ms`.

## Diagnostic check

Run a success and a controlled failure through the real entry point. Capture what the configured formatter or exporter writes. Check the operation, safe context, outcome and cause of failure. Check duration and retry details when they apply. Use the same test for the behavior and logs when possible. A call to the logger can succeed while the formatter drops every field.

For a queued retry, follow one request ID from the first timeout to the worker. Check the operation, provider, outcome, safe cause, duration, attempt number, and limit. Try both recovery and exhaustion. A worker must get the IDs from the message even in a fresh process.

Search the output for test secrets and raw payloads. Include a failure whose message contains a fake credential. Record the command and what you saw. If you can't capture the output, say what you inspected and mark the diagnostics unverified.

## Redacted data

Never log passwords, tokens, API keys, session cookies, card numbers, raw request or response bodies, or whole ORM/model objects. Log users by `user_id` without email addresses or full names. If code logs a live secret, report the exposure and get approval before rotating it.

## Metrics

Match the metrics that sibling entry points record, ending metric names with their unit (`_seconds`, `_bytes`, `_total`). Record latencies as histograms so dashboards show p95 and p99, and record queue depth and oldest-message age for queues. Keep metric labels to small bounded sets (route templates and status classes, never `user_id` or `order_id`).

## Alerts

Name the alert that pages the on-call engineer when errors spike at each new public entry point. If one is missing, list its metric and threshold as a follow-up. Before renaming events or metrics, find the alerts and dashboards that use them (`*.rules.yml`, `monitors/`, Terraform). Test each event or metric that triggers a page.

## Traces

Pass trace context through calls and queues when the repo uses OpenTelemetry or another tracer. Add manual spans only around slow internal steps that auto-instrumentation doesn't already wrap.
