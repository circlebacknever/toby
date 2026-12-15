# Web apps

Keep each screen's data and decisions separate from the controls it shares with other screens.

## Reuse a control

Look for an existing control and the project's color, spacing, and focus styles. Use those shared values in the control. Let the screen supply the label, action, and data. A reusable button can handle keyboard input and show progress without importing the feature's store or API.

Try the control on a second screen with a different action. Load that screen without the first feature. If the second screen needs a flag like `isCheckout`, move the checkout decision back to its screen.

## Read a stream

Keep the response type and field names beside the parser. Give screens the same result shape across versions. When a provider changes a field, update its conversion and test both versions through the same caller.

Try the existing library on a record split across two chunks, including a split inside a character. For example, a UTF-8 decoder can join the bytes of `é` before the app gets the text. It doesn't tell you where a JSON record ends. If the library also handles record boundaries, use it. Write custom code only for the gap you reproduced.

For one JSON record per line, test two records in one chunk and a final record without a newline. Check what stays visible after invalid input. Cancel while data is pending and while processing a batch. A cancelled request must never update the next screen.

## Server state

When each page fetches in `useEffect` with its own loading, error, and cancellation code, a change to error handling edits every page. Use TanStack Query or SWR to handle caching, deduping, retries, and focus refetches, and keep components to rendering. When a page refetches after an input changes (such as sort order), include that input in the `cache key` or ignore stale responses.

## Shared behavior

Share behavior as a function the component calls: a `use*` hook in React, a `create*` function in Solid, or a rune-based factory in Svelte 5. Avoid higher-order component wrappers, because stacking wrappers hides which props the component accepts.

## Store slices

A single global store that holds user, theme, cart, coupon, and notifications exposes its whole state layout to every component. Give each area of state its own slice, and make that slice's methods enforce its rules:

```tsx
export const useCart = create<CartState>((set, get) => ({
  items: [],
  coupon: null,
  add(item) {
    if (get().items.some((i) => i.id === item.id)) return;   // no duplicates
    set((s) => ({ items: [...s.items, item] }));
  },
  remove(id) { set((s) => ({ items: s.items.filter((i) => i.id !== id) })); },
  total(): number { /* computes from items and coupon */ },
}));
export const useAuth = create<AuthState>((set) => ({ ... }));
```

Split slices by domain area (auth, cart, theme, wishlist) so components import only the slice they read. In Zustand, read a derived method through a selector that calls it (`useCart((s) => s.total())`), because selecting `s.total` or calling `getState().total()` in render doesn't subscribe to updates.

## Headless components

When two controls share keyboard, selection, and accessibility behavior but need different markup, share the behavior in a hook. Check whether an existing library such as Radix, Headless UI, or Melt UI already covers it.
