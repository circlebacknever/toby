# Web SPAs

This file covers error boundary placement and async error routing in React, Solid, and Svelte applications.

## Error boundaries

An error boundary lets the app replace a failed part of the screen with a fallback. Put boundaries at these levels so a failed widget doesn't wipe out the rest of the route, including unsaved form state.

- One root boundary as a last resort to reset the app.
- One boundary per route so navigation survives a route crash (`<ErrorBoundary>` in React/Solid, `<svelte:boundary>` and `+error.svelte` in SvelteKit).
- One boundary around third-party or crash-prone widgets (such as charts or editors).

## Async errors

Handle an async failure where the code can respond. For example, the API client can retry a brief network failure without making each screen handle it.

- The API client retries transient network failures on reads and idempotent writes.
- One response interceptor handles `401` by clearing the session and redirecting to sign-in.
- Data hooks return `forbidden` (`403`) and `not_found` (`404`) as union variants for the screen to render, and rethrow unexpected errors to the route boundary.

```tsx
function OrderPage({ id }: { id: string }) {
  const q = useOrder(id);
  switch (q.status) {
    case 'loading':   return <Spinner />;
    case 'not_found': return <OrderNotFound />;
    case 'forbidden': return <NoAccess />;
    case 'success':   return <OrderView order={q.order} />;
  }
}
```
