"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import * as maplibregl from "maplibre-gl";
import { FilterState, GeoJSONCollection, fetchMapData } from "@/lib/api";

interface Props {
    filters: FilterState;
    applyTrigger: number;
}

// Dark map style using MapTiler's free tile servers
const MAP_STYLE = "https://api.maptiler.com/maps/dataviz-dark/style.json?key=get_your_own_key";
// Fallback: OpenFreeMap dark style (no key needed)
const MAP_STYLE_FALLBACK = {
    version: 8 as const,
    sources: {
        osm: {
            type: "raster" as const,
            tiles: ["https://tile.openstreetmap.org/{z}/{x}/{y}.png"],
            tileSize: 256,
            attribution: "© OpenStreetMap contributors",
            maxzoom: 19,
        },
    },
    layers: [
        {
            id: "osm-tiles",
            type: "raster" as const,
            source: "osm",
            paint: { "raster-brightness-max": 0.35, "raster-saturate": -0.5 },
        },
    ],
    glyphs: "https://demotiles.maplibre.org/font/{fontstack}/{range}.pbf",
};

const INITIAL_CENTER: [number, number] = [90.4125, 23.8103]; // Dhaka, Bangladesh
const INITIAL_ZOOM = 6;
const SOURCE_ID = "pos-data";
const CLUSTER_LAYER_ID = "clusters";
const CLUSTER_COUNT_LAYER_ID = "cluster-count";
const POINT_LAYER_ID = "unclustered-point";

