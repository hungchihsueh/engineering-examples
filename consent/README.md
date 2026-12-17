# Can a second tab keep sending events after withdrawal?

Run `npm ci`, `npx playwright install chromium`, then `npm run test:consent`.

Two Chromium tabs share a synthetic HTTPS origin. Playwright intercepts every request. Only explicit, per-document consent enables the mock event sender. Withdrawal closes the local gate first and sends a BroadcastChannel message before attempting storage. A failed write returns false so a UI can warn the user. There is no persistent opt-in to restore after a reload.

Expect zero requests initially, two after both tabs opt in and zero additional requests after the other tab receives withdrawal. The positive control catches a sender that never works. The second pass throws on storage access. To challenge the test, remove the channel handler and run it again.

Delivery is asynchronous. In-flight requests cannot be recalled. This example assumes BroadcastChannel support and a shared storage partition. It does not test a real analytics SDK, cookie removal or compliance. The storage listener is a fallback, not independently isolated in this test.

中文導讀：兩個分頁各自同意，任一頁撤回時先停送，再通知另一頁。刻意讓儲存失敗，確認撤回仍能傳遞。只用合成事件，沒有向分析服務送資料。

Created with Codex assistance as an independent teaching example.
