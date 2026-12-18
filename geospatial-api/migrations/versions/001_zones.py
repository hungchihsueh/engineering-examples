from alembic import op

revision = "001_zones"
down_revision = None


def upgrade():
    op.execute("CREATE EXTENSION IF NOT EXISTS postgis")
    op.execute("""
        CREATE TABLE zones (
            id bigint PRIMARY KEY CHECK (id > 0),
            name text NOT NULL CHECK (length(name) BETWEEN 1 AND 120),
            geom geometry(Polygon, 4326) NOT NULL,
            CHECK (NOT ST_IsEmpty(geom) AND ST_IsValid(geom))
        )
    """)


def downgrade():
    op.drop_table("zones")
    # PostGIS may be shared by other tables. Keep the extension.
