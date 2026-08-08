# Data Model

## Core Entity: `pos_records`

| Column    | Type      | Modifiers/Indexes |
|-----------|-----------|-------------------|
| pos_code  | VARCHAR   | PRIMARY KEY       |
| latitude  | NUMERIC   |                   |
| longitude | NUMERIC   |                   |
| geom      | GEOMETRY(Point, 4326) | GIST INDEX |
| circle    | VARCHAR   | B-TREE INDEX      |
| region    | VARCHAR   | B-TREE INDEX      |
| cluster   | VARCHAR   | B-TREE INDEX      |
| territory | VARCHAR   | B-TREE INDEX      |
| me_code   | VARCHAR   | B-TREE INDEX      |

## Composite Indexing
- For optimized hierarchical query: an index on `(circle, region, cluster, territory, me_code)` will accelerate exact match cascading filter API calls.