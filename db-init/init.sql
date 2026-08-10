-- Extension for spatial functionality
CREATE EXTENSION IF NOT EXISTS postgis;

-- Table for POS Records
CREATE TABLE IF NOT EXISTS pos_records (
    pos_code VARCHAR PRIMARY KEY,
    latitude NUMERIC,
    longitude NUMERIC,
    circle VARCHAR,
    region VARCHAR,
    cluster VARCHAR,
    territory VARCHAR,
    me_code VARCHAR,
    geom geometry(Point, 4326)
);

-- Spatial index for bounding box queries
CREATE INDEX IF NOT EXISTS pos_geom_idx ON pos_records USING GIST (geom);

-- Composite B-Tree index for exact-match hierarchical dropdowns
CREATE INDEX IF NOT EXISTS pos_hierarchy_idx ON pos_records (circle, region, cluster, territory, me_code);
