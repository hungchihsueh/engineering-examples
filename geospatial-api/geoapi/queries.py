from sqlalchemy import text

LIST_ZONES = text("""
    SELECT id, name
    FROM zones
    WHERE id > :after_id
    ORDER BY id
    LIMIT :page_size
""")

# LIMIT before calculating area bounds the number of expensive intersections.
# ST_Intersects adds an indexable bounding-box predicate and verifies the shape.
OVERLAPS_SQL = """
    WITH bounds AS (
        SELECT ST_MakeEnvelope(:west, :south, :east, :north, 4326) AS geom
    ), hits AS MATERIALIZED (
        SELECT zones.id, zones.name, zones.geom, bounds.geom AS window_geom
        FROM zones CROSS JOIN bounds
        WHERE zones.id > :after_id AND ST_Intersects(zones.geom, bounds.geom)
        ORDER BY zones.id
        LIMIT :page_size
    )
    SELECT id, name,
           ST_Area(ST_CollectionExtract(ST_Intersection(geom, window_geom), 3)::geography)
             AS overlap_m2
    FROM hits
    ORDER BY id
"""
OVERLAPS = text(OVERLAPS_SQL)
