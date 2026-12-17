import test from 'node:test'
import assert from 'node:assert/strict'
import {inspect} from '../numbers/parse.ts'
import {digest, verify} from '../release/verify.js'

test('release verification catches a changed French separator before suggesting a repair', async () => {
  const path = '/fr-FR/amount'
  const original = '1\u202f234,50'
  const manifest = [{path, expected: digest(original)}]
  const live = '1 234,50'

  const [diff] = await verify(manifest, async () => live)
  assert.equal(diff.status, 'mismatch')
  const diagnosis = inspect(live, 'fr-FR')
  assert.equal(diagnosis.kind, 'spacing')
  assert.deepEqual(diagnosis.positions, [2])
  assert.equal(diagnosis.replaceWith, 'U+202F')
  assert.equal(diagnosis.preview, '1234.50')

  // Simulate a reviewed correction in memory. Never rewrite a live response.
  const corrected = live.replace(' ', '\u202f')
  assert.deepEqual(inspect(corrected, 'fr-FR'), {kind: 'valid', decimal: '1234.50'})
  const [recheck] = await verify(manifest, async () => corrected)
  assert.equal(recheck.status, 'match')
})

test('a digest mismatch alone does not justify a whitespace correction', async () => {
  const manifest = [{path: '/fr-FR/amount', expected: digest('1\u202f234,50')}]
  const malformed = '12 34,50'
  const [diff] = await verify(manifest, async () => malformed)
  assert.equal(diff.status, 'mismatch')
  assert.deepEqual(inspect(malformed, 'fr-FR'), {kind: 'invalid'})
})
