# Choosing a pattern

Check which parts of the code would need to change for the next case.

## One rule

Show `[deleted]` everywhere the app displays a deleted user’s name.

```python
def display_name(user):
    if user.deleted:
        return "[deleted]"
    return f"{user.first} {user.last}"
```

If every screen calls `display_name`, change that function. If `User` already has a method for displaying names, use that method everywhere. A second function that only calls the first gives readers another place to look.

## One choice

Every preview accepts the same `file` argument. With `Record<FileKind, ...>`, TypeScript reports a missing preview when you add a file type.

```tsx
const previews: Record<FileKind, FC<{ file: FileMeta }>> = {
  pdf: PdfPreview,
  csv: CsvPreview,
  image: ImagePreview,
}

function FilePreview({ file }: { file: FileMeta }) {
  const Preview = previews[file.kind]
  return <Preview file={file} />
}
```

Icons and previews can change separately. Give each its own table with an entry for every file type. Check for unknown file types when you read the request, before you use either table.

Use the tools your framework provides for platform differences. In React Native, use `Platform.select` for styles or separate `.ios.tsx` and `.android.tsx` files for different components.

## Different inputs

An insert needs text. An erase needs a count. A switch lets TypeScript check which field you can read in each case. If you add an edit without handling it, the call to `assertNever` fails to compile.

```ts
type Edit =
  | { kind: "insert", text: string }
  | { kind: "erase", count: number }

function applyEdit(state: State, edit: Edit): State {
  switch (edit.kind) {
    case "insert": return insertText(state, edit.text)
    case "erase": return eraseLast(state, edit.count)
    default: return assertNever(edit)
  }
}

function assertNever(_value: never): never {
  throw new Error("Unsupported edit")
}
```

## Ordered steps

Trim the label and wrap it to fit the printer. Older printers also need characters like `ß` converted to `ss` before the line breaks are calculated. Choose the steps once per printer. Each step takes text and returns text.

```python
def format_label(text, steps):
    for step in steps:
        text = step(text)
    return text


standard = (trim, wrap)
legacy = (trim, transliterate, wrap)
```

Test both formats with `ß` at the end of a line. The extra character can change where the line breaks. Keep printer checks out of `wrap`. If all printers use the same two steps, write `wrap(trim(text))`.

## Payment providers

Checkout calls `authorize` to ask whether the provider will allow a payment. Choose the provider at startup. Translate each provider’s errors into the errors checkout already handles. Run the same approval, decline, and timeout tests for both providers.

Suppose only the account that authorized a payment can collect or cancel it. Return an authorization object whose `capture` and `void` methods use that account. Checkout never has to pick the account again. See `solid.md` for a batch example.

## External plugins

Use a registry when third parties can add handlers after the application ships. Register each handler at startup. Reject duplicate keys and define how to handle unknown ones. If you ship all the handlers together, use a lookup table.
