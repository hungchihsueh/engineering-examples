import {chromium} from 'playwright'
import assert from 'node:assert/strict'

const origin = 'https://hungchihsueh.com'
const paths = ['', '/projects/sites', '/projects/locale-numbers', '/projects/portfolio', '/privacy',
  '/projects/spatial-analysis', '/frontend', '/full-stack', '/profile', '/process']
const browser = await chromium.launch()
try {
  for (const width of [390,1366]) for (const lang of ['en','zh-TW']) for (const route of paths) {
    const page = await browser.newPage({viewport:{width,height:844},serviceWorkers:'block'})
    const requests = []
    page.on('request', req => {
      if (req.resourceType()==='font' && /^https?:/.test(req.url())) requests.push(new URL(req.url()).pathname)
    })
    const path = '/' + lang + route
    const response = await page.goto(origin + path)
    assert.equal(response.status(),200,path)
    assert.equal(new URL(page.url()).pathname,path)
    await page.evaluate(async()=>{await document.fonts.ready})
    const loaded = await page.evaluate(()=>Array.from(document.fonts, f=>[f.family,f.status]))
    assert.ok(loaded.some(([name,state])=>name.includes('Subset') && state==='loaded'),path+' missing inline subset')
    assert.ok(requests.includes('/fonts/vt323.woff2'),path+' missing control font')
    assert.ok(!requests.some(p=>p.endsWith('/Cubic_11.woff2')),path+' requested full fallback')
    console.log(width,path,requests.join(' '))
    await page.close()
  }
} finally { await browser.close() }
