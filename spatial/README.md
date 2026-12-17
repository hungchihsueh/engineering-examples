# A bounding box can hide a hole

[SQL test](check.sql) · [Interactive explanation](https://hungchihsueh.com/en/projects/spatial-analysis)

```text
site → bounding-box candidate → exact intersection → area
```

Use PostgreSQL with PostGIS in a local scratch database. With psql and createdb installed, choose an unused database name and run from the repository root.

```sh
export PGDATABASE=spatial_example
createdb "$PGDATABASE" && psql -X -v ON_ERROR_STOP=1 -c 'CREATE EXTENSION postgis' && npm run test:gis
```

If your scratch database already has PostGIS, set PGDATABASE and run only `npm run test:gis`. The test uses temporary tables and rolls back. The database and extension remain available for reuse.

| Site | Box candidate | Intersects | Area in square units |
| --- | --- | --- | --- |
| Inside | yes | yes | 1 |
| Inside the hole | yes | no | 0 |
| Touching an edge | yes | yes | 0 |
| Outside | no | no | 0 |

The outer square spans 0–10 on both axes. The square hole spans 3–7. A site inside that hole passes the bounding-box test but misses the polygon. Sharing an edge counts as an intersection even though the shared area is zero.

The test compares predicates side by side. ST_Intersects already supports an index-assisted bounding-box check. A tiny fixture cannot establish an index speedup. Production area calculations require a suitable coordinate system.
