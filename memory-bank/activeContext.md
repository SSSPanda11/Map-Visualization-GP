# Active Context

## Current Project Status
- Planning and Technical Analysis Phase.
- Memory Bank initialized.
- Pending approval from the user before beginning Phase 2 (Initialization and Dependency installation).

## Current Decisions
- Adopt a vector-tile and WebGL-based rendering approach to handle the 350,000+ POS markers efficiently.
- Store data in a spatial-enabled database (PostGIS) to execute fast bounding-box (Viewport) queries.

## Pending Decisions
- Finalizing the initial data source format (CSV, Excel).
- Determining if there are additional POS properties to display on the popup.
- UI color themes or brand guidelines for the dashboard.
- Requirement for mapping layers (Satellite vs. Street vs. Light/Dark map styles).

## Immediate Next Steps
- Obtain explicitly declared permission to proceed.
- Generate actual folder structure.
- Spin up Database (PostgreSQL/PostGIS) and insert sample/mock data.