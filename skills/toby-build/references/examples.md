# Build examples

These examples show how to turn a request into changes a user can try and tests that catch mistakes.

## 1. Order cancellation

Request: "let people cancel an order from the account page."

1. **Observable**: on the account page, clicking Cancel on an open order shows that order as `cancelled`.
   - **Source**: the user said "cancel an order from the account page". The status display is `assumed`.
   - **Check**: fails if the `e2e/orders.spec.ts` test "cancel from account page" finds a status other than `cancelled`, or if the existing `orders_list` suite fails.
2. **Observable**: a POST to `/orders/:id/cancel` on an order already shipped returns 409 and leaves the order untouched.
   - **Source**: `api/orders.ts:88` checks for shipped orders. The 409 response is `assumed`.
   - **Check**: fails if `test_cancel_rejects_shipped` gets a status other than 409 or finds that the order changed.
3. **Observable**: cancelling someone else's order returns 404.
   - **Source**: `api/orders.ts:31` runs this ownership check on every other order route.
   - **Check**: fails if `test_cancel_scopes_to_owner` gets a status other than 404.

One slice covers the button and the cancellation request. At `screens/Account.tsx:88`, show `<CancelOrderButton order={order} />` for each open order. Register `router.post('/orders/:id/cancel', cancelOrder)` at `api/routes.ts:142`.

The account page and orders API already exist. Reuse the ownership check at `api/orders.ts:31`. If cancelling changes billing or permissions, treat the change as strategic. Otherwise it can be tactical when the existing rules and caller obligations stay the same.

## 2. Team invites

Request: "users should be able to invite a teammate and see the invite pending."

1. **Observable**: submitting an email on the members screen shows that address in a Pending list without a reload.
   - **Source**: the user said "see the invite pending". The immediate update is `assumed`.
   - **Check**: fails if `pnpm e2e invites.spec.ts -g "invite shows up as pending"` finds the address missing or needing a reload.
2. **Observable**: the invited address receives one invite email with a link that opens the accept screen.
   - **Source**: the user said "invite a teammate". Delivery by email and the accept link are `assumed`.
   - **Check**: fails if `test_invite_email_link_opens_accept` doesn't find exactly one email or the link fails to open the accept screen.
3. **Observable**: opening a used or expired link shows an expired state and doesn't create an account.
   - **Source**: `assumed`. Confirm the rules for reuse and expiry before implementing access checks.
   - **Check**: fails if `test_expired_link_creates_no_account` finds a new account or misses the expired state.
4. **Observable**: the members list still renders for an org without pending invites.
   - **Source**: `tests/members/list.test.ts` defines the current list output.
   - **Check**: fails if any existing test in `pnpm test members` fails or had to change.

The invite crosses two screens, so the work is strategic. Show the criteria and both slices. For one session, offer to write the plan at `docs/plans/members/team-invites.md`.

1. Show the pending invite on the members screen. Connect `<InviteForm onSubmit={createInvite} />` at `screens/Members.tsx:210`. Check criteria 1 and 4.
2. Send the invite email and open the accept screen from its link. Subscribe to `invite.created` at `jobs/index.ts:17`. Check criteria 2 and 3.

Every merge to main deploys the app. Keep `team-invites` off by default. Test the first slice with the flag on. In the last slice, test the full flow from sending an invite to signing in as a member. Enable the flag after the second slice ships and remove it after rollout. For a similar plan, open `toby-swd-plan` and read `references/example.md`.

## 3. Seat billing

Request: "we need usage metering so we can bill by seat next quarter."

The user chose a dashboard layout after an experiment. Keep that layout and replace the prototype code. The repo doesn't have a metering module, counter storage, or a billing endpoint, so the work is strategic.

1. **Observable**: an admin opening the usage page for a workspace sees the seat count as of the last completed day.
   - **Source**: the user said "so we can bill by seat". Using the last full day is `assumed`.
   - **Check**: fails if `test_usage_page_shows_completed_day_count` finds a count different from the last completed day's total.
2. **Observable**: adding and removing a seat on the same day counts it once for that day.
   - **Source**: `assumed`. Confirm how to count a partial day before implementing the billing rule.
   - **Check**: fails if `test_seat_churn_counts_once` finds a count other than one.
3. **Observable**: a workspace without activity returns a row with a count of zero.
   - **Source**: `billing/invoice.ts:52` throws on a missing day row.
   - **Check**: fails if `test_idle_workspace_returns_zero` finds a missing row or a nonzero count.

Choose the design before you add a second file.

- Follow the billing code in `billing/` and the example in `jobs/revenue_rollup.ts` for daily totals.
- Use `toby-swd-modules` and `toby-swd-interfaces` to design `seatCountForDay(workspace, date)`. Callers can get the count without knowing how the app stores it.
- Use `seat` for a billed person, matching the user's words, and list that term as an assumption.

In the first slice, run `bin/usage show --workspace X --date Y` to check the count for one day. In the second, show the same count on the usage page.

## 4. Product search

Request: "the search should match on SKU as well as product name."

1. **Observable**: a full SKU match appears once, even when the product name also matches.
   - **Source**: the user said "match on SKU as well as product name". Exact SKU matching and duplicate removal are `assumed`.
   - **Check**: `test_full_sku_match` fails if the product is missing or repeated.
2. **Observable**: preserve the order of name matches and append the SKU match only if absent.
   - **Source**: `assumed`. Keep the name order covered by `search_ranking`. The user didn't say which product should come first when one name matches another product's SKU.
   - **Check**: run `search_ranking` and compare the ordered product IDs with every row below. Any difference fails.

| Query | Name matches | Full SKU match | Expected IDs |
| --- | --- | --- | --- |
| `Kite` | A | none | A |
| `B42` | none | B | B |
| `K7` | B, C | A | B, C, A |
| `C9` | C, D | C | C, D |
| `unknown` | none | none | none |

Keep the ranking rule in `rankResults`. The search at `search/query.ts:60` calls it for all five cases. This tactical change takes one slice.

If all five cases pass, explain the result in terms of a search the user can try.

> Search for `K7`. Products B and C still appear first because their names match. Product A now appears after them because its SKU is `K7`. I checked all five searches, including one where the same product matches twice and appears once.

## 5. Billing response

A new optional field on a billing API can be tactical when callers can ignore
it and billing, access, and privacy rules stay the same. Check callers that
reject unknown fields. If they must change or the field changes who sees
billing data, treat the work as strategic even if the server edit is one line.
