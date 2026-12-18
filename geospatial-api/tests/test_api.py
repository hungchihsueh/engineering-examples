import pytest
from alembic import command
from fastapi.testclient import TestClient
from sqlalchemy import text
from sqlalchemy.exc import OperationalError

from geoapi.main import create_app
from geoapi.seed import seed

INSIDE = {"west": 121.11, "south": 25.01, "east": 121.12, "north": 25.02}
HOLE = {"west": 121.14, "south": 25.04, "east": 121.16, "north": 25.06}
EDGE = {"west": 121.20, "south": 25.04, "east": 121.21, "north": 25.06}
ALL = {"west": 121.09, "south": 24.99, "east": 121.28, "north": 25.11}


def test_health_and_schema(client):
    assert client.get("/healthz").json() == {"status": "ok"}
    assert client.get("/readyz").json() == {"status": "ready"}
    assert "/v1/overlaps" in client.get("/openapi.json").json()["paths"]


def test_zone_cursor(client):
    first = client.get("/v1/zones", params={"limit": 2}).json()
    assert [item["id"] for item in first["items"]] == [10, 20]
    assert first["next_after_id"] == 20
    last = client.get("/v1/zones", params={"after_id": 20}).json()
    assert last["next_after_id"] is None
    assert last["items"] == [{"id": 30, "name": "Synthetic hill reserve"}]
    assert client.get("/v1/zones", params={"after_id": 30}).json()["items"] == []


@pytest.mark.parametrize(
    ("box", "expected_id", "expect_area"),
    [(INSIDE, 10, True), (HOLE, None, False), (EDGE, 10, False)],
    ids=["positive-area", "hole", "touching-edge"],
)
def test_geometry(client, box, expected_id, expect_area):
    response = client.get("/v1/overlaps", params=box)
    assert response.status_code == 200, response.text
    items = response.json()["items"]
    if expected_id is None:
        assert items == []
    else:
        assert [row["id"] for row in items] == [expected_id]
        area = items[0]["overlap_m2"]
        assert 1_000_000 < area < 1_200_000 if expect_area else area == 0


def test_overlap_cursor(client):
    ids = []
    params = ALL | {"limit": 1}
    for expected in [10, 20, None]:
        page = client.get("/v1/overlaps", params=params).json()
        ids.extend(item["id"] for item in page["items"])
        assert page["next_after_id"] == expected
        if expected is not None:
            params["after_id"] = expected
    assert ids == [10, 20, 30]


@pytest.mark.parametrize(
    "invalid",
    [
        {"west": "nan"},
        {"north": "inf"},
        {"east": 121.10},
        {"north": 25.01},
        {"east": 122.0},
        {"west": 179.9, "east": -179.9},
        {"south": 27.0},
        {"limit": 101},
        {"after_id": -1},
        {"after_id": 2**63},
        {"unknown": "extra"},
    ],
)
def test_validation(client, invalid):
    assert client.get("/v1/overlaps", params=INSIDE | invalid).status_code == 422


def test_missing_bounds(client):
    assert client.get("/v1/overlaps").status_code == 422


def test_database_error_uses_generic_response():
    class DownDatabase:
        def connect(self):
            raise OperationalError("test", {}, RuntimeError("private detail"))

    with TestClient(create_app(DownDatabase())) as client:
        assert client.get("/healthz").status_code == 200
        response = client.get("/readyz")
        assert response.status_code == 503
        assert response.json() == {"detail": "Database unavailable"}


def test_seed_and_index_migration_are_repeatable(database):
    engine, cfg = database
    seed(engine)
    with engine.connect() as conn:
        assert conn.scalar(text("SELECT count(*) FROM zones")) == 3
        assert conn.scalar(text("SELECT to_regclass('zones_geom_gist')")) == "zones_geom_gist"
    try:
        with engine.connect() as conn:
            cfg.attributes["connection"] = conn
            command.downgrade(cfg, "001_zones")
            assert conn.scalar(text("SELECT to_regclass('zones_geom_gist')")) is None
            assert conn.scalar(text("SELECT count(*) FROM zones")) == 3
    finally:
        with engine.connect() as conn:
            cfg.attributes["connection"] = conn
            command.upgrade(cfg, "head")
    with engine.connect() as conn:
        assert conn.scalar(text("SELECT to_regclass('zones_geom_gist')")) == "zones_geom_gist"
