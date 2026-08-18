# Task List

**Last Updated: 2026-08-18**

> 📄 Detailed chunk-by-chunk granular tasks: see `memory-bank/chunks.md`.

---

## Phase 1: Planning ✅ COMPLETE
- [x] Analyze Requirements
- [x] Create Memory Bank (all 21 documents)
- [x] Propose Architecture

## Phase 2: System Setup & Database ✅ COMPLETE
- [x] Initialize `frontend/` (Next.js 16 + Turbopack)
- [x] Initialize `backend/` (FastAPI skeleton)
- [x] Docker Compose for PostGIS (`postgis/postgis:15-3.3`)
- [x] `db-init/init.sql` — PostGIS extension, table DDL, GIST + B-Tree indexes

## Phase 3: Data Ingestion ✅ COMPLETE (data run pending)
- [x] `backend/scripts/ingest_csv.py` — Batch CSV ingestor (10k rows/batch, `ST_MakePoint`)
- [x] Column mapping: `pos_code`, `latitude`, `longitude`, `circle`, `region`, `cluster`, `territory`, `me_code`
- [x] GIST + composite B-Tree index defined in DDL
- [ ] **ACTION NEEDED**: Run `python backend/scripts/ingest_csv.py` after `docker-compose up`

## Phase 4: API Backend ✅ COMPLETE
- [x] `backend/database.py` — asyncpg pool (min 2, max 10 connections)
- [x] `backend/main.py` — FastAPI with 4 endpoints:
  - [x] `GET /` Health check
  - [x] `GET /api/hierarchy` Cascading filter values
  - [x] `GET /api/pos/map-data` BBOX + hierarchy filtered GeoJSON
  - [x] `GET /api/pos/{pos_code}` POS detail
  - [x] `GET /api/summary` Total/filtered counts
- [x] `backend/Dockerfile` — Python 3.11-slim, uvicorn
- [x] `backend/.env` — DB credentials
- [x] `docker-compose.yml` — `api` service + DB healthcheck

## Phase 5: Map Client Implementation ✅ COMPLETE
- [x] `frontend/next.config.ts` — `transpilePackages: ["maplibre-gl"]`
- [x] `frontend/.env.local` — API URL
- [x] `components/MapCanvas.tsx` — MapLibre GL JS with clustering
- [x] OSM raster tiles (dark-tinted, no API key)
- [x] Cluster + count + point layers implemented
- [x] `NavigationControl`, `ScaleControl`, `AttributionControl`

## Phase 6: App Logic & Filters ✅ COMPLETE
- [x] `frontend/src/lib/api.ts` — Full typed API client
- [x] `components/FilterSidebar.tsx` — 5-level cascading dropdowns + KPI cards
- [x] `app/page.tsx` — Main page with pending vs applied filter state
- [x] `app/layout.tsx` — SEO metadata
- [x] `app/globals.css` — Full dark glassmorphism design system

## Phase 7: Optimization & Clustering ✅ COMPLETE
- [x] Native MapLibre clustering (clusterRadius: 50, clusterMaxZoom: 14)
- [x] Step-colored cluster circles (indigo → cyan → emerald)
- [x] Click cluster → `easeTo` expansion zoom
- [x] Click point → styled popup (POS Code, hierarchy, coords)
- [x] 350ms moveend debounce
- [x] `npm run build` ✅ passes

## Phase 8: Testing ⏳ PENDING
- [ ] `docker-compose up --build`
- [ ] Ingest `dummy_pos_data.csv` via `ingest_csv.py`
- [ ] Test all 4 API endpoints via `http://localhost:8000/docs`
- [ ] Validate cluster/point rendering on map
- [ ] Validate cascading filter logic end-to-end
- [ ] Validate popup content on point click

## Phase 9: Deployment ⏳ PENDING
- [ ] `npm run build` in `frontend/` (already verified ✅)
- [ ] Optional: add Nginx config to `docker-compose.yml`
- [ ] Review and update `deployment-guide.md`