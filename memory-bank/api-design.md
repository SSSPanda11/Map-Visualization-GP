# API Design

**Status: IMPLEMENTED** — All endpoints are live in `backend/main.py`.

---

## Base URL
- Local dev: `http://localhost:8000`
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

---

## Endpoints

### `GET /`
**Purpose**: Health check  
**Response**: `{ "status": "ok", "message": "POS GIS API is running." }`

---

### `GET /api/hierarchy`
**Purpose**: Returns distinct values for all 5 filter levels, narrowed by upstream selections.  
**Query Params** (all optional):

| Param | Type | Description |
|-------|------|-------------|
| `circle` | string | Filter regions/clusters/etc. by this circle |
| `region` | string | Filter clusters/territories/etc. by this region |
| `cluster` | string | Filter territories/me_codes by this cluster |
| `territory` | string | Filter me_codes by this territory |

**Response**:
```json
{
  "circles": ["Dhaka", "Chittagong", ...],
  "regions": ["Dhaka North", "Dhaka South", ...],
  "clusters": ["Cluster A", ...],
  "territories": ["Territory 1", ...],
  "me_codes": ["ME001", ...]
}
```
**Implementation note**: Uses `build_where()` helper + nested `distinct_vals()` async function. Each level is independently narrowed by all upstream filters.

---

### `GET /api/pos/map-data`
**Purpose**: GeoJSON FeatureCollection of POS points within bounding box + hierarchy filters.  
**Query Params**:

| Param | Type | Default | Description |
|-------|------|---------|-------------|
| `bbox` | string | None | `west,south,east,north` (e.g. `88.0,20.5,92.5,26.5`) |
| `zoom` | int | None | Current map zoom level (passed but not yet used server-side; reserved) |
| `circle` | string | None | Hierarchy filter |
| `region` | string | None | Hierarchy filter |
| `cluster` | string | None | Hierarchy filter |
| `territory` | string | None | Hierarchy filter |
| `me_code` | string | None | Hierarchy filter |
| `limit` | int | 5000 | Max features returned (capped at 20,000) |

**PostGIS Query Core**:
```sql
SELECT pos_code, circle, region, cluster, territory, me_code,
       ST_X(geom) AS lon, ST_Y(geom) AS lat
FROM pos_records
WHERE geom && ST_MakeEnvelope($1, $2, $3, $4, 4326)
  AND circle = $5   -- if filter applied
LIMIT $6
```

**Response**:
```json
{
  "type": "FeatureCollection",
  "features": [
    {
      "type": "Feature",
      "geometry": { "type": "Point", "coordinates": [90.4125, 23.8103] },
      "properties": {
        "pos_code": "POS-00001",
        "circle": "Dhaka",
        "region": "Dhaka North",
        "cluster": "Cluster A",
        "territory": "Territory 1",
        "me_code": "ME001"
      }
    }
  ],
  "count": 1
}
```

---

### `GET /api/pos/{pos_code}`
**Purpose**: Full detail record for a single clicked POS.  
**Path Param**: `pos_code` (string)  
**Response**:
```json
{
  "pos_code": "POS-00001",
  "latitude": 23.8103,
  "longitude": 90.4125,
  "circle": "Dhaka",
  "region": "Dhaka North",
  "cluster": "Cluster A",
  "territory": "Territory 1",
  "me_code": "ME001"
}
```
**Error**: `404` if pos_code not found.

---

### `GET /api/summary`
**Purpose**: KPI count — total POS in DB vs. total matching current filters.  
**Query Params**: Same hierarchy filters as `/api/hierarchy`.  
**Response**:
```json
{
  "total": 350000,
  "filtered": 12543
}
```