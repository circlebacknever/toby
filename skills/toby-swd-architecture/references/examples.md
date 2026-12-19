# Default structure examples

These examples show where a Rails renewal and an Express webhook check access, enforce rules, write data, and report the outcome.

## A renewal limit in Rails

The route looks up a loan for the signed-in member. `renew!` checks how many times the borrower has renewed the loan. If the loan is below the limit, the method adds 14 days and records the renewal in the same write.

```ruby
class Loan < ApplicationRecord
  class LimitReached < StandardError; end
  MAX_RENEWALS = 2

  def renew!
    with_lock do
      raise LimitReached if renewals >= MAX_RENEWALS
      update!(due_on: due_on + 14.days, renewals: renewals + 1)
    end
  end
end

# LoansController
def renew
  started = Process.clock_gettime(Process::CLOCK_MONOTONIC)
  outcome = "failed"
  loan = current_member.loans.find(params[:id])
  loan.renew!
  outcome = "renewed"
  render json: loan
rescue Loan::LimitReached
  outcome = "limit_reached"
  head :unprocessable_entity
ensure
  elapsed = (Process.clock_gettime(Process::CLOCK_MONOTONIC) - started) * 1000
  Rails.logger.info("loan.renewal loan_id=#{loan&.id} outcome=#{outcome} duration_ms=#{elapsed.round}")
end
```

The route must require member authentication before calling the controller. At the limit, the controller returns HTTP 422 and the method leaves the loan unchanged. The admin screen and the overdue job call `renew!` too, so they get the same limit.

The summary reports renewal, rejection, or failure with its duration. The framework's error handler records an unexpected exception and its cause once.

`with_lock` reloads the row with `SELECT ... FOR UPDATE` inside a transaction. A second renewal sent at the same moment waits for the first, then checks the limit against the new count.

## A carrier webhook in Express

When a carrier sends a delivery event, the route verifies the signature over the raw request bytes before parsing the event. A valid event goes to `shipments.markDelivered`. An invalid signature gets a 401 and the shipment stays unchanged.

```js
router.post("/webhooks/carrier", express.raw({ type: "application/json" }), async (req, res, next) => {
  const started = performance.now();
  let outcome = "failed";
  let trackingId;
  try {
    if (!carrier.verify(req.body, req.get("X-Carrier-Signature"))) {
      outcome = "invalid_signature";
      return res.sendStatus(401);
    }
    const delivery = carrier.parseDelivery(req.body);
    trackingId = delivery.trackingId;
    await shipments.markDelivered(delivery);
    outcome = "delivered";
    res.sendStatus(204);
  } catch (error) {
    next(error);
  } finally {
    log.info({
      tracking_id: trackingId,
      request_id: req.id,
      outcome,
      duration_ms: performance.now() - started,
    }, "shipment.delivery_processed");
  }
});
```

Mount the route before any `express.json()` middleware that would parse its body. The signature covers the original bytes, and the parsed object doesn't preserve them.

`parseDelivery` converts the carrier's payload into the repo's own fields. Only the `shipments` module writes the shipments table.

If parsing or the write fails, the established error handler receives `next(error)` and logs the cause once. The summary event omits the raw webhook payload and signature.
