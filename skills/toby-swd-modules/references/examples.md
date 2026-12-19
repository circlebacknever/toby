# Module examples

These examples show how to move work into a module so callers can make fewer decisions.

---

## Read one request

A team divides HTTP handling between two classes. `RequestReader` reads socket bytes into a string. `RequestParser` parses that string into a request object.

The reader needs to inspect the headers to tell where the request body ends. For example, when a request uses `Content-Length`, the reader needs that byte count. Both classes depend on how HTTP encodes requests, and callers have to use them in sequence.

Put the two steps behind `Request.receive(socket)`. A caller gets a parsed request in one call. If the body uses a different length field, update the reader and parser in the same module.

---

## Calculate retry delays

A retrying transport needs a retry interval, and the first draft exposes `retry_interval_ms` as a required parameter for operators to set.

If the transport already measures round-trip latency, let it use those measurements to choose how long to wait before another attempt. The caller can make a request without estimating a delay. Add an optional override only when a test or environment needs to control the delay.

---

## Share current user

`AvatarMenu`, four levels below `App`, needs `currentUser`. Passing `currentUser` through `App → Layout → Header → Toolbar → AvatarMenu` forces three intermediate components to declare a prop they don't read.

Provide a small, stable `CurrentUserContext` near `App` and read it in `AvatarMenu`. Remove the prop from the intermediate components. Call `<UserMenu>` directly if `<UserMenuWrapper>` only forwards the same props.

---

## Render one row

A team splits a list row into `<RowContainer>`, `<RowInner>`, `<RowText>`, `<RowMeta>`, and `<RowChrome>`. Each component is five lines, has one caller, and shares state with the others.

Render the list item in one `<Row>` component so a reader can trace its state and markup together. If another component also formats the same amount for the current locale, extract that rule into a function both can call.
