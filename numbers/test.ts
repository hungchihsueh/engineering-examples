import test from 'node:test'
import assert from 'node:assert/strict'
import {inspect} from './parse.ts'

const locales = 'fr-FR fr-CA ru-RU pl-PL sv-SE fi-FI cs-CZ nb-NO uk-UA sk-SK hu-HU pt-PT'
for (const locale of locales.split(' ')) {
  test(locale + ' | 25 valid + 25 spacing + 25 invalid', () => {
    const nf = new Intl.NumberFormat(locale)
    for (let i=1; i<=25; i++) {
      const n = 1234567 + 31*i + 0.25
      const original = nf.format(n)
      const ascii = original.replace(/[\u202f\u00a0]/g,' ')
      assert.deepEqual(inspect(original,locale), {kind:'valid',decimal:n.toFixed(2)})
      assert.deepEqual(inspect(ascii,locale), {
        kind:'spacing',positions:[2,6],preview:n.toFixed(2),
        replaceWith:original[1] === '\u202f' ? 'U+202F' : 'U+00A0'
      })
      assert.equal(inspect(ascii.slice(0,2)+ascii.slice(3),locale).kind,'invalid')
    }
  })
}
test('precision, malformed groups and unsupported locale', () => {
  assert.deepEqual(inspect('9007199254740993,00','fr-FR'),{kind:'valid',decimal:'9007199254740993.00'})
  for (const s of ['12 34,50','1  234','1 234,','', '1e2']) assert.equal(inspect(s,'fr-FR').kind,'invalid')
  assert.throws(()=>inspect('1,234','en-US'),RangeError)
})
