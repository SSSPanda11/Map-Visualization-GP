# Technical Decisions

1. **Map Engine**: Chosen **MapLibre GL JS** over Google Maps / Leaflet.
   - *Reason*: Google Maps costs money to scale for enterprise heavy data; Leaflet lacks robust DOM-free WebGL rendering. MapLibre can render hundreds of thousands of vector points fast, freely.
2. **Database**: Chosen **PostgreSQL + PostGIS** over MongoDB/NoSQL.
   - *Reason*: PostGIS provides `ST_AsMVT` to natively convert geographic data directly into frontend-ready vector binaries cleanly within SQL, simplifying backend logic massively.
3. **Framework Separation**: Chosen isolated Backend API vs Monolithic SSR.
   - *Reason*: Allows the mapping data API to scale independently and easily swap UI frameworks without touching the core data science delivery mechanism.