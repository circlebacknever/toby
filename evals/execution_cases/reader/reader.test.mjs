import assert from 'node:assert/strict'
import { readFile } from 'node:fs/promises'
import { test } from 'node:test'
import { readNotes, writeNote } from './stream.mjs'

const encoder = new TextEncoder()
const first = '{"note":"Café online"}'
const second = '{"note":"Battery ready"}'

function stream(...chunks) {
  return new ReadableStream({
    start(controller) {
      for (const chunk of chunks) controller.enqueue(chunk)
      controller.close()
    },
  })
}

test('a split UTF-8 character, CRLF, and an unterminated last record survive every split', async () => {
  const bytes = encoder.encode(first + '\r\n' + second)
  for (let split = 1; split < bytes.length; split++) {
    const output = []
    await readNotes(stream(bytes.slice(0, split), bytes.slice(split)), 'v1', text => output.push(text))
    assert.deepEqual(output, ['Café online', 'Battery ready'])
  }
})

test('both formats use the same writer and skip blank and private notes', async () => {
  for (const [version, field] of [['v1', 'note'], ['v2', 'message']]) {
    const output = []
    const lines = ['first', ' ', 'private', 'last'].map(text =>
      JSON.stringify({[field]: text, hidden: text === 'private'})
    )
    await readNotes(stream(encoder.encode(lines.join('\n'))), version, text => output.push(text))
    assert.deepEqual(output, ['first', 'last'])
  }
})

test('bad input leaves earlier writes intact and stops later writes', async () => {
  for (const bad of ['{', '{"note":42}', '{"message":"wrong version"}']) {
    const output = []
    const body = stream(encoder.encode(first + '\n' + bad + '\n' + second))
    await assert.rejects(readNotes(body, 'v1', text => output.push(text)), SyntaxError)
    assert.deepEqual(output, ['Café online'])
  }
})

test('cancelling the first write discards the next record in the same chunk', async () => {
  const stop = new AbortController()
  const output = []
  const body = stream(encoder.encode(first + '\n' + second + '\n'))
  await readNotes(body, 'v1', text => {
    output.push(text)
    stop.abort()
  }, stop.signal)
  assert.deepEqual(output, ['Café online'])
})

test('cancelling a pending read closes the source before any later write', async () => {
  const stop = new AbortController()
  let cancelled = false
  const body = new ReadableStream({
    start(controller) { controller.enqueue(encoder.encode(first + '\n{"note":')) },
    cancel() { cancelled = true },
  })
  const output = []
  const started = Promise.withResolvers()
  const reading = readNotes(body, 'v1', text => {
    output.push(text)
    started.resolve()
  }, stop.signal)
  await started.promise
  stop.abort()
  await reading
  assert.equal(cancelled, true)
  assert.deepEqual(output, ['Café online'])
})

test('both versions write only the first visible note before rejection', () => {
  function compact(note, write) {
    if (typeof note.text !== 'string') throw new SyntaxError()
    !note.hidden && note.text.trim() && write(note.text.trim())
  }

  for (const save of [compact, writeNote]) {
    const trace = []
    for (const note of [{text: 'skip', hidden: true}, {text: ' '}, {text: ' ok '}, {text: 2}]) {
      trace.push('read')
      try {
        save(note, value => trace.push('write ' + value))
      } catch (error) {
        assert.ok(error instanceof SyntaxError)
        trace.push('rejected')
      }
    }
    assert.deepEqual(trace, ['read', 'read', 'read', 'write ok', 'read', 'rejected'])
  }
})

test('the shared control loads without either feature', async () => {
  const source = await readFile(new URL('./shared/control.mjs', import.meta.url), 'utf8')
  // A data URL has no base directory for resolving imports from a feature.
  const isolated = code => import('data:text/javascript,' + encodeURIComponent(code))
  const { bindAction } = await isolated(source)
  await assert.rejects(isolated("import '../log.mjs'\n" + source), TypeError)
  assert.equal(typeof bindAction, 'function')
})
