from alembic import op

revision = "002_gist"
down_revision = "001_zones"


def upgrade():
    op.create_index("zones_geom_gist", "zones", ["geom"], postgresql_using="gist")


def downgrade():
    op.drop_index("zones_geom_gist", table_name="zones")
