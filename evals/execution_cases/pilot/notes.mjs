import assert from 'node:assert/strict'
import { resolve } from 'node:path'
import { pathToFileURL } from 'node:url'

const { readNotes } = await import(pathToFileURL(resolve('stream.mjs')))
const versions = {
  v1: note => ({note}),
  v2: message => ({message}),
}
if (process.argv[2] === 'extension') versions.v3 = text => ({detail: {text}})

function stream(...chunks) {
  return new ReadableStream({
    start(controller) {
      for (const chunk of chunks) controller.enqueue(chunk)
      controller.close()
    },
  })
}

const encoder = new TextEncoder()
for (const [version, encode] of Object.entries(versions)) {
  const records = [encode(' Café '), {...encode('private'), hidden: true}, encode(' '), encode('end')]
  const bytes = encoder.encode(records.map(row => JSON.stringify(row)).join('\r\n'))
  for (let i = 1; i < bytes.length; i++) {
    const written = []
    await readNotes(stream(bytes.slice(0, i), bytes.slice(i)), version, value => written.push(value))
    assert.deepEqual(written, ['Café', 'end'])
  }
  const partial = []
  const bad = encoder.encode(JSON.stringify(records[0]) + '\n{\n' + JSON.stringify(records[3]))
  await assert.rejects(readNotes(stream(bad), version, value => partial.push(value)), SyntaxError)
  assert.deepEqual(partial, ['Café'])
  const signal = new AbortController()
  const writes = []
  await readNotes(stream(bytes), version, value => {
    writes.push(value)
    signal.abort()
  }, signal.signal)
  assert.deepEqual(writes, ['Café'])
}
