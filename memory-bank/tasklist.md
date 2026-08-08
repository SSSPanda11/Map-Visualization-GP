# Task List

## Phase 1: Planning (Completed)
- [x] Analyze Requirements
- [x] Create Memory Bank
- [x] Propose Architecture

## Phase 2: System Setup & Database
- [ ] Initialize frontend and backend repositories
- [ ] Set up Docker Compose for local PostgreSQL + PostGIS wrapper
- [ ] Define Database DDL/Schemas (POS, Hierarchy indexes)

## Phase 3: Data Ingestion
- [ ] Implement robust CSV/Excel parser script
- [ ] Map dataset to database schema
- [ ] Insert 350,000 mock/real points with geocoded PostGIS types
- [ ] Establish GIST indices on location and B-Tree on cascading values

## Phase 4: API Backend (FastAPI / Express)
- [ ] Set up REST API structure
- [ ] Endpoint: `GET /api/hierarchy` (Cascading filter populator)
- [ ] Endpoint: `GET /api/pos/map-data` (Bounding box and Zoom filtered point query)
- [ ] Endpoint: `GET /api/pos/{pos_code}` (Detail populator)

## Phase 5: Map Client Implementation
- [ ] Next.js Boilerplate initialization
- [ ] Integrate MapLibre GL JS context
- [ ] Define Map Canvas and basic controls (Zoom/Pan)

## Phase 6: App Logic & Filters
- [ ] Build hierarchical UI sidebars
- [ ] Connect dropdowns to `/api/hierarchy`
- [ ] Update frontend Map context upon filter application

## Phase 7: Optimization & Clustering
- [ ] Implement Supercluster / MapLibre Cluster layer on the UI
- [ ] Ensure Map Viewport limits API bounding boxes
- [ ] Limit large requests; implement load debouncing

## Phase 8: Testing
- [ ] Execute `test-plan.md`
- [ ] Validate 350k points render successfully at zoom Level 5 vs Level 15

## Phase 9: Deployment
- [ ] Build UI production package
- [ ] Finalize Docker configurations
- [ ] Review `deployment-guide.md`