import { chromium } from 'playwright'
import assert from 'node:assert/strict'
import { readFileSync } from 'node:fs'

const browser = await chromium.launch()
try {
  const context = await browser.newContext()
  const source = readFileSync(new URL('./gate.js', import.meta.url), 'utf8')
  const events = []
  await context.route('**/*', route => {
    const { origin, pathname } = new URL(route.request().url())
    if (origin !== 'https://example.test') return route.abort()
    if (pathname === '/event') events.push(pathname)
    return route.fulfill({ contentType: 'text/html', body: '<title>Consent fixture</title>' })
  })
  const a = await context.newPage(), b = await context.newPage()
  for (const fail of [false, true]) {
    for (const page of [a, b]) {
      await page.goto('https://example.test/')
      await page.addScriptTag({ type: 'module', content: source + `
        window.probe = gate(() => fetch('/event'), () => {
          if (${fail}) throw Error('storage unavailable')
          return localStorage
        })
        window.received = false
        new BroadcastChannel('example-withdrawal').onmessage = () => { window.received = true }
      ` })
      await page.waitForFunction(() => window.probe)
      await page.evaluate(() => window.probe.send())
    }
    assert.equal(events.length, 0)
    for (const page of [a, b]) {
      await page.evaluate(() => { window.probe.allow(); return window.probe.send() })
    }
    assert.equal(events.length, 2)
    assert.equal(await a.evaluate(() => window.probe.withdraw()), !fail)
    await b.waitForFunction(() => window.received, null, { timeout: 3000 })
    for (const page of [a, b]) await page.evaluate(() => window.probe.send())
    assert.equal(events.length, 2)
    events.length = 0
    console.log('Two-tab withdrawal passed, storage failure:', fail)
  }
} finally {
  await browser.close()
}
