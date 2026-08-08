# System Patterns

## Architectural Patterns
- **Three-Tier Architecture**: 
  - Frontend (Client-side rendering, SPA).
  - API Backend (RESTful standard or dynamic Vector Tile server).
  - Spatial Relational Database (Persistent storage with geometric data indices).

## GIS Patterns
- **Vector Tiles (MVT)**: Serving pre-rendered binary chunks of vectors (points, lines, polygons). Extremely bandwidth efficient.
- **Dynamic Clustering**: 
  - *Server-side*: PostGIS `ST_ClusterKMeans` or using `pg_tileserv`.
  - *Client-side*: MapLibre GL JS clustering layer, clustering up to 100k points per view dynamically.
- **Bounding Box (BBOX) Queries**: Only fetching the data that intersects the user's current geographic screen view (`ST_Intersects`).

## Data Loading Strategy
- Initial load populates only the filter dropdowns and a highly aggregated tile layer.
- Moving the map fires `moveend` and `zoom` events, dynamically fetching required data based on new coordinates.

## Filtering Strategy
- **Cascading Filters**: Filters must be hierarchical (Circle -> Region -> ...). Child options are conditionally enabled and their list of unique values is restricted via the parent's selection in the API.