"""Compare unindexed and GiST lookups using the API's query on a temporary table."""

import argparse
import json
import math
import platform
import statistics
from datetime import UTC, datetime

from sqlalchemy import text

from geoapi.database import make_engine
from geoapi.queries import OVERLAPS, OVERLAPS_SQL

PLAN = text("EXPLAIN (ANALYZE, BUFFERS, FORMAT JSON) " + OVERLAPS_SQL)


def grid(connection, side):
    # A connection-local table shadows the demo data until the transaction ends.
    connection.execute(
        text("""
        CREATE TEMP TABLE zones (
            id bigint PRIMARY KEY,
            name text NOT NULL,
            geom geometry(Polygon, 4326) NOT NULL
        ) ON COMMIT DROP
    """)
    )
    connection.execute(
        text("""
        INSERT INTO pg_temp.zones (id, name, geom)
        SELECT x * :side + y + 1, 'cell ' || x || '-' || y,
               ST_MakeEnvelope(121.0 + x * .001, 24.9 + y * .001,
                               121.0 + x * .001 + .0008, 24.9 + y * .001 + .0008, 4326)
        FROM generate_series(0, :side - 1) AS x
        CROSS JOIN generate_series(0, :side - 1) AS y
    """),
        {"side": side},
    )
    connection.execute(text("ANALYZE pg_temp.zones"))


def access_nodes(plan):
    this_node = plan["Node Type"]
    if "Index Name" in plan:
        this_node += " (" + plan["Index Name"] + ")"
    return [this_node] + [node for child in plan.get("Plans", []) for node in access_nodes(child)]


def measure(connection, bounds, runs):
    params = dict(zip(("west", "south", "east", "north"), bounds, strict=True))
    params.update(after_id=0, page_size=101)
    for _ in range(3):
        connection.execute(PLAN, params).scalar_one()
    plans = [connection.execute(PLAN, params).scalar_one()[0] for _ in range(runs)]
    elapsed = sorted(item["Execution Time"] for item in plans)
    rows = connection.execute(OVERLAPS, params).tuples().all()
    last = plans[-1]
    return rows, {
        "result_rows": len(rows),
        "execution_median_ms": statistics.median(elapsed),
        "execution_p95_ms": elapsed[math.ceil(0.95 * runs) - 1],
        "execution_samples_ms": elapsed,
        "plan_nodes": access_nodes(last["Plan"]),
        "plan_sample": last,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--side", type=int, choices=range(60, 401), default=300, metavar="60..400")
    parser.add_argument("--runs", type=int, choices=range(5, 61), default=30, metavar="5..60")
    args = parser.parse_args()
    end_x = 121.0 + args.side * 0.001
    end_y = 24.9 + args.side * 0.001
    workloads = {
        "selective": (121.02, 24.92, 121.0275, 24.9275),
        "empty": (122.0, 24.0, 122.005, 24.005),
        "wide": (121.0, 24.9, end_x, end_y),
    }
    summary = {
        "captured_at": datetime.now(UTC).isoformat(),
        "python_client_arch": platform.machine(),
        "grid_rows": args.side**2,
        "warmups_per_case": 3,
        "runs_per_case": args.runs,
        "returned_row_limit": 101,
        "workloads": workloads,
        "without_gist": {},
        "with_gist": {},
    }
    baseline = {}
    engine = make_engine()
    try:
        with engine.begin() as conn:
            conn.execute(text("SET LOCAL statement_timeout = '60s'"))
            summary["postgres"] = conn.scalar(text("SELECT version()"))
            summary["postgis"] = conn.scalar(text("SELECT postgis_lib_version()"))
            grid(conn, args.side)
            for name, bounds in workloads.items():
                baseline[name], stats = measure(conn, bounds, args.runs)
                summary["without_gist"][name] = stats
            conn.execute(text("CREATE INDEX bench_zone_gist ON pg_temp.zones USING gist (geom)"))
            summary["gist_bytes"] = conn.scalar(text("SELECT pg_relation_size('bench_zone_gist')"))
            for name, bounds in workloads.items():
                rows, stats = measure(conn, bounds, args.runs)
                if rows != baseline[name]:
                    raise AssertionError(f"Index changed IDs, order or areas for {name}")
                summary["with_gist"][name] = stats
    finally:
        engine.dispose()
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
