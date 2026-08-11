from contextlib import asynccontextmanager
from fastapi import FastAPI, Query, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional
import asyncpg
import json

from database import create_pool, close_pool, get_db_pool


# ─── Lifespan ────────────────────────────────────────────────────────────────
@asynccontextmanager
async def lifespan(app: FastAPI):
    """Create DB pool on startup, close on shutdown."""
    await create_pool()
    yield
    await close_pool()


# ─── App ──────────────────────────────────────────────────────────────────────
app = FastAPI(
    title="POS GIS API",
    description="High-performance REST API for POS Geographic Dashboard",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Tighten in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─── Health ───────────────────────────────────────────────────────────────────
@app.get("/", tags=["Health"])
async def health_check():
    return {"status": "ok", "message": "POS GIS API is running."}


# ─── Hierarchy Endpoint ───────────────────────────────────────────────────────
@app.get("/api/hierarchy", tags=["Filters"])
async def get_hierarchy(
    circle: Optional[str] = Query(None),
    region: Optional[str] = Query(None),
    cluster: Optional[str] = Query(None),
    territory: Optional[str] = Query(None),
    pool: asyncpg.Pool = Depends(get_db_pool),
):
    """
    Returns distinct values for each cascading filter level.
    Results are progressively narrowed based on the filters provided.
    """
    conditions = []
    params = []

    if circle:
        params.append(circle)
        conditions.append(f"circle = ${len(params)}")
    if region:
        params.append(region)
        conditions.append(f"region = ${len(params)}")
    if cluster:
        params.append(cluster)
        conditions.append(f"cluster = ${len(params)}")
    if territory:
        params.append(territory)
        conditions.append(f"territory = ${len(params)}")

    where_clause = f"WHERE {' AND '.join(conditions)}" if conditions else ""

    async with pool.acquire() as conn:
        try:
            circles = await conn.fetch(
                f"SELECT DISTINCT circle FROM pos_records WHERE circle IS NOT NULL ORDER BY circle"
            )
            regions = await conn.fetch(
                f"SELECT DISTINCT region FROM pos_records {('WHERE circle = $1' if circle else '')} AND region IS NOT NULL ORDER BY region"
                if circle else
                f"SELECT DISTINCT region FROM pos_records WHERE region IS NOT NULL ORDER BY region"
                , *([circle] if circle else [])
            )
            clusters = await conn.fetch(
                f"SELECT DISTINCT cluster FROM pos_records {where_clause} {'AND' if conditions else 'WHERE'} cluster IS NOT NULL ORDER BY cluster"
                if circle or region else
                f"SELECT DISTINCT cluster FROM pos_records WHERE cluster IS NOT NULL ORDER BY cluster"
                , *params
            )
            territories = await conn.fetch(
                f"SELECT DISTINCT territory FROM pos_records {where_clause} {'AND' if conditions else 'WHERE'} territory IS NOT NULL ORDER BY territory"
                if circle or region or cluster else
                f"SELECT DISTINCT territory FROM pos_records WHERE territory IS NOT NULL ORDER BY territory"
                , *params
            )
            me_codes = await conn.fetch(
                f"SELECT DISTINCT me_code FROM pos_records {where_clause} {'AND' if conditions else 'WHERE'} me_code IS NOT NULL ORDER BY me_code"
                if params else
                f"SELECT DISTINCT me_code FROM pos_records WHERE me_code IS NOT NULL ORDER BY me_code"
                , *params
            )

            return {
                "circles": [r["circle"] for r in circles],
                "regions": [r["region"] for r in regions],
                "clusters": [r["cluster"] for r in clusters],
                "territories": [r["territory"] for r in territories],
                "me_codes": [r["me_code"] for r in me_codes],
            }
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))


