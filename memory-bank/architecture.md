# Architecture

## High-Level Architecture
1. **Client (Web)**: React.js application containing the filter panel, summary cards, and MapLibre map.
2. **API (Backend layer)**: REST API handling filter queries, point lookups, and optionally generating map vector tiles dynamically.
3. **Database Layer**: PostgreSQL instances with PostGIS handling structured hierarchy text queries and geographic multi-point operations.

## Data Flow
- **Filtering**:
  - User selects Circle.
  - UI requests `/api/options?circle=selectedVal`.
  - UI updates dropdowns.
  - UI updates Map query params.
  - Map issues tile/geoJSON requests with `&circle=selectedVal`.
- **Map Rendering**:
  - Map continuously calculates current geographic bounds `(west, south, east, north)`.
  - Map queries `/api/pos?bbox=w,s,e,n&zoom=z&...filters`.
  - Database filters records via Spatial Index (`geom && ST_MakeEnvelope(...)`) and composite text indexes.
  - API returns GeoJSON or binary MVT.
  - Map updates UI layer (points vs clusters depending on styling rules).