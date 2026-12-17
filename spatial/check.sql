-- Disposable, planar fixtures in arbitrary units. A square with a square hole.
BEGIN;
CREATE TEMP TABLE zones (id int PRIMARY KEY, geom geometry(Polygon) NOT NULL);
INSERT INTO zones VALUES
  (1, ST_GeomFromText('POLYGON((0 0,10 0,10 10,0 10,0 0),(3 3,3 7,7 7,7 3,3 3))'));
CREATE INDEX zones_gist ON zones USING gist(geom);

CREATE TEMP TABLE sites AS
SELECT label, ST_MakeEnvelope(x,y,x+1,y+1,0) AS geom, candidate, exact
FROM (VALUES
  ('inside',1,1,true,true),
  ('hole',4,4,true,false),
  ('edge',10,4,true,true),
  ('outside',12,2,false,false)
) AS sample(label,x,y,candidate,exact);

CREATE TEMP VIEW results AS
SELECT s.label, z.geom && s.geom AS bbox,
       ST_Intersects(z.geom,s.geom) AS intersects,
       ST_Area(ST_Intersection(z.geom,s.geom)) AS area,
       s.candidate, s.exact
FROM sites s CROSS JOIN zones z;
SELECT label,bbox,intersects,area FROM results ORDER BY label;
DO $$
BEGIN
  IF (SELECT count(*) FROM results) <> 4 OR EXISTS (
    SELECT FROM results WHERE bbox IS DISTINCT FROM candidate
       OR intersects IS DISTINCT FROM exact
       OR area IS DISTINCT FROM (CASE WHEN label='inside' THEN 1 ELSE 0 END)::float8
  ) THEN RAISE EXCEPTION 'Spatial result differs from expected fixture';
  END IF;
END $$;
ROLLBACK;
