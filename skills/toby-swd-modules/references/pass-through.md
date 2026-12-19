# Pass-through code

This file has the fixes for check 4 in `SKILL.md`. Open it when a method only forwards a call, or a value passes through code that doesn't use it.

- A pass-through method asks the caller to pass the same arguments and handle the same result as the method it calls. If `OrderService.find(id)` only calls `orders.find(id)`, callers may be able to call `orders.find(id)` directly. You can also merge the methods or move the work so the extra call goes away. Keep the service method if it hides a concrete dependency or protects a contract, even with one implementation.
- A pass-through variable moves through methods or components that never read it. For example, three layout components might accept `currentUser` so an avatar menu can show the user's name. Give the producer and the consumer direct access to the value through a small shared object or context. Prefer immutable values there.

Before adding a decorator, check whether the underlying module can handle the new behavior for every caller. For example, the HTTP client can apply a retry policy that every caller needs.
