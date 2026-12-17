# Detecting an unexpected fallback download

[Playwright check](check.js) · [Incident and verification](https://hungchihsueh.com/en/projects/portfolio)

```text
fresh browser context → route and font readiness → inspect requests → fail on full font
```

Run the browser commands in the [quick start](../README.md#quick-start). The script loads 40 page/viewport combinations in sequence, using fresh contexts at 390 and 1366 CSS pixels. It checks the final route, HTTP status and the embedded subset and a control request for VT323. A request for the full Cubic_11.woff2 fails the run even if the page looks correct.

The live site can change. A renamed control file requires review. These checks cover initial loads in Chromium. They do not measure Core Web Vitals, prove glyph quality or cover later interactions. The earlier issue involved an arrow missing from the embedded subset.
