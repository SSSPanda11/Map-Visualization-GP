# Active Context

## Current Project Status
**As of 2026-08-18 — Phases 1–7 COMPLETE. Phase 8 (Live End-to-End Testing) and Phase 9 (Deployment Polish) are the remaining work.**

All application code is implemented and the `npm run build` passes. The project cannot be fully verified until Docker is started, the PostGIS DB is up, and the CSV data is ingested. A formal chunk-by-chunk task file has been created at `memory-bank/chunks.md`.

---

## What Was Built (Implementation Session — 2026-08-11)

### Backend (`backend/`)
| File | Purpose |
|------|---------|
| `main.py` | Full FastAPI app — 4 production endpoints with asyncpg pool |
| `database.py` | Async connection pool with lifespan startup/shutdown |
| `requirements.txt` | `fastapi`, `uvicorn[standard]`, `asyncpg`, `psycopg2-binary`, `python-dotenv` |
| `Dockerfile` | Python 3.11-slim, installs libpq-dev, runs uvicorn with `--reload` |
| `.env` | Local dev DB credentials (`localhost:5432/pos_map`) |
| `scripts/ingest_csv.py` | Batch CSV ingestor (10,000 row batches, `ST_SetSRID(ST_MakePoint)`) |

### Frontend (`frontend/src/`)
| File | Purpose |
|------|---------|
| `app/globals.css` | Full design system — dark glassmorphism theme, CSS tokens, MapLibre popup overrides |
| `app/layout.tsx` | Root layout with SEO metadata |
| `app/page.tsx` | Main page — SSR-safe `dynamic()` imports for MapCanvas + FilterSidebar |
| `lib/api.ts` | Typed API client — `fetchHierarchy`, `fetchMapData`, `fetchSummary`, `fetchPOSDetail` |
| `components/FilterSidebar.tsx` | 5-level cascading filter panel + KPI cards, live from `/api/hierarchy` |
| `components/MapCanvas.tsx` | MapLibre GL JS — cluster layers, bbox debounce, click popup, status bar |

### Infrastructure
| File | Purpose |
|------|---------|
| `docker-compose.yml` | `db` (PostGIS:15-3.3) + `api` (FastAPI) services with DB healthcheck |
| `db-init/init.sql` | `CREATE EXTENSION postgis`, table DDL, GIST + B-Tree indexes |
| `frontend/.env.local` | `NEXT_PUBLIC_API_URL=http://localhost:8000` |
| `frontend/next.config.ts` | `transpilePackages: ["maplibre-gl"]` for Turbopack compatibility |

---

## Current Architecture Decisions (Finalized)
- **MapLibre GL JS** — native GeoJSON source with `cluster: true, clusterRadius: 50, clusterMaxZoom: 14`
- **GeoJSON API** (not MVT) — simpler for v1; MVT upgrade path exists via `ST_AsMVT`
- **asyncpg** over psycopg2 — true async for FastAPI high-concurrency
- **OpenStreetMap raster tiles** — dark-tinted, no API key required
- **350ms moveend debounce** — prevents API flooding during map pan
- **5,000 point per request limit** (configurable up to 20,000) — protects browser memory
- **`build_where()` helper** — reusable WHERE clause builder used in all endpoints

---

## Immediate Next Steps (Phase 8)
1. `docker-compose up --build` from project root
2. Wait for DB healthcheck to pass (10s interval, 5 retries)
3. Run `python backend/scripts/ingest_csv.py` with `dummy_pos_data.csv` present in `backend/`
4. Start frontend dev: `cd frontend && npm run dev`
5. Test API at `http://localhost:8000/docs` (Swagger UI auto-generated)
6. Test map at `http://localhost:3000`
7. Validate clustering at zoom 5 vs zoom 15
8. Validate cascading filter — Circle selection must narrow Region dropdown