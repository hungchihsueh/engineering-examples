from sqlalchemy import Engine, text

from geoapi.database import make_engine

INSERT_ZONE = text("""
    INSERT INTO zones (id, name, geom)
    VALUES (:id, :name, ST_GeomFromText(:wkt, 4326))
    ON CONFLICT (id) DO NOTHING
""")
ZONES = [
    {
        "id": 10,
        "name": "Synthetic reserve with a hole",
        "wkt": (
            "POLYGON ((121.10 25.00,121.20 25.00,121.20 25.10,121.10 25.10,121.10 25.00),"
            "(121.13 25.03,121.13 25.07,121.17 25.07,121.17 25.03,121.13 25.03))"
        ),
    },
    {
        "id": 20,
        "name": "Synthetic pocket reserve",
        "wkt": "POLYGON ((121.21 25.00,121.23 25.00,121.23 25.03,121.21 25.03,121.21 25.00))",
    },
    {
        "id": 30,
        "name": "Synthetic hill reserve",
        "wkt": "POLYGON ((121.24 25.04,121.27 25.04,121.27 25.07,121.24 25.07,121.24 25.04))",
    },
]


def seed(engine: Engine) -> None:
    with engine.begin() as conn:
        conn.execute(INSERT_ZONE, ZONES)


if __name__ == "__main__":
    engine = make_engine()
    try:
        seed(engine)
    finally:
        engine.dispose()
