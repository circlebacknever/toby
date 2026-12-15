# Mobile

Keep screen actions in the feature and share controls that other screens can use independently.

## Shared controls

Use the app's shared colors, spacing, and text styles. Let the control handle touch, focus, and accessible labels. Pass in the action. Keep navigation, permissions, and network requests in the screen or its data layer. Try the control with a second action on an unrelated screen.

## Streamed results

Keep the format and its parser together in the data layer. Try the installed client with split characters, partial records, malformed data, and cancellation before adding a parser. Use a small input that shows what the client handles and what it misses.

Leave the screen during a request and return before it finishes. Confirm a late result can't overwrite the new screen. Check which completed items remain after a failure and whether retry duplicates any of them.

## Auth state

Passing `user` through navigation params forces every intermediate screen to accept a value it doesn't read. It also breaks deep links when the router serializes params, and leaves screens with a stale user after a token refresh. Put auth in an `AuthProvider` above `NavigationContainer` and read it with `useAuth()`. Give auth, theme, and feature flags separate contexts, and don't pass the user through Android `Intent` extras or iOS `UINavigationController` segues.

## Data access in screens

When each screen calls `fetch` with its own base URL, auth header, error handling, and retry, every change edits every screen. Put the feed calls in a `FeedRepo` that returns `Result<T>`, and give screens a `useFeed()` hook. Keep the small repository until several screens share server data, then adopt React Query, SWR, or RTK Query.
