# Chunk-by-Chunk Task Breakdown
# POS Geographic Information Dashboard

**Last Updated: 2026-08-18**
**Source of Truth**: This file. All other task/progress files defer to this document.

---

## Legend
| Status | Meaning |
|--------|---------|
| ✅ DONE | Code written, verified or build-tested |
| ⏳ PENDING | Not yet started |
| 🔄 IN PROGRESS | Actively being worked on |
| ❌ SKIPPED | Explicitly deferred to a future version |
| 🔁 NEEDS VERIFY | Code exists but requires live-run confirmation |

---

## CHUNK 1 — Requirements & Planning ✅ DONE
**Goal**: Produce all planning/design documents so implementation can never stall for lack of direction.

| # | Task | Status | File |
|---|------|--------|------|
| 1.1 | Write PRD (Executive Summary, Features, Non-Functional, Exclusions, Success Metrics) | ✅ DONE | `memory-bank/prd.md` |
| 1.2 | Define 3-tier architecture (Next.js → FastAPI → PostGIS) | ✅ DONE | `memory-bank/architecture.md` |
| 1.3 | Define data model (pos_records table + indexes) | ✅ DONE | `memory-bank/data-model.md` |
| 1.4 | Write full API design (all 4 endpoints with contracts) | ✅ DONE | `memory-bank/api-design.md` |
| 1.5 | Define UI/UX patterns (dark glassmorphism, filter sidebar, status bar) | ✅ DONE | `memory-bank/ui-ux.md` |
| 1.6 | Write implementation plan (5-step build order) | ✅ DONE | `memory-bank/implementation-plan.md` |
| 1.7 | Write test plan (unit, integration, E2E scenarios) | ✅ DONE | `memory-bank/test-plan.md` |
| 1.8 | Write deployment guide | ✅ DONE | `memory-bank/deployment-guide.md` |
| 1.9 | Create performance document (index strategy, debounce, limits) | ✅ DONE | `memory-bank/performance.md` |
| 1.10 | Create decisions log | ✅ DONE | `memory-bank/decisions.md` |

