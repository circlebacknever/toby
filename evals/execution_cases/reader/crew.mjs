export const title = 'On duty'

/** Replace the roster only after the full response arrives. */
export async function load(signal, append) {
  const response = await fetch('/data/crew', {signal})
  if (!response.ok) throw new Error('Roster unavailable')
  const roster = await response.json()
  if (signal.aborted) return
  for (const {name, role} of roster) append(name + ' · ' + role)
}
