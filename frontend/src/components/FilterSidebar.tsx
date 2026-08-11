"use client";

import { useCallback, useEffect, useState } from "react";
import { FilterState, HierarchyData, SummaryData, fetchHierarchy, fetchSummary } from "@/lib/api";

interface Props {
    filters: FilterState;
    onChange: (filters: FilterState) => void;
    onApply: () => void;
}

const EMPTY_HIERARCHY: HierarchyData = {
    circles: [],
    regions: [],
    clusters: [],
    territories: [],
    me_codes: [],
};

export default function FilterSidebar({ filters, onChange, onApply }: Props) {
    const [hierarchy, setHierarchy] = useState<HierarchyData>(EMPTY_HIERARCHY);
    const [summary, setSummary] = useState<SummaryData | null>(null);
    const [loading, setLoading] = useState(false);

    const loadHierarchy = useCallback(async () => {
        setLoading(true);
        try {
            const [h, s] = await Promise.all([
                fetchHierarchy(filters),
                fetchSummary(filters),
            ]);
            setHierarchy(h);
            setSummary(s);
        } catch (e) {
            console.warn("Hierarchy fetch error:", e);
        } finally {
            setLoading(false);
        }
    }, [filters]);

    useEffect(() => {
        loadHierarchy();
    }, [loadHierarchy]);

    const handleChange = (field: keyof FilterState, value: string) => {
        // Reset downstream filters when an upstream one changes
        const newFilters: FilterState = { ...filters, [field]: value };
        if (field === "circle") {
            newFilters.region = "";
            newFilters.cluster = "";
            newFilters.territory = "";
            newFilters.me_code = "";
        } else if (field === "region") {
            newFilters.cluster = "";
            newFilters.territory = "";
            newFilters.me_code = "";
        } else if (field === "cluster") {
            newFilters.territory = "";
            newFilters.me_code = "";
        } else if (field === "territory") {
            newFilters.me_code = "";
        }
        onChange(newFilters);
    };

    const handleClear = () => {
        onChange({ circle: "", region: "", cluster: "", territory: "", me_code: "" });
    };

    const hasFilters = Object.values(filters).some(Boolean);
    const formatNum = (n: number) => n >= 1000 ? `${(n / 1000).toFixed(0)}k` : String(n);

    return (
        <aside className="sidebar" aria-label="Filter Panel">
            {/* Header */}
            <div className="sidebar-header">
                <div className="sidebar-logo">
                    <div className="sidebar-logo-icon" aria-hidden="true">📍</div>
                    <div>
                        <div className="sidebar-title">POS GIS Dashboard</div>
                        <div className="sidebar-subtitle">Geographic Intelligence</div>
                    </div>
                </div>
            </div>

            {/* KPI Cards */}
            <div className="kpi-row">
                <div className="kpi-card animate-in">
                    <div className="kpi-label">Total POS</div>
                    <div className="kpi-value total">
                        {summary ? formatNum(summary.total) : <span className="skeleton" style={{ height: 22, width: 45, display: 'block' }} />}
                    </div>
                </div>
                <div className="kpi-card animate-in">
                    <div className="kpi-label">Filtered</div>
                    <div className="kpi-value">
                        {summary ? formatNum(summary.filtered) : <span className="skeleton" style={{ height: 22, width: 45, display: 'block' }} />}
                    </div>
                </div>
            </div>

            {/* Filters */}
            <div className="filter-section">
                <div className="filter-group-label">Hierarchy Filters</div>

                {/* Circle */}
                <div className="filter-select-wrapper">
                    <div className="filter-select-label">
                        <span className="level-badge">1</span>
                        Circle
                    </div>
                    <select
                        id="filter-circle"
                        className="filter-select"
                        value={filters.circle}
                        onChange={(e) => handleChange("circle", e.target.value)}
                        disabled={loading}
                    >
                        <option value="">All Circles</option>
                        {hierarchy.circles.map((c) => (
                            <option key={c} value={c}>{c}</option>
                        ))}
                    </select>
                    <svg className="select-arrow" width="10" height="6" viewBox="0 0 10 6" fill="currentColor">
                        <path d="M1 1l4 4 4-4" stroke="currentColor" strokeWidth="1.5" fill="none" strokeLinecap="round" />
                    </svg>
                </div>

                {/* Region */}
                <div className="filter-select-wrapper">
                    <div className="filter-select-label">
                        <span className="level-badge">2</span>
                        Region
                    </div>
                    <select
                        id="filter-region"
                        className="filter-select"
                        value={filters.region}
                        onChange={(e) => handleChange("region", e.target.value)}
                        disabled={loading || !filters.circle}
                    >
                        <option value="">All Regions</option>
                        {hierarchy.regions.map((r) => (
                            <option key={r} value={r}>{r}</option>
                        ))}
                    </select>
                    <svg className="select-arrow" width="10" height="6" viewBox="0 0 10 6" fill="currentColor">
                        <path d="M1 1l4 4 4-4" stroke="currentColor" strokeWidth="1.5" fill="none" strokeLinecap="round" />
                    </svg>
                </div>

                {/* Cluster */}
                <div className="filter-select-wrapper">
                    <div className="filter-select-label">
                        <span className="level-badge">3</span>
                        Cluster
                    </div>
                    <select
                        id="filter-cluster"
                        className="filter-select"
                        value={filters.cluster}
                        onChange={(e) => handleChange("cluster", e.target.value)}
                        disabled={loading || !filters.region}
                    >
                        <option value="">All Clusters</option>
                        {hierarchy.clusters.map((c) => (
                            <option key={c} value={c}>{c}</option>
                        ))}
                    </select>
                    <svg className="select-arrow" width="10" height="6" viewBox="0 0 10 6" fill="currentColor">
                        <path d="M1 1l4 4 4-4" stroke="currentColor" strokeWidth="1.5" fill="none" strokeLinecap="round" />
                    </svg>
                </div>

                {/* Territory */}
                <div className="filter-select-wrapper">
                    <div className="filter-select-label">
                        <span className="level-badge">4</span>
                        Territory
                    </div>
                    <select
                        id="filter-territory"
                        className="filter-select"
                        value={filters.territory}
                        onChange={(e) => handleChange("territory", e.target.value)}
                        disabled={loading || !filters.cluster}
                    >
                        <option value="">All Territories</option>
                        {hierarchy.territories.map((t) => (
                            <option key={t} value={t}>{t}</option>
                        ))}
                    </select>
                    <svg className="select-arrow" width="10" height="6" viewBox="0 0 10 6" fill="currentColor">
                        <path d="M1 1l4 4 4-4" stroke="currentColor" strokeWidth="1.5" fill="none" strokeLinecap="round" />
                    </svg>
                </div>

                {/* ME Code */}
                <div className="filter-select-wrapper">
                    <div className="filter-select-label">
                        <span className="level-badge">5</span>
                        ME Code
                    </div>
                    <select
                        id="filter-me-code"
                        className="filter-select"
                        value={filters.me_code}
                        onChange={(e) => handleChange("me_code", e.target.value)}
                        disabled={loading || !filters.territory}
                    >
                        <option value="">All ME Codes</option>
                        {hierarchy.me_codes.map((m) => (
                            <option key={m} value={m}>{m}</option>
                        ))}
                    </select>
                    <svg className="select-arrow" width="10" height="6" viewBox="0 0 10 6" fill="currentColor">
                        <path d="M1 1l4 4 4-4" stroke="currentColor" strokeWidth="1.5" fill="none" strokeLinecap="round" />
                    </svg>
                </div>
            </div>

            {/* Actions */}
            <div className="filter-actions">
                <button
                    id="btn-apply-filters"
                    className="btn btn-primary"
                    onClick={onApply}
                    disabled={loading}
                >
                    🔍 Apply Filters
                </button>
                {hasFilters && (
                    <button
                        id="btn-clear-filters"
                        className="btn btn-ghost"
                        onClick={handleClear}
                        title="Clear all filters"
                    >
                        ✕ Clear
                    </button>
                )}
            </div>
        </aside>
    );
}
