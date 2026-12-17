type Result =
  | { kind: 'valid', decimal: string }
  | { kind: 'spacing', positions: number[], replaceWith: string, preview: string }
  | { kind: 'invalid' }

// A deliberately narrow grammar for grouped Latin digits and decimal commas.
export function inspect(input: string, locale: string): Result {
  const parts = new Intl.NumberFormat(locale).formatToParts(1234567.8)
  const sep = parts.find(p => p.type === 'group')?.value
  if (!sep || !['\u202f', '\u00a0'].includes(sep) ||
      !parts.some(p => p.type === 'decimal' && p.value === ',')) {
    throw new RangeError('Expected a space-grouped decimal-comma locale')
  }
  const candidate = input.replaceAll(' ', sep)
  const grammar = new RegExp('^-?(?:[0-9]+|[0-9]{1,3}(?:' + sep + '[0-9]{3})+)(?:,[0-9]+)?$')
  if (!grammar.test(candidate)) return {kind: 'invalid'}
  const decimal = candidate.replaceAll(sep, '').replace(',', '.')
  const positions = [...input].flatMap((c,i) => c === ' ' ? [i+1] : [])
  if (!positions.length) return {kind: 'valid', decimal}
  const replaceWith = sep === '\u202f' ? 'U+202F' : 'U+00A0'
  return {kind: 'spacing', positions, replaceWith, preview: decimal}
}
