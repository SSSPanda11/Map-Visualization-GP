# Technology Context

## Database
- **PostgreSQL + PostGIS**: 
  - Justification: PostGIS is the industry standard open-source spatial database. Using `GIST` indexes allows querying 350k+ records in milliseconds based on geographic location and filters.

## Backend
- **Python (FastAPI)** or **Node.js (Express/NestJS)**:
  - Justification: FastAPI provides exceptional performance for high-concurrency requests and integrates perfectly with spatial tools. Node.js is great for general JSON API tasks if preferred for stack uniformity.
  
## Frontend
- **React.js / Next.js**:
  - Justification: Best for building complex reactive UIs like cascading filters and communicating seamlessly with state-heavy maps.

## Mapping Engine
- **MapLibre GL JS**:
  - Justification: Fork of Mapbox GL JS, it provides unrestricted, free WebGL hardware-accelerated mapping capability capable of smoothly rendering and clustering large numbers of points.

## Deployment Assumptions
- Dockerized setup heavily recommended (Postgres image + API image + App building) for environment consistency across development and production.