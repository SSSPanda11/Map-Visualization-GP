# Technical QA Guide

## How to Test the Dashboard Map

1. **Verify Bootup**
   - Refresh the page. No network drops or HTTP 500 errors should occur.
2. **Initial Cluster Verification (Zoom 0-10)**
   - Expectation: Screen shows clusters (circles with numbers like "43,101") instead of individual points.
   - Panning the map does not cause clusters to glitch or vanish entirely.
3. **Filtering Verification (Cascading logic)**
   - Click 'Circle' dropdown. Select an item.
   - 'Total POS' summary card should immediately drop from 350k to whatever matches locally.
   - 'Region' dropdown should now ONLY contain regions that belong to the selected Circle.
4. **Point Detail Verification (Zoom 14+)**
   - Zoom in heavily manually. Clusters should disperse into unique circular points.
   - Clicking a point renders a tooltip showing `POS Code: XYZ`.
5. **Memory Leak Check**
   - Continuously pan Map left and right rapidly for 10 seconds. Check Task Manager / Chrome Profiler. Browser Memory should remain stable via API Garbage Collection and Tile Caching.