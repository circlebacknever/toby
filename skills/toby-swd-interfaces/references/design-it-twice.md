# Design it twice

Use these steps when the comment test reveals a design problem. Use them too when you can divide the work in different ways across modules. Keep the existing design for a compatible option that leaves callers with the same work and behavior.

## The loop

When the user or an external contract fixes the interface, preserve it. Compare responsibility boundaries only when a real design choice remains. A candidate that violates the required contract doesn't count as an alternative.

1. Write one candidate design as function signatures with interface comments and empty bodies.
2. Run the comment test on each signature.
3. If the candidate fails, say which part of the test it failed. For example, the comment had to explain the retry buffer because callers had to clear it themselves. Try giving that step to the module that manages the buffer.
4. Stop after one passing design for a local interface. For a cross-module or public interface with a real choice, compare two passing designs that divide the work differently. Try at most three designs.

When none of the three designs passes, show the user the best one and state which comment-test condition it fails.

## Choose between passing designs

For a local interface, take the first passing design. When two or more designs pass for a cross-module or public interface, rank them in this order:

1. How little work the common call asks of the caller.
2. How many uses the design covers.
3. How fast the design runs and how few resources it uses.
4. How much the design hides without hiding anything callers need.

If the user rejects all designs, treat their stated reason as a new flaw, write one more design that fixes it, and stop.

## Asking a reviewer

For a second review, share the passing signatures and their interface comments. Include the four comment-test conditions and the ranking order above. Leave out the implementations and your preference. Ask the reviewer to pick a design and give one reason per criterion. Ask whether any design hides information a caller needs. Fix those gaps before writing the function body.
