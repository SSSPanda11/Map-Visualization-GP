# Product Requirements Document (PRD)
**Project**: POS Geographic Information Dashboard
**Status**: Approved & In-Planning

---

## 1. Executive Summary & Objective
The objective of this project is to build a high-performance web-based map dashboard capable of visualizing and managing over **350,000 Point of Sale (POS)** records. The system must allow users to visually locate POS pins and seamlessly slice the data using strict organizational hierarchy filters without experiencing browser UI lag or system crashes.

## 2. Target Audience
*   **Operations & Sales Managers**: Who need macro-level visibility (clusters & densities) of POS distributions.
*   **Field Agents & Territory Managers**: Who need micro-level visibility (individual street locations) to verify POS mapping against their respective regions.

## 3. Product Features & User Stories

### 3.1 Mapping & Visualization
*   **Feature 1**: The user is presented with a full-screen or prominent interactive map.
*   **Feature 2**: As the user zooms in/out, dense regions of POS points group dynamically into numerical "Clusters" preventing visual overload.
*   **Feature 3**: At maximum zoom, clusters break apart into clickable single POS markers.
*   **User Story**: *“As an analyst, I want to open the dashboard and immediately identify high-density POS areas nationwide at a glance via clustered regions, rather than staring at a block of overlapping pins.”*

### 3.2 Hierarchical Data Filtering
*   **Feature 4**: Cascading Filter Panel for `Circle` → `Region` → `Cluster` → `Territory` → `ME Code`.
*   **Feature 5**: Dynamic option pruning. (e.g. Selecting `Circle = Dhaka` limits the `Region` dropdown to only hold Regions existing strictly inside Dhaka).
*   **Feature 6**: Checkbox/Clear buttons to reset filters individually or globally.
*   **User Story**: *“As a Territory Manager, I want to filter exactly to my 'Dhaka North' Region so the map instantly removes all other regions, leaving only the points I am responsible for.”*

### 3.3 Interactive Context
*   **Feature 7**: Auto-Centering (Bounding Box Match) — Applying a filter dynamically commands the map to fly/re-center perfectly encompassing the new bounding box of the remaining points.
*   **Feature 8**: Clickable Tooltips — Clicking a single POS renders a popup displaying its `POS Code`, `Latitude`, `Longitude` and its hierarchy chain.

## 4. Non-Functional & Technical Requirements

### 4.1 Performance Constraints
*   **The 350k Limit**: The browser **must not** render DOM elements for all 350,000 points. Rendering must utilize WebGL (MapLibre GL JS) mapped to HTML5 Canvas.
*   **Payload Economy**: The API must transport data via highly compressed GeoJSON bounding box queries or Mapbox Vector Tiles (MVT). It must not execute `SELECT *` without bounds.
*   **Database Acceleration**: The backend Database must use **PostgreSQL + PostGIS** leveraging `GIST` Spatial Indexing to calculate point densities in milliseconds.

### 4.2 Environmental
*   The application must be fully containerized via `Docker` to ensure infrastructure neutrality (can run on AWS, generic VPS, or local environments uniformly).

## 5. Exclusions (Out of Scope)
The initial release (v1) will *not* prioritize:
*   Standard UI authentication login/authorization walls.
*   Automated daily data syncs (Data will be initially seeded manually from provided CSV/Excel files).
*   Adding/Editing POS markers directly on the map UI. (Read-only visualization).

## 6. Success Metrics
1.  **Render Stability**: Zero browser crashes when panning across the global zoom level containing all 350k points.
2.  **Filter Speed**: Filter UI populations and API bounding box queries measure < 500ms latency.
3.  **Data Integrity**: Verifying that 100% of the ingested points appear accurately mapped up to their terminal ME Code.
