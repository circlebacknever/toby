# Criteria

Write one criterion for each behavior the user can check. Describe what the user can do or see, where the requirement came from, and how to tell if the change fails. If the work follows an experiment, make the behavior the user picked the first criterion.

For tactical work, put all three parts on one line in chat. For strategic work, give each part its own line.

1. Under `Observable`, say where the user starts, what they do, and what they see. For an API or command, give the input and the expected result. Rewrite or cut anything you can check only by reading the diff.
2. Under `Source`, quote only words from the request or ticket and cite existing behavior at `path:line`. Mark each assumption as `assumed`, even on a line with a quote. Follow the operating guide's Decisions section when a choice needs confirmation.
3. Under `Check`, give the command and the result that would mean the change failed. For strategic work, run each available check before you present the criteria and quote the output. If you need approval, credentials, a service, or a device to run a check, mark it `unverified` and say why.

## Cover the request

Use [Build examples](examples.md) for worked examples.

- When the user says `wherever`, `every`, or `all`, find every matching use in the repo. Write one criterion for each. Do the same for every job a new tool must take over.
- For words like `organized` or `native`, describe what the user could check in this repo. Mark your interpretation as an assumption.
- When two rules can apply to one input, check each alone and both together. For search, test a name match, a SKU match, and a query that matches both. Choose one order that fits the request and check for duplicates.

## Words

Use the words the schema, routes, and UI already use. Give a new product concept a plain name, and list that name in the plan so the user can change it.

## After coding starts

Once coding starts, you may widen a criterion and report the change when you report the slice. To narrow or drop a criterion, give the reason and the new wording, and wait for approval before the next edit.
