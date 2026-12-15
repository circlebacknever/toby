# Design note

Explain the choice in terms of what changes for the person using or editing the code.

Start with the recommendation and the reason. Use one real example from the request or code. If you mention a design pattern, explain what it lets someone do here.

> Put the refund deadline in `refund_deadline(order)`. The web route and the nightly job both check it. If the deadline changes, we can update one function.

When two choices matter, compare them on the same example. Describe each once. Give the source for any expected change. Don't invent traffic, costs, database fields, or future requirements.

> Finance asked to see refund events alongside payments. Use the existing audit log so the monthly report can read both in one query. A separate refund log would require the report to combine two sets of results.

Before sending, check whether the reader can tell what you recommend, what happens, and why. Leave routine design checks out of the reply.
