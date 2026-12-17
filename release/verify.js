import {createHash} from 'node:crypto'

export const digest = bytes => createHash('sha256').update(bytes).digest('hex')

// Callers supply a trusted manifest and a reader. Keep I/O bounded and count retries.
export async function verify(manifest, read, concurrency=4) {
  if (!Number.isInteger(concurrency) || concurrency < 1) throw RangeError('Invalid concurrency')
  let cursor=0
  const results = new Array(manifest.length)
  async function worker() {
    while (cursor < manifest.length) {
      const index = cursor++
      const {path, expected} = manifest[index]
      for (let attempt=1; attempt<=2; attempt++) {
        try {
          const actual = digest(await read(path))
          results[index] = {path,attempt,status:actual === expected ? 'match' : 'mismatch'}
          break
        } catch (error) {
          if (attempt === 1 && error.code === 'ECONNRESET') continue
          results[index] = {path,attempt,status:'unavailable'}
          break
        }
      }
    }
  }
  await Promise.all(Array.from({length:Math.min(concurrency, manifest.length)}, worker))
  return results
}
