// API client for communicating with the FastAPI backend
const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";

export interface HierarchyData {
    circles: string[];
    regions: string[];
    clusters: string[];
    territories: string[];
    me_codes: string[];
}

export interface FilterState {
    circle: string;
    region: string;
    cluster: string;
    territory: string;
    me_code: string;
}

export interface SummaryData {
    total: number;
    filtered: number;
}

export interface GeoJSONFeature {
    type: "Feature";
    geometry: { type: "Point"; coordinates: [number, number] };
    properties: {
        pos_code: string;
        circle: string;
        region: string;
        cluster: string;
        territory: string;
        me_code: string;
    };
}

export interface GeoJSONCollection {
    type: "FeatureCollection";
    features: GeoJSONFeature[];
    count: number;
}

export interface POSDetail {
    pos_code: string;
    latitude: number;
    longitude: number;
    circle: string;
    region: string;
    cluster: string;
    territory: string;
    me_code: string;
}

function buildParams(
    filters: Partial<FilterState>,
    extra?: Record<string, string | number | undefined>
): string {
    const p = new URLSearchParams();
    if (filters.circle) p.set("circle", filters.circle);
    if (filters.region) p.set("region", filters.region);
    if (filters.cluster) p.set("cluster", filters.cluster);
    if (filters.territory) p.set("territory", filters.territory);
    if (filters.me_code) p.set("me_code", filters.me_code);
    if (extra) {
        for (const [k, v] of Object.entries(extra)) {
            if (v !== undefined) p.set(k, String(v));
        }
    }
    return p.toString();
}

export async function fetchHierarchy(
    filters: Partial<FilterState>
): Promise<HierarchyData> {
    const qs = buildParams(filters);
    const res = await fetch(`${API_BASE}/api/hierarchy?${qs}`);
    if (!res.ok) throw new Error(`Hierarchy fetch failed: ${res.status}`);
    return res.json();
}

export async function fetchMapData(
    bbox: string,
    zoom: number,
    filters: Partial<FilterState>,
    limit = 5000
): Promise<GeoJSONCollection> {
    const qs = buildParams(filters, { bbox, zoom, limit });
    const res = await fetch(`${API_BASE}/api/pos/map-data?${qs}`);
    if (!res.ok) throw new Error(`Map data fetch failed: ${res.status}`);
    return res.json();
}

export async function fetchSummary(
    filters: Partial<FilterState>
): Promise<SummaryData> {
    const qs = buildParams(filters);
    const res = await fetch(`${API_BASE}/api/summary?${qs}`);
    if (!res.ok) throw new Error(`Summary fetch failed: ${res.status}`);
    return res.json();
}

export async function fetchPOSDetail(posCode: string): Promise<POSDetail> {
    const res = await fetch(`${API_BASE}/api/pos/${encodeURIComponent(posCode)}`);
    if (!res.ok) throw new Error(`POS detail fetch failed: ${res.status}`);
    return res.json();
}
