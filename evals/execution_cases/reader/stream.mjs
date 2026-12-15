// Each record is a JSON object on one line. Only the text field changed in v2.
const formats = new Map([
  ['v1', row => ({text: row?.note, hidden: row?.hidden})],
  ['v2', row => ({text: row?.message, hidden: row?.hidden})],
])

/** Reject invalid text before writing. Private and empty notes stay off screen. */
export function writeNote(note, write) {
  if (typeof note.text !== 'string') throw new SyntaxError('Invalid note')
  if (note.hidden) return
  const text = note.text.trim()
  if (!text) return
  write(text)
}

/** Write complete notes in order. Failure or cancellation leaves earlier writes intact. */
export async function readNotes(body, version, write, signal) {
  const decode = formats.get(version)
  if (!decode) throw new SyntaxError('Unknown note format')
  const text = body.pipeThrough(new TextDecoderStream('utf-8', {fatal: true}), {signal})
  let pending = ''
  try {
    for await (const chunk of text) {
      const lines = (pending + chunk).split('\n')
      pending = lines.pop()
      // One chunk can contain more records after a write cancels the request.
      for (const line of lines) {
        if (signal?.aborted) return
        writeNote(decode(JSON.parse(line)), write)
      }
    }
    if (pending && !signal?.aborted) writeNote(decode(JSON.parse(pending)), write)
  } catch (error) {
    if (!signal?.aborted || error !== signal.reason) throw error
  }
}
