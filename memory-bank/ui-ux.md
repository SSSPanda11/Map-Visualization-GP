# UI/UX Specifications

## Screen Structure
- **Sidebar (Left) / Top Nav**: Quick unified panel for cascading filters containing `Circle`, `Region`, `Cluster`, `Territory`, and `ME Code` as auto-complete style dropdowns. Includes a CLEAR FILTERS button.
- **Main Viewport**: Full height and width dynamic Map.
- **Overlay Summary**: Semi-transparent card hovering over the Map showing Total POS (current filter) and zoom instructions.

## Interactions
- **Map Panning**: As map finishes moving, backend fetching is debounced and requests only updated bbox data.
- **Point Click**: Small tooltip/Info-window anchoring onto the point showing POS details. Map slightly pans to center the clicked POS.
- **Cluster Click**: Map smoothly zooms in, centered on that cluster, forcing the cluster to disperse.
- **Filter Applied**: Map executes `flyTo` or `fitBounds` wrapping the geographic boundaries of the selected filter to bring users directly to the data they want.