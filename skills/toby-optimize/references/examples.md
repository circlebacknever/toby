# Performance examples

These examples show how to check a performance change against its target.

## Design-time frontend fix

A list view re-fetches the full dataset on every keystroke of a filter input, and each row component re-sorts a copy of the list. Neither line looks slow in isolation, yet together they stall typing.

Measure the current latency while typing a fixed sequence. Debounce the fetch and measure again. Then move the sort into the parent component so it runs once per list change, and repeat the measurement. Check that the final results still match the input.

## Memory limit

A worker must stay below a fixed memory limit while processing a batch.
Record peak memory for each trial with the same batch before and after the
change. A trial fails if its peak reaches the limit.
