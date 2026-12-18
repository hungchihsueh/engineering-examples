# Measuring the GiST tradeoff

Run the API with Compose, then use 'docker compose exec -T api python -m benchmark.run > benchmark.json'. The script creates a temporary grid in its own connection. It compares the same query with and without one GiST index. The primary-key index is available in both states. The fixture and index disappear at transaction end.

The default grid has 90,000 polygons. Each workload warms the query three times and records 30 EXPLAIN ANALYZE executions per state. SELECT then checks that IDs, order and areas are identical. The report includes the median, nearest-rank p95, buffer statistics and a representative JSON plan. Run with '--side 60 --runs 5' for a quick correctness check. Plans and timing can vary with hardware, statistics, caches and cost settings.

The narrow box has a small set of matches. Another box has no matches. The wide box covers the grid and demonstrates why the ordered primary key plus LIMIT may be cheaper than the GiST index. These timings measure database execution in a warmed local session, including the query's geometry operations. HTTP, network, connection-pool latency and competing users require separate measurement.

中文說明：基準比較同一條查詢和同一批合成資料，只改空間索引。保留主鍵索引並讓規劃器自行選擇。結果含逐次耗時、取樣查詢計畫與緩衝區資訊。

## Sample measurements · 18 December 2026

Both runs used the same 90,000 cells and 30 samples per case, with 3 warm-ups. All result rows and areas matched across index states. Times below are medians in milliseconds.

| Query | Returned rows | PostgreSQL 18.7 native, before → after | PostgreSQL 17.5 in Compose, before → after |
| --- | ---: | ---: | ---: |
| Narrow box | 64 | 15.957 → 0.714 | 599.122 → 29.091 |
| Empty box | 0 | 14.719 → 0.004 | 778.926 → 0.221 |
| Wide box | 101 | 1.107 → 1.104 | 37.577 → 39.622 |

The narrow and empty queries switched from an ordered primary-key scan to GiST-based access. The wide box still used the primary key and stopped at the page limit. In both runs the added index occupied 3,760,128 bytes (about 3.59 MiB). The Compose run used an emulated Linux/amd64 PostgreSQL container on Apple Silicon, so neither the absolute times nor their differences from the native run represent deployment latency.

[Native plans and samples](sample-native.json) · [Compose plans and samples](sample-compose.json)
