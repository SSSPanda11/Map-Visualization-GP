# Performance Strategy

## The 350k POS Challenge
Rendering 350,000 DOM elements in a browser will crash it. Our strategy mitigates this via a 3-layer approach:

### 1. Database Layer: Spatial Indexing (PostGIS)
Querying 350k locations usually triggers a full table scan. Applying a `GIST` index on a spatial geometry column `geom` lets PostgreSQL quickly cut down the dataset to *only* what the user is looking at via Bounding Box Intersections.

### 2. Transport Layer: Data Minimization & Vector Tiles
Depending on the final selection, instead of sending bloated JSON over the network, rendering PostGIS queries into Mapbox Vector Tiles (MVT) at the server reduces payload sizes by up to 80% and heavily caches the outputs.

### 3. Client Layer: WebGL and MapLibre Clustering
Instead of DOM based markers (Leaflet standard feature), MapLibre renders elements on the GPU via WebGL. 
We configure `.addLayer()` to cluster features:
- If Zoom < 12: Combine multiple POS points into a circle displaying "1,500".
- If Zoom >= 12: Break clusters apart to standard points.
- MapLibre's internal `Supercluster` engine handles points phenomenally if handed clean GeoJSON or MVTs.