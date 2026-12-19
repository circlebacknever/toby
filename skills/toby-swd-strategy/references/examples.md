# Design examples

These examples show how to compare designs and explain a shortcut the user has approved.

---

## Shared retry policy

`billing/sync.py` and `orders/sync.py` both fetch data with GET. When the server returns a temporary 503, the client should retry according to the same policy in both modules.

- With `@retry(...)`, each call site chooses the retry limit and the delay. A change to the policy needs an edit in both files.
- With a retrying transport passed to the HTTP client, startup configures the policy once. Billing and orders keep their normal GET calls and receive the response or the final error when attempts run out.

Use the retrying transport. Both modules need the same policy, and the caller only has to handle the final result. Test that it retries the intended GET failures, stops when attempts run out, and leaves other requests unchanged.

---

## Deadline shortcut

`PaymentProcessor` sends every payment to the same gateway. One customer needs a second gateway by an external deadline.

With a `Gateway` interface, startup would choose an implementation from config and the processor would call it the same way for each customer. If the user accepts the cost of deferring that change to meet a hard external deadline, a customer check can route the one exception. Explain what the check does and when to replace it.

```python
def process(self, payment):
    # Acme payments use Stripe to meet the 4/12 deadline (JIRA-1234).
    # Select a Gateway from config before adding a third provider.
    if payment.customer_id == ACME:
        return self._charge_via_stripe(payment)
    return self._charge_via_legacy(payment)
```
