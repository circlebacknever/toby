# Worked Examples

This file shows worked cases for defining normal outcomes, sharing error handlers, and reporting failures callers need to see.

---

## 1. Redefining the contract

```python
def remove_session(store, sid):
    if sid not in store:
        raise KeyError(sid)  # Forces every caller to wrap the call in try/except.
    del store[sid]
```

Callers invoke `remove_session` to ensure a session is gone after logout or a partial failure. An already absent session satisfies that contract, so return success.

```python
def remove_session(store, sid):
    """Ensure no session with sid exists. Do nothing if it is already absent."""
    store.pop(sid, None)
```

Callers can remove handlers that only catch the missing-session error. A slice API can use the same approach if its contract allows it. Return the overlapping elements, or an empty slice if the range doesn't overlap.

---

## 2. Shared handlers

A web server's route handlers each call `get_param(name)`, which raises when a required parameter is missing. Catching that exception in every route duplicates the same 400 handler dozens of times.

Let `MissingParamError` propagate to one request-dispatch middleware that catches it once and returns `400 Bad Request`. If a low-level allocator runs out of memory and callers can’t recover, stop at the allocation wrapper. Log diagnostics if the process can still do so safely.

---

## 3. Hidden failures

A frontend data hook catches every fetch failure and returns an empty array:

```ts
try { return await api.getOrders(); }
catch { return []; } // The caller can't tell an empty order list from a failed request.
```

The screen renders "You have 0 orders" during an outage because both outcomes return an empty list. Return a status with the result. The screen can show an empty list for `loaded` with `[]` and a retry control for `failed`.