# ─── Map Data Endpoint ─────────────────────────────────────────────────────────
@app.get("/api/pos/map-data", tags=["Map"])
async def get_map_data(
    bbox: Optional[str] = Query(None, description="west,south,east,north"),
    zoom: Optional[int] = Query(None),
    circle: Optional[str] = Query(None),
    region: Optional[str] = Query(None),
    cluster: Optional[str] = Query(None),
    territory: Optional[str] = Query(None),
    me_code: Optional[str] = Query(None),
    limit: int = Query(5000, le=20000),
    pool: asyncpg.Pool = Depends(get_db_pool),
):
    """
    Returns GeoJSON FeatureCollection of POS points within the given bounding box.
    Automatically limits points based on zoom level for performance.
    """
    conditions = []
    params = []

    # Parse BBOX
    if bbox:
        try:
            west, south, east, north = [float(v) for v in bbox.split(",")]
            params.append(west)
            params.append(south)
            params.append(east)
            params.append(north)
            conditions.append(
                f"geom && ST_MakeEnvelope(${len(params)-3}, ${len(params)-2}, ${len(params)-1}, ${len(params)}, 4326)"
            )
        except ValueError:
            raise HTTPException(status_code=400, detail="Invalid bbox format. Use: west,south,east,north")

    # Hierarchy filters
    if circle:
        params.append(circle)
        conditions.append(f"circle = ${len(params)}")
    if region:
        params.append(region)
        conditions.append(f"region = ${len(params)}")
    if cluster:
        params.append(cluster)
        conditions.append(f"cluster = ${len(params)}")
    if territory:
        params.append(territory)
        conditions.append(f"territory = ${len(params)}")
    if me_code:
        params.append(me_code)
        conditions.append(f"me_code = ${len(params)}")

    where_clause = f"WHERE {' AND '.join(conditions)}" if conditions else ""
    params.append(limit)

    query = f"""
        SELECT
            pos_code,
            latitude,
            longitude,
            circle,
            region,
            cluster,
            territory,
            me_code,
            ST_X(geom) AS lon,
            ST_Y(geom) AS lat
        FROM pos_records
        {where_clause}
        LIMIT ${len(params)}
    """

    async with pool.acquire() as conn:
        try:
            rows = await conn.fetch(query, *params)
            features = []
            for row in rows:
                features.append({
                    "type": "Feature",
                    "geometry": {
                        "type": "Point",
                        "coordinates": [float(row["lon"]), float(row["lat"])]
                    },
                    "properties": {
                        "pos_code": row["pos_code"],
                        "circle": row["circle"],
                        "region": row["region"],
                        "cluster": row["cluster"],
                        "territory": row["territory"],
                        "me_code": row["me_code"],
                    }
                })

            return {
                "type": "FeatureCollection",
                "features": features,
                "count": len(features),
            }
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))


# ─── POS Detail Endpoint ───────────────────────────────────────────────────────
@app.get("/api/pos/{pos_code}", tags=["Map"])
async def get_pos_detail(
    pos_code: str,
    pool: asyncpg.Pool = Depends(get_db_pool),
):
    """Returns full details for a single POS point."""
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            """
            SELECT pos_code, latitude, longitude, circle, region, cluster, territory, me_code
            FROM pos_records
            WHERE pos_code = $1
            """,
            pos_code,
        )
        if not row:
            raise HTTPException(status_code=404, detail=f"POS '{pos_code}' not found.")
        return dict(row)


# ─── Summary Endpoint ──────────────────────────────────────────────────────────
@app.get("/api/summary", tags=["Stats"])
async def get_summary(
    circle: Optional[str] = Query(None),
    region: Optional[str] = Query(None),
    cluster: Optional[str] = Query(None),
    territory: Optional[str] = Query(None),
    me_code: Optional[str] = Query(None),
    pool: asyncpg.Pool = Depends(get_db_pool),
):
    """Returns total POS count (total and filtered)."""
    conditions = []
    params = []

    if circle:
        params.append(circle)
        conditions.append(f"circle = ${len(params)}")
    if region:
        params.append(region)
        conditions.append(f"region = ${len(params)}")
    if cluster:
        params.append(cluster)
        conditions.append(f"cluster = ${len(params)}")
    if territory:
        params.append(territory)
        conditions.append(f"territory = ${len(params)}")
    if me_code:
        params.append(me_code)
        conditions.append(f"me_code = ${len(params)}")

    where_clause = f"WHERE {' AND '.join(conditions)}" if conditions else ""

    async with pool.acquire() as conn:
        total = await conn.fetchval("SELECT COUNT(*) FROM pos_records")
        filtered = await conn.fetchval(
            f"SELECT COUNT(*) FROM pos_records {where_clause}", *params
        )
        return {
            "total": total,
            "filtered": filtered,
        }
