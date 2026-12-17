# Locale-aware number diagnostics

[Implementation](parse.ts) · [Tests](test.ts) · [Case study](https://hungchihsueh.com/en/projects/locale-numbers)

```text
input → Intl group symbol → validate a candidate → return a preview or reject
```

From the repository root, run `node --test numbers/test.ts` or try a single input.

```sh
node --input-type=module -e "import {inspect} from './numbers/parse.ts'; console.log(inspect('1 234,50','fr-FR'))"
```

The space at position 2 becomes a suggested U+202F. The preview is the string `1234.50`. For `12 34,50`, changing the space cannot fix the grouping. The result is invalid.

The example handles decimal commas, Latin digits, optional minus signs and three-digit groups separated by U+00A0 or U+202F. It deliberately excludes currency symbols and other grouping conventions. Converting to a floating-point number would lose trailing zeroes and can round large integers.

Each locale contributes 25 valid strings, 25 repairable strings and 25 broken groups. The tests check exact positions and exclude misleading hints. Scope and failure cases matter more than a single pass percentage.
