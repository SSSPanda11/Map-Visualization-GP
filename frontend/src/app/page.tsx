"use client";

import dynamic from "next/dynamic";
import { useState } from "react";
import { FilterState } from "@/lib/api";

// MapLibre uses browser APIs — load only on client
const MapCanvas = dynamic(() => import("@/components/MapCanvas"), { ssr: false });
const FilterSidebar = dynamic(() => import("@/components/FilterSidebar"), { ssr: false });

const DEFAULT_FILTERS: FilterState = {
  circle: "",
  region: "",
  cluster: "",
  territory: "",
  me_code: "",
};

export default function HomePage() {
  const [filters, setFilters] = useState<FilterState>(DEFAULT_FILTERS);
  const [pendingFilters, setPendingFilters] = useState<FilterState>(DEFAULT_FILTERS);
  const [applyTrigger, setApplyTrigger] = useState(0);

  const handleApply = () => {
    setFilters({ ...pendingFilters });
    setApplyTrigger((n) => n + 1);
  };

  const handleClear = (cleared: FilterState) => {
    setPendingFilters(cleared);
    setFilters(cleared);
    setApplyTrigger((n) => n + 1);
  };

  return (
    <div className="app-layout">
      <FilterSidebar
        filters={pendingFilters}
        onChange={(f) => {
          // If filters are cleared entirely, auto-apply
          const isEmpty = !Object.values(f).some(Boolean);
          setPendingFilters(f);
          if (isEmpty) handleClear(f);
        }}
        onApply={handleApply}
      />
      <MapCanvas filters={filters} applyTrigger={applyTrigger} />
    </div>
  );
}
