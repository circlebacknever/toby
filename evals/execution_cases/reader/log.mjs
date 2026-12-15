import { readNotes } from './stream.mjs'

export const title = 'Incoming notes'

/** Show each public note as soon as its complete record arrives. */
export async function load(signal, append) {
  const response = await fetch('/data/log', {signal})
  if (!response.ok) throw new Error('Log unavailable')
  await readNotes(response.body, response.headers.get('Note-Format'), append, signal)
}
