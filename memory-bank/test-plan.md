# Test Plan

## Overview
This defines our strategy for verifying correctness and performance at 350,000 points.

### 1. Database Index Performance Test
- **Objective**: Ensure bounding box queries do not scan the entire table.
- **Methodology**: Generate 500,000 dummy points globally. Using `EXPLAIN ANALYZE SQL...`, ensure `Index Scan (GIST)` is utilized for intersection searches and query resolves in < 50ms.

### 2. API Endpoint Profiling
- **Objective**: Ensure the backend accurately translates Hierarchy arrays into SQL filters.
- **Methodology**: Using `pytest` or `Jest`, mock GET requests with `circle=Dhaka`. Ensure return code is 200 and JSON structure adheres to `{ type: FeatureCollection, features: [...] }`.

### 3. Rendering / Browser Load Test
- **Objective**: The map does not cause JS thread locks for longer than 300ms.
- **Methodology**: Use Chrome DevTools Performance Profiler. Load dashboard zoomed entirely out. Measure clustering frame rate.