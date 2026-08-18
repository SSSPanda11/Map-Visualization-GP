from contextlib import asynccontextmanager
from fastapi import FastAPI, Query, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from typing import Optional
import asyncpg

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
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ─── Helpers ──────────────────────────────────────────────────────────────────
def build_where(filters: dict) -> tuple[str, list]:
    """
    Build a SQL WHERE clause and parameter list from a filter dictionary.
    Empty-string values are ignored.
    """
    conditions = []
    params = []
    for col, val in filters.items():
        if val:
            params.append(val)
            conditions.append(f"{col} = ${len(params)}")
    clause = f"WHERE {' AND '.join(conditions)}" if conditions else ""
    return clause, params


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
    Returns distinct available values for each filter level.
    Each level is narrowed by all filters that apply above it.
    """
    async with pool.acquire() as conn:
        try:
            async def distinct_vals(col: str, filter_dict: dict) -> list[str]:
                """Fetch distinct non-null values for `col`, filtered by filter_dict."""
                w, p = build_where(filter_dict)
                # Always AND in the IS NOT NULL check for the target column
                if w:
                    sql = f"SELECT DISTINCT {col} FROM pos_records {w} AND {col} IS NOT NULL ORDER BY {col}"
                else:
                    sql = f"SELECT DISTINCT {col} FROM pos_records WHERE {col} IS NOT NULL ORDER BY {col}"
                rows = await conn.fetch(sql, *p)
                return [r[col] for r in rows]

            circles     = await distinct_vals("circle",    {})
            regions     = await distinct_vals("region",    {"circle": circle})
            clusters    = await distinct_vals("cluster",   {"circle": circle, "region": region})
            territories = await distinct_vals("territory", {"circle": circle, "region": region, "cluster": cluster})
            me_codes    = await distinct_vals("me_code",   {"circle": circle, "region": region, "cluster": cluster, "territory": territory})

            return {
                "circles": circles,
                "regions": regions,
                "clusters": clusters,
                "territories": territories,
                "me_codes": me_codes,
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
    Returns a GeoJSON FeatureCollection for POS points within the bounding box.
    Uses PostGIS GIST index for fast spatial filtering.
    """
    conditions = []
    params: list = []

    # Spatial bounding box filter
    if bbox:
        try:
            west, south, east, north = [float(v) for v in bbox.split(",")]
            params = [west, south, east, north]
            conditions.append(
                "geom && ST_MakeEnvelope($1, $2, $3, $4, 4326)"
            )
        except ValueError:
            raise HTTPException(
                status_code=400,
                detail="Invalid bbox. Use format: west,south,east,north"
            )

    # Hierarchy filters
    for col, val in [("circle", circle), ("region", region), ("cluster", cluster),
                     ("territory", territory), ("me_code", me_code)]:
        if val:
            params.append(val)
            conditions.append(f"{col} = ${len(params)}")

    where_clause = f"WHERE {' AND '.join(conditions)}" if conditions else ""
    params.append(limit)

    query = f"""
        SELECT
            pos_code,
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
            features = [
                {
                    "type": "Feature",
                    "geometry": {
                        "type": "Point",
                        "coordinates": [float(row["lon"]), float(row["lat"])],
                    },
                    "properties": {
                        "pos_code": row["pos_code"],
                        "circle": row["circle"] or "",
                        "region": row["region"] or "",
                        "cluster": row["cluster"] or "",
                        "territory": row["territory"] or "",
                        "me_code": row["me_code"] or "",
                    },
                }
                for row in rows
            ]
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
    """Returns full detail record for a single POS."""
    async with pool.acquire() as conn:
        row = await conn.fetchrow(
            """
            SELECT pos_code, latitude, longitude, circle, region, cluster, territory, me_code
            FROM pos_records WHERE pos_code = $1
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
    """Returns total and filtered POS counts for KPI display."""
    f_where, f_params = build_where({
        "circle": circle, "region": region, "cluster": cluster,
        "territory": territory, "me_code": me_code,
    })

    async with pool.acquire() as conn:
        total = await conn.fetchval("SELECT COUNT(*) FROM pos_records")
        filtered = await conn.fetchval(
            f"SELECT COUNT(*) FROM pos_records {f_where}", *f_params
        )
        return {"total": int(total), "filtered": int(filtered)}
