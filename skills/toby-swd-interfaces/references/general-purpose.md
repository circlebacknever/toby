# General-purpose interfaces

Open this file when comparing interface designs so the chosen signature serves multiple callers without adding speculative options.

Ask these four questions early:

- **What is the simplest interface that covers all current needs?** Use fewer methods that each handle more cases so the interface stays small.
- **How many callers will use this method?** Inline a method that has one call site and only forwards its arguments.
- **Is this API easy to call for the common case today?** A general `find(query)` beats thirty `findByXAndY` methods only when the common call stays short.
- **Does it keep one purpose?** Split an interface when it starts serving unrelated jobs.

Cover today's needs plus only the specific changes that the request, a ticket, or the code states.

## One method per caller variation

Check whether each combination of conditions has its own `find`, handler, or query method. If the methods run the same search, use one method that takes a query object describing the conditions.

## One interface type per caller

Let each caller declare an interface with the methods it calls. One class or module can implement all of those interfaces. See the Go example in `references/backend-apis.md`.

## Parameters

Compute a value inside the module whenever callers can't pick a better one, because even a defaulted parameter adds a choice callers must read.
