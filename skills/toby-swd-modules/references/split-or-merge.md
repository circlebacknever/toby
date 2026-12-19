# Split or merge

This file gives the rules for splitting, merging, extracting, or inlining functions and modules.

## Merge

Combine two pieces when they would both need edits for the same rule or when every caller has to run the same steps in order. For example, a caller that opens a file, reads it, and closes it can call one function that handles all three steps. Keep similar blocks separate when they change for different reasons.

## Split

Before splitting a function or module, check that a reader can understand each piece on its own. Check that each new interface is simpler than the original. Keep a long function whole when its steps share local state behind one simple signature.

Two splits work well:

- Extract a self-contained helper function so the parent keeps its interface and the helper works on its own.
- Divide a function that does two unrelated jobs into two caller-visible functions, provided callers rarely need to call both halves in sequence.

## Inline

Inline a shared helper back into its callers when it has gained a boolean flag or a branch for each caller. Then extract only the code that every caller still shares.

## Coupled methods

If a reader needs both function bodies to understand one call, combine the functions or change the split. For example, one function may set a temporary field solely for the next function to read. Pass the value directly or put both steps in one function.
