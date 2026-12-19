# Ambiguity

Read the repo and run the read-only commands that could settle what the user means. Use the rules below when two readings still fit the request and the operating guide's Decisions section doesn't settle which one to take.

When doing what the request says wouldn't solve the problem the user described, say so before writing code.

- If one edit can undo a wrong guess, follow the repo's current behavior and mark your reading `assumed`. State both readings and what would change if the user meant the other one.
- If one edit can't undo a wrong guess, ask before editing. Writing data, changing a public contract or stored format, moving money, changing permissions, and calling an external system need a decision. Ask every question in the first sentence of one message, give at most three options side by side, and recommend one.
- If the user isn't available to answer, finish the reversible work and mark the result `blocked`. Quote the question you asked and stop where the irreversible work starts.
