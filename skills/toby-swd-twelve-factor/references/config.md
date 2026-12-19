# Config

Decide where a value comes from by asking who needs to change it.

| Who changes it? | Where to put it |
| --- | --- |
| An operator switches providers, credentials, endpoints, or a timeout between deployments. | Read it from the environment, even for a single caller. Document units, bounds, and any default. |
| The product team changes which reports can be archived. | Keep the eligibility rule in the archive operation. |
| An account owner chooses a plan or preference. | Use the account record and check permissions on the server. |
| A team releases a change gradually. | Use `toby-swd-flags`. |
| A provider changes the response format. | Convert the provider's receipt to the app's result in its adapter. |

## Start the service

1. Read `process.env`, `os.environ`, or `import.meta.env` in one config module. Parse values once into immutable, typed settings. Reject missing or invalid settings before accepting work. Only require credentials for the selected provider.
2. Select the provider once. Build shared clients, loggers, and pools at startup. If a pool opens sockets before a fork, create it in `post_fork`. Use a separate client per request if its credentials or lifetime require one. Follow `toby-swd-architecture` when passing clients to callers.
3. Report invalid field names without the values. List exactly which settings are safe to show. Pass credentials straight to the client. Freezing a settings object doesn't remove secrets from JSON.

## Example

The archive service accepts timeouts from 1 to 60,000 milliseconds. Each client receives its own key. Only the provider name and timeout appear in diagnostics.

```ts
type Env = Record<string, string | undefined>
type Client = { archive(id: string): Promise<string> }
type Connect = (key: string, timeoutMs: number) => Client

function startArchive(env: Env, clients: ReadonlyMap<string, Connect>) {
  const provider = env.ARCHIVE_PROVIDER ?? ""
  const connect = clients.get(provider)
  if (!connect) throw new Error("Invalid ARCHIVE_PROVIDER")

  const raw = env.ARCHIVE_TIMEOUT_MS ?? ""
  const timeoutMs = Number(raw)
  if (!/^[0-9]{1,5}$/.test(raw) || timeoutMs < 1 || timeoutMs > 60000) {
    throw new Error("Invalid ARCHIVE_TIMEOUT_MS")
  }

  const field = `${provider.toUpperCase()}_KEY`
  const key = env[field]
  if (!key?.trim()) throw new Error(`Missing ${field}`)

  const diagnostics = Object.freeze({ provider, timeoutMs })
  const client = connect(key, timeoutMs)
  return { client, diagnostics }
}
```

At startup, pass `process.env` and a map such as `new Map([["north", connectNorth], ["south", connectSouth]])`. Serialize only `diagnostics`. Never log the client, a connection URL with credentials, or a raw validation error.

## Check the settings

Run the same request with each provider and a different timeout. Inspect the outgoing request and the receipt the caller gets back. Try a missing key, an unknown provider, and an invalid timeout. Check that startup fails before it builds a client. Search the serialized settings, logs, and errors for both test secrets.

## Client bundles

- Validate `VITE_*`, `NEXT_PUBLIC_*`, and `EXPO_PUBLIC_*` variables in one config module. Run the same schema in `vite.config.ts`, `next.config.js`, or `app.config.ts` so missing variables fail the build.
- Next.js and Expo replace client env vars only when you write the full property name (`process.env.EXPO_PUBLIC_API_URL`), so pass each variable explicitly to the validator.
- Every `VITE_*`, `NEXT_PUBLIC_*`, and `EXPO_PUBLIC_*` value ships in the public bundle, so keep secrets on the server.
- Use the project’s flag module for remote flags. Follow `toby-swd-flags` to decide when it’s safe to use a cached value.
