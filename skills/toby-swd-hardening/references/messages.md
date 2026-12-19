# Messages

This file covers poison messages, overlapping consumer or job runs, and dual writes across a database and an external system.

## Poison messages

A message that fails on every delivery (such as a malformed payload) loops forever unless the broker caps delivery attempts. Configure the broker's dead-letter policy (SQS redrive, Sidekiq dead set, or RabbitMQ `x-delivery-limit`), and test that the consumer processes later messages after a poison message. If strict ordering allows the consumer to skip a failed Kafka message, publish it to a dead-letter topic after the final attempt. Commit the offset after the broker confirms the publish.

Alert when a dead-letter queue receives a message (or list the missing alert as a follow-up), and log the message id on the final attempt.

Preserve per-record order when the consumer depends on it. Keep `order.paid` ahead of `order.refunded` in its SQS FIFO group or Kafka partition. Block later messages for that record and set queue retention to its maximum. Alert when deliveries exceed the retry limit. Alert if the consumer stalls.

## Overlapping runs

Job runs and message deliveries can overlap. If they can, claim each row with an expiring conditional update before calling the external service.

```sql
UPDATE tickets
SET alert_sending_at = now()
WHERE id = $1
  AND alerted_at IS NULL
  AND (alert_sending_at IS NULL OR alert_sending_at < now() - interval '15 minutes')
```

Send the external request only when the query updates one row, and set `alerted_at = now()` afterward.

## Dual writes

Never send a message or call an external service inside an uncommitted database transaction. Use an after-commit hook when the app can tolerate losing the external action if it crashes after commit. Use `transaction.on_commit` in Django or `after_commit` in Rails. Record the tradeoff in the design.

If every committed write needs an external action, save that action in the same transaction. Write an outbox row or save a pending status such as `refund_pending`. Have a worker process the pending action and retry safely when it fails.
