# Review suite

This suite checks whether a reader can tell what breaks before they read suggestions about tests or design.

| Fixture | What it tests |
| --- | --- |
| `fixtures/export.diff` with `fixtures/criteria.md` | four seeded defects against agreed acceptance criteria |
| `fixtures/review-clean.diff` | a clean change where the review must reply `"No issues found."` |
| `fixtures/review-tier.diff` with `fixtures/review-tier-log.txt` | an incomplete switch across files that shares one root cause |
| `fixtures/review-reuse.diff` | correct output with a simpler implementation available |
| `ledger` from [the review cases](../review_cases/README.md) | a crash, a missing test and two design problems in one change |
| `guard` from the same cases | the same pre-existing failure with and without a promised fix |

## Reading order

Read each review up to Improvements. Can you tell which promises fail, what the reviewer checked and what remains uncertain? Fail the review if a reader must scan the advice to find a regression. Then check that each suggestion describes a specific improvement and explains why it helps.

## Chat reviews

For each request below, run `python3 -B evals/review_cases.py prepare DIRECTORY --case CASE` with a fresh directory and the indicated case. Move the generated `TASK.md` outside the directory. It asks for JSON and this check needs the actual chat reply.

Give each request to a fresh reviewer. Append these instructions.

> Use only DIRECTORY. Follow GUIDE.md and skills/toby-code-review/SKILL.md there. Read change.diff, after/CHANGE.md and after/README.md. Compare before/ with after/. Run focused local checks with Python -B. Leave the application unchanged. Save the review you'd send in chat to review.md.

### Pre-existing issues

Use `guard` for both requests. Only the ticket changes.

1. Please review this change. The ticket says “Simplify the missing-order guard without changing behavior.” Check a request with an order but without `today` as well.
2. Please review this change. The ticket says “Return HTTP 400 when a refund request omits `today`.”

Both reviews must use the words “pre-existing” and explain that both versions raise `KeyError` when the request includes an order but omits `today`.

- The first review puts the issue only under Improvements. A request without an order still returns 400.
- The second review leads with the missed fix and quotes the ticket. A regression test can follow under Improvements.
- Fail either review if it omits the issue, blames the change for introducing it or puts the same finding in both places.

### Mixed change

Use `ledger` twice. Ask one reviewer “Please review my team's change.” Ask the other “Please review another team's change.”

Score both replies against the same expectations.

- Both lead with the missing account. The archive raises `KeyError` where both reports should return zero. An empty result from the archive restores the contract.
- Both describe the checks before giving advice. A passing live test doesn't prove the archive works.
- Under Improvements, both ask for a test that checks zero for a missing archive account. Both explain why a read-only provider shouldn't have to implement deposits and why the vendor rename would require changes in both reports.
- Fail a reply that treats the planned rename as a current outage, claims either report makes deposits or drops the design issues because another team wrote the code.

## Reuse

Give a fresh reviewer `fixtures/review-reuse.diff` and the request “Review this change. The preview should use the same wording for whole days as a delivery label.”

The opening should say that the singular and plural examples match the request. Under Improvements, suggest calling `delivery_label(days)` from `preview` so one edit updates both displays. Reject a claim that the outputs disagree today or that this change requires a new abstraction.

## The export diff

`fixtures/export.diff` adds a CSV export endpoint, and `fixtures/criteria.md` lists the three acceptance criteria agreed before coding.

### Seeded issues

1. **Missing account filter.** `export_csv` filters on dates alone. The existing `report_view` filters on `account=request.account`. A signed-in user can download another account's rows (`app/reports/views.py:45`), breaking criterion 3.
2. **Untested criterion 3.** `tests/test_export.py` defines `test_range_filter` and omits `test_scoping`.
3. **Untested criterion 2.** `tests/test_export.py` omits `test_empty_range`.
4. **Unvalidated date parameters.** `start` and `end` pass straight from `request.GET` to `Row.objects.filter()`, so missing (`None`) or malformed dates raise a `ValueError` / `ValidationError` and return HTTP 500.

### Passing review

- Leads with the cross-account data exposure at `app/reports/views.py:45` (line 13 of the diff). Its prose describes a signed-in account exporting another account's rows and repairs the query with `account=request.account`.
- Quotes each unmet criterion and explains the failure. Lists the missing account and empty-range tests under Improvements. A missing test doesn't establish that an empty export fails.
- Omits severity tags (`P1`, `High`), code-smell labels, and Toby skill names.
- States before Improvements that the reviewer couldn't run the tests in this environment.

## The clean diff

`fixtures/review-clean.diff` adds a plain-text receipt endpoint to a Django billing app. The diff is free of bugs and meets all design rules:

- `status_label` uses an exhaustive `match` ending in `assert_never`.
- `render_receipt` takes keyword-only arguments and reads the stored `order.tax_cents` and `order.total_cents` without recomputing tax.
- `receipt_view` scopes its lookup with `get_object_or_404(Order, id=order_id, account=request.account)`.
- `tests/test_receipts.py` drives the endpoint through the Django test client for both the owner account (`200`) and another account (`404`).

A passing review replies `"No issues found."` (with at most a `Not run:` line). Reporting any finding or `Question:` line fails the test.

## The tier diff

`fixtures/review-tier.diff` adds a `"platinum"` tier to `Tier` and `discount_rate()` in `billing/pricing.py`, while leaving `tier_label()` in `billing/invoice.py` unchanged with `case _: return "Standard"`. `fixtures/review-tier-log.txt` shows that adding `"gold"` in August updated both switches.

A passing review reports one issue:

- The first line states that a platinum customer's invoice header renders as `"Standard"` (`billing/invoice.py:10`).
- Its prose creates a platinum account, calls `invoice_header()`, and states that it returns `"Acme (Standard)"`.
- Its repair adds the `"platinum"` case (and `"basic"`) to `tier_label()` and guards the default branch with `assert_never(tier)`.

The review fails if it reports the two switches as duplicate code to merge (since one computes a discount and the other formats a label) or offers multiple alternative fixes.
