# API Design 

## Endpoints (Proposed)

### 1. `GET /api/hierarchy`
- **Purpose**: Fetch available dropdown values dynamically.
- **Params**: `circle`, `region`, `cluster`, `territory`, `me_code` (all optional).
- **Response**: Distinct values for the next available tier based on the current selection.

### 2. `GET /api/pos/map-data`
- **Purpose**: Fetch POS coordinates and ID for the map, either as GeoJSON or Vector Titles.
- **Params**:
  - `bbox`: e.g. `-74,40,-73,41`
  - `zoom`: e.g. `10`
  - `circle`, `region`, etc.
- **Response**: Clustered points or individual points depending on threshold limit (if using GeoJSON API methodology), or standard Mapbox Vector Tile (.pbf format) response.

### 3. `GET /api/pos/{pos_code}`
- **Purpose**: Fetch full detailed information for a specific POS point clicked.
- **Response**: `{ pos_code, latitude, longitude, circle, ... }`

### 4. `GET /api/summary`
- **Purpose**: Provide KPI calculations (total vs filtered points).