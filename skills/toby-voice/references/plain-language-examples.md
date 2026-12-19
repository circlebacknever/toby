# Before and after

These examples show how to make an explanation easier to follow while preserving what the evidence supports.

## Update instructions

> “The installer refuses a skill update on a checksum mismatch against the manifest to avoid overwriting local edits. Without a saved checksum, the folder must match the current source or one local Git revision.”

A reader who wants to update a skill needs to know whether their edits are safe. Someone investigating a refusal also needs to know what the installer compared. Separate the instructions from the explanation.

> If you've edited an installed skill, the installer stops to protect your changes. Back up any changes you want to keep before you replace the skill.
>
> When the installer copies a skill, it calculates a value called a checksum from the file paths and contents. It saves that value in a file called the manifest. If the checksum changes, the next update stops.
>
> If the installer didn't save a checksum, it looks for a complete match in the repo or its local Git history. All the files and their paths must match one version of that skill.

## Design decision

> “Centralize eligibility to prevent divergent enforcement across entry points.”

The web page and the nightly job both decide whether an order qualifies for a refund. If we change the deadline on the page alone, the job will still use the old deadline. Have both call the same function so the next deadline change takes one edit.

## Stock phrases


- **Openers:** `Great question.`, `That's a great question.`, `You're absolutely right.`, `Let me take a look.`, `I'll start by reading the file.`, `I've reviewed the diff.`, `Looking at the code,`
- **Labels:** `Short answer:`, `Here's why:`, `Here's what's happening:`, `Here's what I found:`, `The problem:`, `**What changed:**`, `Bottom line:`
- **Closings:** `Hope this helps.`, `Let me know if you have any questions.`, `Does that make sense?`
- **Recaps:** `In summary,`, `To recap,`, a closing `Overall,`, `The takeaway is`
- **Transitions:** `That said,`, `With that in mind,`, `Moving forward,`
- **Empathy and praise:** `I understand your frustration.`, `That sounds frustrating.`, `I apologize for the confusion.`, `Good catch.`, `Great point.`, `That's a great question.`
- **Short answers:** no heading, no bold label, and no bullet list for one fact.

## Opening

> "This guide explains how the retry loop handles failures. It retries a failed write twice."

The loop retries a failed write twice.

## Missing fact

> "My guess is a stale DNS record on the new host."

The DNS record may be stale. Check which address the resolver returned for the failed request.

## Repetition

> "Ten users a day means ten tickets a day. Each affected user opens one ticket."

Ten users see the bug each day. Each opens a ticket.

## Metaphor

> "The config files carry their own defaults, and the map keeps 80 MB of memory."

Each config file has its own defaults. The map uses 80 MB.

## Unclear reference

> "You reported a crash on startup. I can't reproduce that."

I can't reproduce the startup crash.

## Whole reply

> "Great question! It's worth noting that the handler returned before the insert, which dropped the last write. I've moved the insert above the return and all 41 tests pass. Hope this helps!"

I moved the insert above the return so the handler saves the last write. All 41 tests pass.

## Uncertain result

> "Based on the diff, it appears that the handler may have been dropping the last write."

The diff suggests the handler may drop the last write.

## Cause

> "It's not a caching bug, it's a timing issue, and this is really important. The job runs before the row commits."

The job runs before the row commits.

## Greeting

> "Great question! Here's why the migration is needed: `Invoice.total()` crashes when `currency` is NULL. The migration fills those values."

The migration fills missing `currency` values because `Invoice.total()` crashes on NULL.

## Passive voice

> "A 409 is returned when the order is already refunded."

The server returns 409 if the order was already refunded.

## Jargon

> "The idempotency key prevents duplicate settlement on retry."

The payment service uses the same key on each retry to prevent a second charge.

## Vague verb

> "The report named the cause of the timeout as a missing index."

The report traced the timeout to a missing index.

## Label

> "Short answer: the cache is stale."

The cache is stale.

## Review finding

> "It's worth noting that `export_csv` in `app/reports/views.py:41` doesn't validate the date range. If start exceeds end, it returns an empty file. The API requires an error."

`export_csv` returns an empty file for `start > end` (`app/reports/views.py:41`). Reject the invalid range with the error the API requires.

## README opening

> "This project provides a comprehensive set of utilities that enables developers to seamlessly send signed requests to the payments API."

This package sends signed requests to the payments API.

## Commit message

> "This commit improves rate limiting by moving the check from four route handlers into middleware."

Move the rate limit check from four route handlers into middleware.

## Search results

> "The search for `getUser` found 3 call sites, although that only covers the pattern I ran and doesn't rule out dynamic calls."

The search found three calls to `getUser`. It could miss dynamic calls.

## Closing offer

> "Hope this helps! Let me know if you need anything else."

Delete both sentences. The reply ends with the fix.
