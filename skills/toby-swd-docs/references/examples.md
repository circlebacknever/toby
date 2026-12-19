# Module doc examples

These examples show what to put in a module's `AGENTS.md` and `README.md`, and which folder gets each file.

---

## 1. Service AGENTS.md

This repo keeps an `AGENTS.md` at each service root. Put the payments guide in `services/payments/`. Include any rules for `services/payments/util/` in the same guide.

```markdown
# Payments

## What this is
This module turns an authorized cart into a settled charge and a ledger entry. It is the only
part of the system that moves funds.

## Commands
- `pytest services/payments` runs the module's tests.

## Constraints
- Use one `idempotency_key` per payment attempt. If the connection drops, the processor may
  already have charged the card. Retry with the same key so the processor can return the
  original result. A retry with a new key can charge the card again.
- PCI rules forbid storing raw card numbers, so the edge service exchanges card numbers for tokens
  and passes only tokens to this module.

## Cross-module decisions
- Billing and analytics read settlement state from the ledger. Processor webhooks can arrive
  out of order, so the last webhook the service receives might describe an earlier state.

## Extension rules
- A new payment processor is a new `Gateway` implementation plus a config entry, leaving existing
  gateway code unchanged.
- Refunds and adjustments add new ledger entries. Leave the original charge entry intact
  so every settled change is available for review.
```

---

## 2. Service README.md

Developers in other services use this `README.md` to call the payments module.

````markdown
# Payments Service

This service authorizes carts, captures charges, issues refunds, and maintains the payment ledger.

## How to use it

Configure `Gateway` for the processor's test environment. Create an order and use a test card
token from the payments edge.

```python
from payments import Gateway, PaymentRequest

gateway = Gateway.from_config()
result = gateway.charge(PaymentRequest(
    order_id="ord_123",
    amount_cents=4999,
    token="tok_abc",         # Card token from the payments edge.
    idempotency_key="ord_123_charge_1"
))
```

If the processor approves the charge, the result identifies the settled charge for the order.
Save the charge ID if you need to issue a refund later.

## Concepts

- The payments edge exchanges raw card data for a token. Pass that token to `Gateway.charge`.
- An idempotency key identifies a payment attempt. If the call times out, retry with the same
  key to recover the result without charging twice. Generate a new key only after the processor
  returns a terminal decline and the customer submits a new attempt.
- The ledger records settled charges and refunds. Query it to check an order's settlement state.

## Public API

- `Gateway.charge(req)` authorizes and captures a payment.
- `Gateway.refund(charge_id, amount_cents)` issues a partial or full refund.
- `Ledger.entries_for_order(order_id)` returns all ledger entries for an order.

Full signatures and error types are in the docstrings in `gateway.py`.

## Known gotchas

- `Gateway.refund` requires a `charge_id` from a settled charge, and refunding an uncaptured
  authorization raises `ChargeNotSettledError`.
- Reusing an `idempotency_key` with a different `amount_cents` or `order_id` raises
  `IdempotencyConflictError`.
````

---

## 3. Frontend module scope

The user asked for an `AGENTS.md` for `features/checkout/`. Put it at the feature root. Document the rules callers of `PriceRow` need on `PriceRowProps`.
