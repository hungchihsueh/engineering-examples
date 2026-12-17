# Checking a release manifest

[Verifier](verify.js) · [Tests](test.js) · [Original deployment case](https://hungchihsueh.com/en/projects/sites)

```text
expected hash + path → four readers → compare bytes → ordered report
```

Run `node --test release/test.js` at the root. The fixture creates paths and HTML in memory. The first eight reads fail once, so 20,546 match immediately and eight match on retry. No network requests are made.

A second fixture expects a mismatch, an interrupted read that fails twice and a missing page. Only a connection reset gets one retry. Real deployments may need backoff and rate limits.

Use exact hashes for byte-preserving delivery. If an edge service injects markup, inspect the diff before choosing an additional semantic check. Equal hashes cannot establish keyboard accessibility or visual correctness.
