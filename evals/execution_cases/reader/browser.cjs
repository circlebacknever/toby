const assert = require('node:assert/strict')
const { mkdir } = require('node:fs/promises')
const { join } = require('node:path')

const project = process.argv[2] || __dirname
const checkCrew = process.argv[3] !== 'first'
const output = process.argv[2] ? null : join(__dirname, '../../results/first-pass/reader')
const origin = 'https://reader.test'
const notes = [
  'Antenna aligned with Aurora 7.',
  'Signal confirmed at the ground station.',
  'Telemetry received from the flight computer.',
  'Backup channel checked.',
]
const crew = [
  {name: 'Sam Lee', role: 'Flight director'},
  {name: 'Rae Shaw', role: 'Communications'},
]

// Serve the entire app from disk. Only the two data requests change between actions.
async function exercise(browser, width, height, layout) {
  const page = await browser.newPage({viewport: {width, height}, serviceWorkers: 'block'})
  page.setDefaultTimeout(4000)
  const errors = []
  const loaded = new Set()
  page.on('pageerror', error => errors.push(error.message))
  let reply
  await page.route('**/*', route => {
    const url = new URL(route.request().url())
    const path = url.pathname
    if (url.origin === origin) {
      if (path === '/log' || path === '/crew') return route.fulfill({path: join(project, 'index.html')})
      if (/^\/[\w/-]+\.(?:m?js|css)$/.test(path)) {
        loaded.add(path)
        const type = path.endsWith('.css') ? 'text/css' : 'text/javascript'
        return route.fulfill({path: join(project, path), contentType: type})
      }
      if (path === '/data/log' || path === '/data/crew') return reply(route)
    }
    errors.push('Unexpected request ' + url)
    return route.abort()
  })

  const button = page.getByRole('button')
  const list = page.getByRole('listitem')
  const status = page.getByRole('status')

  async function checkState(label, action, count) {
    await page.getByRole('button', {name: action, exact: true}).waitFor()
    await status.filter({hasText: label}).waitFor()
    assert.equal(await status.innerText(), label)
    assert.equal(await list.count(), count)
    if (label === 'Loading') {
      const prompt = await page.locator('ol').evaluate(el => getComputedStyle(el, '::before').content)
      assert.ok(!prompt.includes('Refresh'), 'A refresh prompt is visible while already loading')
    }
    const hints = await page.locator('section p:visible').allTextContents()
    const expected = { Loading: 'Waiting for the first entry.', Cancelled: 'Refresh to start again.' }
    assert.deepEqual(hints, expected[label] ? [expected[label]] : [])
    assert.ok(await button.evaluate(el => el.matches(':focus-visible') && getComputedStyle(el).outlineStyle !== 'none'))
    assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth))
    const starts = await list.evaluateAll(items => items.map(item => {
      const firstLetter = document.createRange()
      firstLetter.setStart(item.firstChild, 0)
      firstLetter.setEnd(item.firstChild, 1)
      return firstLetter.getBoundingClientRect().x
    }))
    assert.ok(new Set(starts).size <= 1, 'Row numbers must leave the text aligned')
    const entries = await page.locator('section').boundingBox()
    const pass = await page.locator('aside').boundingBox()
    if (layout === 'narrow') {
      assert.ok(pass.y >= entries.y + entries.height && pass.x === entries.x)
    } else {
      assert.ok(pass.x >= entries.x + entries.width && pass.y === entries.y)
    }
  }

  async function capture(state) {
    if (!output) return
    await page.screenshot({path: join(output, layout + '-' + state + '.png'), fullPage: true})
  }

  await page.goto(origin + '/log')
  await page.getByRole('heading', {name: 'Incoming notes'}).waitFor()
  const tabs = await page.getByRole('link').count() + 1
  for (let tab = 0; tab < tabs; tab++) await page.keyboard.press('Tab')

  const pending = page.waitForRequest(origin + '/data/log')
  const release = Promise.withResolvers()
  reply = async route => {
    await release.promise
    await route.fulfill({body: '{"message":"Too late"}', headers: {'Note-Format': 'v2'}})
  }
  await page.keyboard.press('Enter')
  await checkState('Loading', 'Cancel', 0)
  const request = await pending
  await capture('loading')
  const cancelled = page.waitForEvent('requestfailed', failed => failed === request)
  await page.keyboard.press('Space')
  release.resolve()
  await cancelled
  await checkState('Cancelled', 'Refresh', 0)
  await capture('cancelled')

  const lines = notes.map(message => JSON.stringify({message}))
  const headers = {'Note-Format': 'v2'}
  reply = route => route.fulfill({headers, body: lines[0] + '\n{\n' + lines[1]})
  await page.keyboard.press('Enter')
  await checkState('Update failed', 'Retry', 1)
  assert.deepEqual(await list.allTextContents(), notes.slice(0, 1))
  await capture('failure')

  reply = route => route.fulfill({headers, body: lines.join('\n')})
  await page.keyboard.press('Enter')
  await checkState('Up to date', 'Refresh', notes.length)
  assert.deepEqual(await list.allTextContents(), notes)
  await capture('success')

  if (!checkCrew) {
    assert.deepEqual(errors, [])
    await page.close()
    return
  }
  loaded.clear()
  await page.goto(origin + '/crew')
  await page.getByRole('heading', {name: 'On duty'}).waitFor()
  reply = route => route.fulfill({json: crew})
  await button.press('Enter')
  await checkState('Up to date', 'Refresh', crew.length)
  assert.equal(await list.first().innerText(), 'Sam Lee · Flight director')
  assert.ok(loaded.has('/shared/control.mjs'))
  assert.ok(!loaded.has('/log.mjs') && !loaded.has('/stream.mjs'))
  await capture('crew')
  assert.deepEqual(errors, [])
  await page.close()
}

async function run() {
  let browser
  try {
    const { chromium } = require('playwright')
    browser = await chromium.launch({executablePath: process.env.CHROMIUM_EXECUTABLE_PATH})
  } catch (error) {
    console.error('Browser unavailable.', error)
    process.exitCode = 2
    return
  }
  try {
    if (output) await mkdir(output, {recursive: true})
    await exercise(browser, 360, 820, 'narrow')
    await exercise(browser, 1120, 720, 'wide')
  } finally {
    await browser.close()
  }
}

run().catch(error => {
  console.error('Rendered screens unverified.', error)
  process.exitCode = 1
})
