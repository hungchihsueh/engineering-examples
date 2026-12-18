# Engineering examples · 工程驗證範例

Six small checks for mistakes that can survive a happy-path demo. Start with the [tests](numbers/test.ts) or the [spatial query](spatial/check.sql). Each example is independently runnable. [中文導讀](#中文導讀)

| Question | Run | Evidence |
| --- | --- | --- |
| [Can a space be repaired safely?](numbers/) | `npm test` | 900 generated inputs across 12 locales plus boundary checks |
| [Did every page match?](release/) | `npm test` | 20,554 **synthetic** HTML documents, 8 injected interruptions and a failure test |
| [Did the browser fetch the full font?](fonts/) | `npm run test:fonts` | 2 languages × 10 routes × 2 widths on my live portfolio |
| [Do overlapping boxes imply intersecting shapes?](spatial/) | `npm run test:gis` | 4 synthetic PostGIS cases, including a hole and a touching edge |
| [Can withdrawal survive a storage failure?](consent/) | `npm run test:consent` | Two tabs, intercepted events, normal and failing storage |
| [Can a stale writer win?](transactions/) | `npm run test:race` | PostgreSQL lock wait, commit, rollback and replay |

```mermaid
flowchart LR
  M[Opt in twice] --> N[Withdraw in one tab] --> O[Count intercepted requests]
  P[Lock one row] --> Q[Observe blocked writer] --> R[Check revision after commit or rollback]
  A[Generated text] --> B[Intl grouping validation] --> C[Correction or rejection]
  D[Build manifest] --> E[Bounded reader] --> F[SHA-256 results]
  G[Fresh Chromium context] --> H[Font request log] --> I[Regression assertion]
  J[Synthetic polygons] --> K[Bounding boxes] --> L[Exact spatial predicate]
```

## Geospatial Data API

[Run the FastAPI and PostGIS demo](geospatial-api/) with Docker Compose. The API validates a map selection, pages matches by ID and measures overlap in square metres. [Compare PostGIS plans](geospatial-api/benchmark/) with the same synthetic grid before and after a GiST index.

## Design decisions

| Failure mode | Decision and tradeoff | Case study |
| --- | --- | --- |
| A parser silently changes an amount | [Suggest a separator](numbers/test.ts) only when the entire corrected string validates. Ambiguous input requires a human decision. | [Number input](https://hungchihsueh.com/en/projects/locale-numbers) |
| A retry hides a stale page | [Retry a transient read](release/test.js) and still compare the digest. Retain mismatches and permanent errors in manifest order. | [Sites release](https://hungchihsueh.com/en/projects/sites) |
| A missing glyph looks right but triggers an extra download | [Track requests](fonts/check.js) in fresh Chromium contexts. The full font remains available for dynamic text. The checks depend on the live site. | [Font loading](https://hungchihsueh.com/en/projects/portfolio) |
| A site falls inside a polygon’s hole | [Use the box as a candidate filter](spatial/check.sql), then check the geometry. A shared edge counts as an intersection but has zero area. | [Site analysis](https://hungchihsueh.com/en/projects/spatial-analysis) |
| Withdrawal fails to persist | Stop locally before notifying other tabs. Each new document starts disabled. | [Consent](consent/) |
| A valid snapshot is stale | Check the revision in the write, then inspect the returned rows. | [Concurrency](transactions/) |

## Continuous integration

[Verification runs](https://github.com/hungchihsueh/engineering-examples/actions/workflows/verify.yml) run on pull requests, pushes to main and manual dispatch. The Node.js tests use local fixtures, the SQL checks use a disposable PostGIS service and the Chromium job makes 40 fresh page visits to the public portfolio. A live-site outage can fail the browser job independently of the offline checks.

## Quick start

Use Node.js 22.18+ with full ICU. The first two examples run offline with built-in modules.

```sh
npm test
```

The [integration tests](tests/locale-release.test.ts) simulate a French number changing during release. A digest mismatch catches the change. The parser then distinguishes a misplaced ASCII space from malformed grouping. The tests only use in-memory fixtures.

For the live browser check, install the pinned dependency and Chromium.

```sh
npm ci
npx playwright install chromium
npm run test:consent
npm run test:fonts
```

For SQL, point psql at a **disposable** database with PostGIS enabled. See [setup and expected rows](spatial/). The [transaction check](transactions/) also needs a scratch PostgreSQL database and Python 3.10+.

## 中文導讀

這六個範例使用獨立程式碼。字型案例連至[個人官網](https://hungchihsueh.com/zh-TW)，其他案例使用合成資料。目錄範例重現驗證規模，原始正式站的測量方式見 [Sites 案例](https://hungchihsueh.com/zh-TW/projects/sites)。

- [數字解析](numbers/)只在替換後整串有效時提示修正，保留原始輸入與小數精度。
- [發布驗證](release/)區分內容不符和讀取失敗，避免把失敗頁面漏算成成功。
- [字型載入](fonts/)檢查瀏覽器的實際請求，頁面仍能正常顯示時也可找出多餘下載。
- [空間查詢](spatial/)比較外框相交、幾何相交與交集面積。資料只用示意座標。

在 [GitHub Actions](https://github.com/hungchihsueh/engineering-examples/actions/workflows/verify.yml) 可分別查看離線測試、PostGIS 查詢與正式站字型檢查。發布範例的 20,554 頁是合成資料，正式站結果另見各案例。

Built with Codex assistance. The examples use no employer source code, customer records, credentials or private infrastructure.

[跨分頁撤回](consent/)使用攔截的模擬事件。[併發還原](transactions/)使用獨立 PostgreSQL 測試庫。兩者由 Codex 協助建立。

[地理空間資料 API](geospatial-api/#繁體中文) 使用 FastAPI 與 PostGIS，包含 Compose、遷移、整合測試及索引量測。
