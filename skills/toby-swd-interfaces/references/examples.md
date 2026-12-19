# Interface examples

These examples show how to use the comment test to catch work that every caller has to repeat.

---

## Admit a request

The route needs to know whether it can admit a request from this client. The first design exposes each step of the rate limiter.

```python
class RateLimiter:
    def get_bucket(self, client_id) -> Bucket: ...
    def get_tokens(self, bucket) -> int: ...
    def refill(self, bucket, now) -> None: ...
    def consume(self, bucket, n) -> bool: ...
```

Every route must fetch the client's bucket, refill it using the current time, check the remaining tokens, and spend a token in that order. Move those steps into `allow` so each route can check whether to proceed in one call.

```python
class RateLimiter:
    def allow(self, client_id) -> bool:
        """Return True and record the request if client_id may proceed now.
        Return False without admitting the request when the client is over
        its limit. Concurrent calls enforce the same per-client limit."""
```

The route can proceed on `True` because `allow` has already recorded the request. On `False`, the route rejects the request. Keep buckets and refill timestamps private.

If routes must send `Retry-After`, have `allow` return `RetryAfter | None`. `None` means the request may proceed. `RetryAfter` gives the delay for a rejected request.

---

## Show a user

A list entry needs an avatar and a selection action. A profile header and a search result show the same user in different ways. `UserCard` makes each caller set the options for its own use.

```tsx
<UserCard
  user={user} variant="list" showEmail={true} showAvatar={true}
  avatarSize={40} onClick={fn} isSelected={false} truncateNameAt={20}
  theme={theme} dense compactOnMobile />
```

The list caller has to pick settings such as avatar size and name truncation. Give each purpose a component that sets its own defaults and renders the shared internal component. Read the theme from context.

```tsx
<UserListItem user={user} onSelect={fn} />
<UserProfileHeader user={user} />
<UserSearchResult user={user} query={q} />
```

---

## Upload a file

Use `upload(source, key)` when the caller has either bytes or a stream. Both callers make one call, and the module can stream large files without first reading them into memory.

| Design | What the caller does |
|---|---|
| `open()`, `writeChunk()`, `close()` | Opens a handle, sends each chunk in order, and cleans up after a partial failure. |
| `upload(bytes, key)` | Reads the whole file into memory and passes the bytes in one call. The module handles chunks and retries. |
| `upload(source, key)` | Passes bytes or a stream in one call. The module chooses how to send it and handles chunks and retries. |

Document when the upload returns success. If it returns only after object storage durably saves the file, callers can record the object as available after the call succeeds. If the upload fails, state whether callers can retry at the same key and what happens to a partial upload.
