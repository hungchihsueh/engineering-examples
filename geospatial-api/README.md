# Geospatial Data API

A read-only FastAPI service that checks a rectangular map selection against synthetic zones. It demonstrates request validation, versioned schema changes, spatial queries, keyset pagination, and measured index tradeoffs.

[繁體中文](#繁體中文) · [Benchmark](benchmark/README.md) · [CI](https://github.com/hungchihsueh/engineering-examples/actions/workflows/geospatial-api.yml)

~~~mermaid
flowchart LR
  B[Map bounds and cursor] --> F[FastAPI validation]
  F --> S[SQLAlchemy bound parameters]
  S --> G[PostGIS ST_Intersects and GiST]
  G --> P[Page ordered by zone ID]
  P --> A[Measure polygonal overlap in m²]
~~~

## Run on your machine

From this directory, run the following with Docker Compose v2 or later. The PostGIS image is linux/amd64. Apple Silicon needs Docker's amd64 emulation. The API port defaults to 8012 and can be changed with GEO_HTTP_PORT.

~~~sh
docker compose build setup
docker compose up --detach --wait api
curl --fail http://127.0.0.1:8012/readyz
curl --fail 'http://127.0.0.1:8012/v1/overlaps?west=121.11&south=25.01&east=121.12&north=25.02'
~~~

Open [interactive API docs](http://127.0.0.1:8012/docs) once it is running. Swagger UI uses its standard CDN assets. The curl and OpenAPI JSON interfaces work without them. The curl request returns zone 10 and a positive area. Move the selection to [121.14, 25.04, 121.16, 25.06] to get no hits inside the hole. A box starting at longitude 121.20 between latitudes 25.04 and 25.06 touches zone 10 and returns an area of zero.

| Route | Contract |
| --- | --- |
| GET /healthz | App process is reachable. |
| GET /readyz | The migrated database contains sample rows. |
| GET /v1/zones | Public fixture IDs and names, ordered by ID. |
| GET /v1/overlaps | Intersecting IDs, names and overlap area in square metres. |
| GET /openapi.json | Machine-readable route and parameter schemas. |

Requests use WGS 84 longitude and latitude. Each side must span at most 0.5° and stay inside [120, 22, 123, 26], the teaching dataset's operating area. Ordered bounds are required. Each page accepts a limit of 1 to 100 and an optional after_id from the previous response. Reuse the same bounds when following a cursor. Invalid input returns 422. A database failure returns a generic 503. The API computes planar intersection in EPSG:4326, extracts the polygonal part and measures its area as geography. It is intended for small boxes in the sample area.

The fixture is static, so the ID cursor is stable across pages. For changing data or a consistent full export, add snapshot semantics. Every zone is synthetic. Areas are per-zone and would double-count overlapping zones if added together. There is no ingestion, authentication, or hosted backend. Compose binds the API to loopback and leaves the database port internal. It uses disposable demo credentials and stores the database in tmpfs.

## Verify and stop

~~~sh
docker compose --profile test build test
docker compose run --rm --no-deps test
docker compose exec -T api python -m benchmark.run
docker compose down --volumes
~~~

Start the demo before running tests or the benchmark. Tests create and drop a separate random database on the disposable server. They exercise both Alembic revisions, seed re-runs, page boundaries, holes, touches, positive areas, invalid requests and database error handling. Running the tests directly requires a disposable PostgreSQL server with PostGIS installed and GEO_TEST_ADMIN_URL set to a Psycopg 3 URL such as `postgresql+psycopg://demo:demo@127.0.0.1:5432/postgres` for that scratch server. Use 'uv sync --locked' and 'uv run python -m pytest' in this directory.

CI builds the containers and verifies a real HTTP query. A verified main build includes a downloadable compressed Docker image, benchmark JSON and checksums. The benchmark job verifies matching results. Download the artifact via GitHub Actions, verify SHA256SUMS, and use 'docker load -i geospatial-data-api-linux-amd64.tar.gz' with this Compose file.

## 繁體中文

用 Python 與 FastAPI 接收地圖框選範圍，透過 SQLAlchemy 將參數交給 PostGIS。從索引找到候選後，以 ST_Intersects 比對形狀，再計算限定頁數內的交集面積。碰到邊界有交集但面積為零，位於洞內的框選則沒有交集。

Compose 先啟動 PostGIS，接著跑 Alembic 遷移與合成資料種子，最後啟動 API。範例可以在本機操作，沒有使用客戶資料。Codex 協助實作與驗證。這個案例可用來練習說明查詢計畫、區域限制、索引維護成本，以及如何驗證變更前後回傳的資料一致。
