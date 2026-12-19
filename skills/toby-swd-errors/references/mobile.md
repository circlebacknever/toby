# Mobile

This file covers network retries, offline state, and native-module error wrappers in React Native and mobile apps.

## Network errors

Retry transient failures inside the API client so screens don't handle brief drops. For example, classify a network error, a timeout, or a retryable server error as transient.

```ts
// api/transientErrors.ts
function isTransient(e: unknown): boolean {
  return e instanceof NetworkError
      || e instanceof TimeoutError
      || (e instanceof HttpError && e.status >= 500 && e.status !== 501);
}
```

Retry only reads and writes that send an idempotency key. The key identifies a repeated write so the server can apply it once.

Show a sustained outage in one app-level offline banner from `useOnlineState()`. If a request still fails after all retries while the app is online, return a typed error from the data hook.

## Native module errors

Wrap native modules that throw platform-specific error codes in one module. Return a typed result whose `status` tells the caller which other fields it can read.

```ts
type PaymentResult =
  | { status: 'completed'; transactionId: string }
  | { status: 'cancelled' }
  | { status: 'unknown' }
  | { status: 'failed'; reason: 'card_declined' | 'auth_required' | 'other' };
```

Map iOS and Android error codes to a shared `reason` inside the wrapper. Reuse one idempotency key across retries of a payment attempt.

If the final status is `unknown`, query the server before allowing another charge. The payment may have succeeded even though the app never received confirmation.