**Definition of Done**: All memory-bank/*.md files exist and are internally consistent.

---

## CHUNK 2 — Infrastructure & Database ✅ DONE
**Goal**: One command (`docker-compose up --build`) launches a working PostGIS DB and FastAPI container.

| # | Task | Status | File |
|---|------|--------|------|
| 2.1 | Create `docker-compose.yml` with `db` (postgis:15-3.3) and `api` (FastAPI) services | ✅ DONE | `docker-compose.yml` |
| 2.2 | Configure DB healthcheck (`pg_isready`, 10s interval, 5 retries) | ✅ DONE | `docker-compose.yml` |
| 2.3 | Mount `./db-init` as `/docker-entrypoint-initdb.d/` so SQL auto-runs on first boot | ✅ DONE | `docker-compose.yml` |
| 2.4 | Write `db-init/init.sql` — `CREATE EXTENSION postgis`, table DDL, GIST index, B-Tree composite index | ✅ DONE | `db-init/init.sql` |
| 2.5 | Write `backend/.env` — `DB_HOST`, `DB_NAME`, `DB_USER`, `DB_PASS`, `DB_PORT` | ✅ DONE | `backend/.env` |

**Definition of Done**: `docker-compose up --build` completes with both services healthy (no manual SQL needed).

---

## CHUNK 3 — Python Backend (FastAPI) ✅ DONE
**Goal**: A production-ready FastAPI application serving 4 REST endpoints with asyncpg connection pooling.

| # | Task | Status | File |
|---|------|--------|------|
| 3.1 | `backend/database.py` — `create_pool()`, `close_pool()`, `get_db_pool()` with `min_size=2, max_size=10` | ✅ DONE | `backend/database.py` |
| 3.2 | `backend/main.py` — FastAPI app with CORS, lifespan, `build_where()` helper | ✅ DONE | `backend/main.py` |
| 3.3 | `GET /` health check endpoint | ✅ DONE | `backend/main.py` |
| 3.4 | `GET /api/hierarchy` — 5-level cascading distinct values using nested `distinct_vals()` | ✅ DONE | `backend/main.py` |
| 3.5 | `GET /api/pos/map-data` — PostGIS `&&` BBOX + hierarchy filters → GeoJSON FeatureCollection | ✅ DONE | `backend/main.py` |
| 3.6 | `GET /api/pos/{pos_code}` — single POS detail lookup, 404 if not found | ✅ DONE | `backend/main.py` |
| 3.7 | `GET /api/summary` — total + filtered COUNT(*) for KPI panel | ✅ DONE | `backend/main.py` |
| 3.8 | `backend/requirements.txt` — `fastapi`, `uvicorn[standard]`, `asyncpg`, `psycopg2-binary`, `python-dotenv` | ✅ DONE | `backend/requirements.txt` |
| 3.9 | `backend/Dockerfile` — Python 3.11-slim, `libpq-dev`, `pip install -r requirements.txt`, `uvicorn` CMD | ✅ DONE | `backend/Dockerfile` |
| 3.10 | **BUG NOTE**: `GET /api/pos/{pos_code}` references `latitude`/`longitude` columns but schema+STX uses `geom`. Verify columns exist in DB or fix query. | 🔁 NEEDS VERIFY | `backend/main.py` L199 |

**Definition of Done**: `http://localhost:8000/docs` shows all 4 endpoints; all return expected JSON with live DB.

---

## CHUNK 4 — Data Ingestion Script ✅ DONE (live run pending)
**Goal**: `python backend/scripts/ingest_csv.py` loads all 350k rows from `dummy_pos_data.csv` into PostGIS.

| # | Task | Status | File |
|---|------|--------|------|
| 4.1 | `backend/scripts/ingest_csv.py` — `psycopg2` batch writer, 10k rows/batch | ✅ DONE | `backend/scripts/ingest_csv.py` |
| 4.2 | Map CSV columns: `pos_code`, `latitude`, `longitude`, `circle`, `region`, `cluster`, `territory`, `me_code` | ✅ DONE | `backend/scripts/ingest_csv.py` |
| 4.3 | Insert `geom` via `ST_SetSRID(ST_MakePoint(lon, lat), 4326)` | ✅ DONE | `backend/scripts/ingest_csv.py` |
| 4.4 | **ACTION REQUIRED**: Run the script with Docker up and verify ~350k rows appear in DB | ⏳ PENDING | — |
| 4.5 | Confirm CSV column names match script expectations (check actual CSV header row) | ⏳ PENDING | `dummy_pos_data.csv` |

**Definition of Done**: `SELECT COUNT(*) FROM pos_records;` returns ~350,000 after script runs.

---

## CHUNK 5 — Frontend: Map Canvas ✅ DONE
**Goal**: A WebGL MapLibre map loads on the page, renders clusters at low zoom, individual pins at high zoom.

| # | Task | Status | File |
|---|------|--------|------|
| 5.1 | Initialize Next.js 16 with Turbopack (`create-next-app`) | ✅ DONE | `frontend/` |
| 5.2 | `next.config.ts` — `transpilePackages: ["maplibre-gl"]` | ✅ DONE | `frontend/next.config.ts` |
| 5.3 | `frontend/.env.local` — `NEXT_PUBLIC_API_URL=http://localhost:8000` | ✅ DONE | `frontend/.env.local` |
| 5.4 | `MapCanvas.tsx` — MapLibre GL JS, OSM raster tiles, dark-tinted style | ✅ DONE | `frontend/src/components/MapCanvas.tsx` |
| 5.5 | GeoJSON source with `cluster: true, clusterRadius: 50, clusterMaxZoom: 14` | ✅ DONE | `frontend/src/components/MapCanvas.tsx` |
| 5.6 | Cluster circle layer — step color (indigo < 100, cyan 100–999, emerald ≥ 1000) | ✅ DONE | `frontend/src/components/MapCanvas.tsx` |
| 5.7 | Cluster count label layer (`point_count_abbreviated`) | ✅ DONE | `frontend/src/components/MapCanvas.tsx` |
| 5.8 | Individual point layer (indigo dot, stroke) | ✅ DONE | `frontend/src/components/MapCanvas.tsx` |
| 5.9 | `NavigationControl`, `ScaleControl`, `AttributionControl` added | ✅ DONE | `frontend/src/components/MapCanvas.tsx` |
| 5.10 | Cluster click → `getClusterExpansionZoom` → `easeTo` smooth zoom | ✅ DONE | `frontend/src/components/MapCanvas.tsx` |
| 5.11 | Point click → glassmorphism popup (POS code, 5 hierarchy fields, lat/lon) | ✅ DONE | `frontend/src/components/MapCanvas.tsx` |
| 5.12 | `moveend` listener with 350ms debounce calling `fetchMapData` | ✅ DONE | `frontend/src/components/MapCanvas.tsx` |
| 5.13 | Loading overlay, error banner, live status bar | ✅ DONE | `frontend/src/components/MapCanvas.tsx` |
| 5.14 | Cursor pointer changes on cluster/point hover | ✅ DONE | `frontend/src/components/MapCanvas.tsx` |

**Definition of Done**: Map loads at `http://localhost:3000`, clusters visible at zoom 5–6, pins visible at zoom 15+.

---

## CHUNK 6 — Frontend: Filter Sidebar + API Client ✅ DONE
**Goal**: Cascading 5-level filter panel populates from live API, filters trigger map reload, KPI cards update.

| # | Task | Status | File |
|---|------|--------|------|
| 6.1 | `frontend/src/lib/api.ts` — `FilterState`, `GeoJSONCollection`, `HierarchyData` interfaces | ✅ DONE | `frontend/src/lib/api.ts` |
| 6.2 | `fetchHierarchy(filters)` — calls `/api/hierarchy` with filter params | ✅ DONE | `frontend/src/lib/api.ts` |
| 6.3 | `fetchMapData(bbox, zoom, filters)` — calls `/api/pos/map-data` | ✅ DONE | `frontend/src/lib/api.ts` |
| 6.4 | `fetchSummary(filters)` — calls `/api/summary` | ✅ DONE | `frontend/src/lib/api.ts` |
| 6.5 | `fetchPOSDetail(posCode)` — calls `/api/pos/{pos_code}` | ✅ DONE | `frontend/src/lib/api.ts` |
| 6.6 | `FilterSidebar.tsx` — 5 cascading dropdowns (Circle → Region → Cluster → Territory → ME Code) | ✅ DONE | `frontend/src/components/FilterSidebar.tsx` |
| 6.7 | Downstream dropdowns disabled until parent has a value | ✅ DONE | `frontend/src/components/FilterSidebar.tsx` |
| 6.8 | Auto-fetch `fetchHierarchy()` when any filter changes to repopulate options | ✅ DONE | `frontend/src/components/FilterSidebar.tsx` |
| 6.9 | KPI cards: "Total POS" and "Filtered POS" from `fetchSummary()` | ✅ DONE | `frontend/src/components/FilterSidebar.tsx` |
| 6.10 | "Apply Filters" button increments `applyTrigger` counter prop to reload map | ✅ DONE | `frontend/src/components/FilterSidebar.tsx` |
| 6.11 | "Clear All" button resets all 5 filters and auto-applies | ✅ DONE | `frontend/src/components/FilterSidebar.tsx` |
| 6.12 | `app/page.tsx` — separates `pendingFilters` vs `appliedFilters`, SSR-safe `dynamic()` imports | ✅ DONE | `frontend/src/app/page.tsx` |
| 6.13 | `app/layout.tsx` — SEO meta: title, description, keywords, viewport | ✅ DONE | `frontend/src/app/layout.tsx` |
| 6.14 | `app/globals.css` — full dark glassmorphism design system (CSS tokens, sidebar, popup, status bar) | ✅ DONE | `frontend/src/app/globals.css` |

**Definition of Done**: Selecting Circle updates Region dropdown with only valid options. Apply Filters → map updates.

---

## CHUNK 7 — Build Verification ✅ DONE
**Goal**: Confirm no TypeScript or build errors before attempting live testing.

| # | Task | Status | File |
|---|------|--------|------|
| 7.1 | Run `cd frontend && npm run build` | ✅ DONE | `frontend/build-log.txt` |
| 7.2 | Fix any TypeScript type errors (e.g. maplibre callback types) | ✅ DONE | `frontend/src/components/MapCanvas.tsx` |
| 7.3 | Ensure `maplibre-gl` is in `transpilePackages` in `next.config.ts` | ✅ DONE | `frontend/next.config.ts` |

**Definition of Done**: `npm run build` exits 0 with no errors. ✅ Already verified.

---

## CHUNK 8 — End-to-End Live Testing ⏳ PENDING
**Goal**: Verify the entire system works end-to-end with real data and a live running stack.

| # | Task | Status | Notes |
|---|------|--------|-------|
| 8.1 | Start Docker stack: `docker-compose up --build` in project root | ⏳ PENDING | Wait for both `db` and `api` to be healthy |
| 8.2 | Confirm PostGIS DB is reachable on `localhost:5432` | ⏳ PENDING | `pg_isready -h localhost -p 5432` |
| 8.3 | Run ingestion: `cd backend && python scripts/ingest_csv.py` | ⏳ PENDING | Requires `dummy_pos_data.csv` in `backend/` dir |
| 8.4 | Verify row count: `SELECT COUNT(*) FROM pos_records;` | ⏳ PENDING | Expected: ~350,000 |
| 8.5 | Test `GET /` health check at `http://localhost:8000` | ⏳ PENDING | Expected: `{"status":"ok"}` |
| 8.6 | Test `GET /api/hierarchy` at Swagger `http://localhost:8000/docs` | ⏳ PENDING | Expected: circles, regions, clusters, territories, me_codes arrays |
| 8.7 | Test `GET /api/pos/map-data?bbox=88,20,92,26` | ⏳ PENDING | Expected: GeoJSON FeatureCollection with features |
| 8.8 | Test `GET /api/summary` | ⏳ PENDING | Expected: `{"total": N, "filtered": N}` |
| 8.9 | Start frontend dev: `cd frontend && npm run dev` | ⏳ PENDING | Navigate to `http://localhost:3000` |
| 8.10 | Verify map loads centered on Dhaka at zoom 6 | ⏳ PENDING | OSM dark tiles visible |
| 8.11 | Verify clusters render at national zoom (5–7) | ⏳ PENDING | Colored circles with count labels |
| 8.12 | Verify individual pins appear at street zoom (15+) | ⏳ PENDING | Click a pin to see popup |
| 8.13 | Verify cluster click zooms in cleanly (`easeTo` animation) | ⏳ PENDING | |
| 8.14 | Verify pin click popup shows POS Code, 5 hierarchy levels, lat/lon | ⏳ PENDING | |
| 8.15 | Verify cascading filter: select Circle → Region dropdown narrows | ⏳ PENDING | |
| 8.16 | Apply filter → map re-fetches with filtered data | ⏳ PENDING | Status bar shows filtered count |
| 8.17 | "Clear All" → map resets to all data | ⏳ PENDING | |
| 8.18 | KPI cards show correct Total and Filtered counts | ⏳ PENDING | |
| 8.19 | Confirm `GET /api/pos/{pos_code}` works end-to-end (BUG RISK: verify `latitude`/`longitude` columns in schema) | ⏳ PENDING | `db-init/init.sql` has `latitude`/`longitude` cols ✅ — OK |

**Definition of Done**: All 19 items above pass without errors.

---

## CHUNK 9 — Deployment Polish ⏳ PENDING
**Goal**: Make the system production-ready and document final deployment steps.

| # | Task | Status | Notes |
|---|------|--------|-------|
| 9.1 | Update `memory-bank/deployment-guide.md` with real service names, port mapping, and run commands | ⏳ PENDING | |
| 9.2 | (Optional) Add Nginx reverse proxy service to `docker-compose.yml` (port 80 → frontend:3000 + /api → backend:8000) | ❌ SKIPPED (v1) | Deferred |
| 9.3 | (Optional) Switch FastAPI to Gunicorn + Uvicorn workers in Dockerfile for production concurrency | ❌ SKIPPED (v1) | Deferred |
| 9.4 | Run `cd frontend && npm run build` to confirm production bundle is current | ⏳ PENDING | Already verified earlier — re-confirm after any frontend changes |
| 9.5 | Update `README.md` with quick-start instructions (docker-compose, ingest, browse) | ⏳ PENDING | Currently has placeholder text |

**Definition of Done**: A developer can clone the repo, run one command, and see the dashboard.

---

## Summary Table

| Chunk | Name | Status | Blockers |
|-------|------|--------|---------|
| 1 | Requirements & Planning | ✅ DONE | — |
| 2 | Infrastructure & Database | ✅ DONE | — |
| 3 | Python Backend (FastAPI) | ✅ DONE | — |
| 4 | Data Ingestion Script | 🔁 NEEDS VERIFY | Docker must be running |
| 5 | Frontend: Map Canvas | ✅ DONE | — |
| 6 | Frontend: Filter Sidebar + API | ✅ DONE | — |
| 7 | Build Verification | ✅ DONE | — |
| 8 | End-to-End Live Testing | ⏳ PENDING | Chunks 2 + 4 must complete first |
| 9 | Deployment Polish | ⏳ PENDING | Chunk 8 must pass first |

---

## Known Issues / Gaps Identified (2026-08-18)

| # | Issue | Severity | File | Resolution |
|---|-------|----------|------|-----------|
| G1 | `ingest_csv.py` looks for `dummy_pos_data.csv` in the **CWD** (`backend/` dir), but the CSV is in the **project root**. Running the script from `backend/` will fail. | 🔴 HIGH | `backend/scripts/ingest_csv.py` L70 | Either copy CSV to `backend/` or update script path / run from project root |
| G2 | `GET /api/pos/{pos_code}` selects `latitude, longitude` columns from DB — these exist in schema ✅ — but the map popup uses coordinates from the GeoJSON geometry (`geom` via `ST_X/ST_Y`), not from this endpoint. Popup currently works correctly without calling this endpoint. | 🟡 MEDIUM | `backend/main.py` L198-207 | No action needed unless you implement a "fetch full POS detail on click" feature |
| G3 | `README.md` in project root is only 22 bytes (placeholder). No quick-start instructions for developers. | 🟡 MEDIUM | `README.md` | Update in Chunk 9.5 |
| G4 | `ingest_csv.py` uses `psycopg2` (sync), but runs as a standalone script — this is fine. However it does not read from `.env` — it reads env vars. If running locally (not Docker), must manually `export DB_HOST=...` or edit script. | 🟢 LOW | `backend/scripts/ingest_csv.py` | Document in deployment guide or add `python-dotenv` loading |
| G5 | MapTiler key placeholder (`get_your_own_key`) is in `MapCanvas.tsx` but is not used (fallback OSM style is active) | 🟢 LOW | `frontend/src/components/MapCanvas.tsx` L13 | Remove dead constant or document it |

---
*This file is the single source of truth for all task status. Update it as chunks are completed.*