export default function MapCanvas({ filters, applyTrigger }: Props) {
    const mapContainer = useRef<HTMLDivElement>(null);
    const map = useRef<maplibregl.Map | null>(null);
    const popup = useRef<maplibregl.Popup | null>(null);
    const debounceTimer = useRef<ReturnType<typeof setTimeout> | null>(null);

    const [dataLoading, setDataLoading] = useState(false);
    const [error, setError] = useState<string | null>(null);
    const [pointCount, setPointCount] = useState(0);
    const [mapReady, setMapReady] = useState(false);

    // ── Initialize Map ──────────────────────────────────────────────────
    useEffect(() => {
        if (!mapContainer.current || map.current) return;

        const m = new maplibregl.Map({
            container: mapContainer.current,
            style: MAP_STYLE_FALLBACK,
            center: INITIAL_CENTER,
            zoom: INITIAL_ZOOM,
            attributionControl: false,
        });

        m.addControl(new maplibregl.NavigationControl(), "top-right");
        m.addControl(new maplibregl.ScaleControl({ unit: "metric" }), "bottom-right");
        m.addControl(
            new maplibregl.AttributionControl({ compact: true }),
            "bottom-right"
        );

        m.on("load", () => {
            // Add GeoJSON source with MapLibre clustering
            m.addSource(SOURCE_ID, {
                type: "geojson",
                data: { type: "FeatureCollection", features: [] },
                cluster: true,
                clusterRadius: 50,
                clusterMaxZoom: 14,
            });

            // Cluster circles
            m.addLayer({
                id: CLUSTER_LAYER_ID,
                type: "circle",
                source: SOURCE_ID,
                filter: ["has", "point_count"],
                paint: {
                    "circle-color": [
                        "step",
                        ["get", "point_count"],
                        "#6366f1",
                        100, "#22d3ee",
                        1000, "#34d399",
                    ],
                    "circle-radius": [
                        "step",
                        ["get", "point_count"],
                        18,
                        100, 26,
                        1000, 36,
                    ],
                    "circle-opacity": 0.92,
                    "circle-stroke-width": 2,
                    "circle-stroke-color": "rgba(255,255,255,0.3)",
                },
            });

            // Cluster count labels
            m.addLayer({
                id: CLUSTER_COUNT_LAYER_ID,
                type: "symbol",
                source: SOURCE_ID,
                filter: ["has", "point_count"],
                layout: {
                    "text-field": ["get", "point_count_abbreviated"],
                    "text-font": ["Noto Sans Regular"],
                    "text-size": 12,
                },
                paint: {
                    "text-color": "#ffffff",
                },
            });

            // Individual point circles
            m.addLayer({
                id: POINT_LAYER_ID,
                type: "circle",
                source: SOURCE_ID,
                filter: ["!", ["has", "point_count"]],
                paint: {
                    "circle-color": "#6366f1",
                    "circle-radius": 5,
                    "circle-stroke-width": 1.5,
                    "circle-stroke-color": "#a5b4fc",
                    "circle-opacity": 0.9,
                },
            });

            setMapReady(true);
        });

        // Click: expand cluster or show POS popup
        m.on("click", CLUSTER_LAYER_ID, (e: maplibregl.MapMouseEvent) => {
            const features = m.queryRenderedFeatures(e.point, { layers: [CLUSTER_LAYER_ID] });
            if (!features.length) return;
            const clusterId = features[0].properties?.cluster_id as number;
            const source = m.getSource(SOURCE_ID) as maplibregl.GeoJSONSource;
            source.getClusterExpansionZoom(clusterId, (err: Error | null, zoom: number | null) => {
                if (err || zoom === null) return;
                const geom = features[0].geometry as GeoJSON.Point;
                m.easeTo({ center: geom.coordinates as [number, number], zoom });
            });
        });

        m.on("click", POINT_LAYER_ID, (e: maplibregl.MapLayerMouseEvent) => {
            if (!e.features?.length) return;
            const feature = e.features[0];
            const props = feature.properties as Record<string, string>;
            const geom = feature.geometry as GeoJSON.Point;
            const [lon, lat] = geom.coordinates;

            if (popup.current) popup.current.remove();
            popup.current = new maplibregl.Popup({ offset: 14, closeButton: true, maxWidth: "260px" })
                .setLngLat([lon, lat])
                .setHTML(`
          <div class="pos-popup">
            <div class="pos-popup-header">
              <div class="pos-popup-icon">📍</div>
              <span class="pos-popup-code">${props.pos_code}</span>
            </div>
            <div class="pos-popup-row">
              <span class="pos-popup-key">Circle</span>
              <span class="pos-popup-val">${props.circle || "—"}</span>
            </div>
            <div class="pos-popup-row">
              <span class="pos-popup-key">Region</span>
              <span class="pos-popup-val">${props.region || "—"}</span>
            </div>
            <div class="pos-popup-row">
              <span class="pos-popup-key">Cluster</span>
              <span class="pos-popup-val">${props.cluster || "—"}</span>
            </div>
            <div class="pos-popup-row">
              <span class="pos-popup-key">Territory</span>
              <span class="pos-popup-val">${props.territory || "—"}</span>
            </div>
            <div class="pos-popup-row">
              <span class="pos-popup-key">ME Code</span>
              <span class="pos-popup-val">${props.me_code || "—"}</span>
            </div>
            <div class="pos-popup-row" style="margin-top:6px; padding-top:6px; border-top:1px solid rgba(255,255,255,0.08)">
              <span class="pos-popup-key">Coords</span>
              <span class="pos-popup-val" style="font-family: 'JetBrains Mono',monospace; font-size:10px">${lat.toFixed(5)}, ${lon.toFixed(5)}</span>
            </div>
          </div>
        `)
                .addTo(m);
        });

        // Cursor changes
        m.on("mouseenter", CLUSTER_LAYER_ID, () => { m.getCanvas().style.cursor = "pointer"; });
        m.on("mouseleave", CLUSTER_LAYER_ID, () => { m.getCanvas().style.cursor = ""; });
        m.on("mouseenter", POINT_LAYER_ID, () => { m.getCanvas().style.cursor = "pointer"; });
        m.on("mouseleave", POINT_LAYER_ID, () => { m.getCanvas().style.cursor = ""; });

        map.current = m;

        return () => {
            m.remove();
            map.current = null;
        };
    }, []);

    // ── Fetch data helper ───────────────────────────────────────────────
    const loadMapData = useCallback(async () => {
        if (!map.current || !mapReady) return;
        const m = map.current;
        const bounds = m.getBounds();
        const zoom = Math.round(m.getZoom());

        const bbox = [
            bounds.getWest().toFixed(6),
            bounds.getSouth().toFixed(6),
            bounds.getEast().toFixed(6),
            bounds.getNorth().toFixed(6),
        ].join(",");

        setDataLoading(true);
        setError(null);
        try {
            const geojson: GeoJSONCollection = await fetchMapData(bbox, zoom, filters);
            setPointCount(geojson.count);
            const source = m.getSource(SOURCE_ID) as maplibregl.GeoJSONSource | undefined;
            if (source) source.setData(geojson as GeoJSON.FeatureCollection);
        } catch (e) {
            const msg = e instanceof Error ? e.message : "Unknown error";
            setError(msg);
        } finally {
            setDataLoading(false);
        }
    }, [mapReady, filters]);

    // ── Debounced map moveend ───────────────────────────────────────────
    useEffect(() => {
        if (!map.current || !mapReady) return;
        const m = map.current;

        const onMoveEnd = () => {
            if (debounceTimer.current) clearTimeout(debounceTimer.current);
            debounceTimer.current = setTimeout(() => loadMapData(), 350);
        };

        m.on("moveend", onMoveEnd);
        loadMapData(); // initial load

        return () => {
            m.off("moveend", onMoveEnd);
        };
    }, [mapReady, loadMapData]);

    // ── React to filter/apply changes ──────────────────────────────────
    useEffect(() => {
        if (!mapReady) return;
        loadMapData();
    }, [applyTrigger, mapReady, loadMapData]);

    return (
        <div className="map-container">
            <div ref={mapContainer} style={{ width: "100%", height: "100%" }} />

            {/* Loading overlay */}
            {dataLoading && (
                <div className="loading-overlay" aria-live="polite">
                    <div className="loading-spinner" aria-hidden="true" />
                    <div className="loading-text">Fetching POS data...</div>
                </div>
            )}

            {/* Error banner */}
            {error && (
                <div className="error-banner" role="alert">
                    ⚠️ {error}
                </div>
            )}

            {/* Status bar */}
            <div className="map-status-bar">
                <div className={`status-dot ${dataLoading ? "loading" : ""}`} />
                {dataLoading
                    ? "Loading..."
                    : `${pointCount.toLocaleString()} visible POS points`}
            </div>
        </div>
    );
}
