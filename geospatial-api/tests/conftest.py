import os
from pathlib import Path
from uuid import uuid4

import pytest
from alembic import command
from alembic.config import Config
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, make_url, text

from geoapi.database import make_engine
from geoapi.main import create_app
from geoapi.seed import seed


@pytest.fixture(scope="session")
def database():
    url = os.environ.get("GEO_TEST_ADMIN_URL")
    if not url:
        pytest.fail("Set GEO_TEST_ADMIN_URL to an admin URL for a disposable test server")
    admin = create_engine(url, isolation_level="AUTOCOMMIT")
    name = f"geoapi_test_{uuid4().hex}"
    try:
        with admin.connect() as conn:
            conn.execute(text(f'CREATE DATABASE "{name}"'))
        database_url = make_url(url).set(database=name).render_as_string(hide_password=False)
        engine = make_engine(database_url)
        cfg = Config(str(Path(__file__).resolve().parents[1] / "alembic.ini"))
        try:
            with engine.connect() as conn:
                cfg.attributes["connection"] = conn
                command.upgrade(cfg, "head")
            seed(engine)
            yield engine, cfg
        finally:
            engine.dispose()
            with admin.connect() as conn:
                conn.execute(text(f'DROP DATABASE "{name}"'))
    finally:
        admin.dispose()


@pytest.fixture
def client(database):
    with TestClient(create_app(database[0])) as client:
        yield client
