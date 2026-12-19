# Messages

This file covers poison messages, overlapping consumer or job runs, and dual writes across a database and an external system.

## Poison messages

A poison message fails on every delivery, such as when its payload is malformed. Cap delivery attempts and send permanent failures to a dead-letter queue where an operator can inspect them. Configure the broker's policy (SQS redrive, Sidekiq dead set, or RabbitMQ `x-delivery-limit`) and test that the consumer can process later messages when ordering allows it.

If the consumer can skip a failed Kafka message without breaking ordering, publish the failed message to a dead-letter topic after the final attempt. Wait for the broker to confirm the publish before committing the offset.

Alert when a dead-letter queue receives a message (or list the missing alert as a follow-up), and log the message id on the final attempt.

If the consumer depends on per-record order, block later messages for the same record until the failure is resolved. For example, keep `order.refunded` from running before `order.paid` in the same SQS FIFO group or Kafka partition.

Set queue retention to its maximum. Alert when deliveries exceed the retry limit or the consumer stalls.

## Overlapping runs

Job runs and message deliveries can overlap. Claim the row before calling an external service so two runs can't send the same alert at once. Use a conditional update with an expiration so another run can take over after a crash.

```sql
UPDATE tickets
SET alert_sending_at = now()
WHERE id = $1
  AND alerted_at IS NULL
  AND (alert_sending_at IS NULL OR alert_sending_at < now() - interval '15 minutes')
```

Send the external request only when the query updates one row, and set `alerted_at = now()` afterward.

## Dual writes

Send messages and call external services after the database commits. Rolling back a database transaction can't undo an external action.

An after-commit hook works when the app can tolerate losing the action if the process crashes after commit. Use `transaction.on_commit` in Django or `after_commit` in Rails and record that tradeoff in the design.

If every committed write needs an external action, record the work in the same transaction so it survives a crash. Write a row to an outbox table or save a pending status such as `refund_pending`. Have a worker process the pending action and retry safely when it fails.
