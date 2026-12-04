# Changes & Fixes Log (Audit Phase F)

All changes were minimal, targeted to verified defects discovered during live browser and API testing, and preserved all research formulations, frozen scenarios, and historical outputs.

| File | Defect Found | Fix Applied | Verification |
|---|---|---|---|
| `src/api.py` (line 19) | `POST /weather/simulate` crashed with `500 Internal Server Error` (`NameError: name 'time' is not defined` at lines 507 & 541) | Added `import time` at module top; added honest session-DB metrics keys to `GET /supplier/donations` | `POST /weather/simulate` (`heatwave`) returns `200 OK`; `pytest` 47 passed |
| `frontend/src/screens/AdminPortalScreen.jsx` (line 229) | White-screen crash (`TypeError: Cannot read properties of undefined (reading 'toLocaleString')`) when `GET /supplier/donations` updated `supplierMetrics` | Guarded with `(supplierMetrics?.total_value_inr ?? 0).toLocaleString('en-IN')` and qualified label `accepted (pending handover)` | Dashboard loads with 0 console errors (`01_dashboard_overview.png`) |
| `frontend/src/screens/SupplierPortalScreen.jsx` (lines 388–410) | Potential `toLocaleString` crash on `supplierMetrics` + overstated `"Meals Fed"` / `"Value Saved"` labels | Guarded with `?? 0` and updated labels to `Total Accepted` / `Est. Servings` / `Est. Value` | `vite build` succeeds; 0 runtime errors |
| `frontend/src/screens/BenchmarkScreen.jsx` (lines 78–107) | Clicking **Benchmarks** crashed React (`ReferenceError: ijk is not defined`) due to raw LaTeX `$x_{ijk}$` inside JSX | Replaced `$...$` raw LaTeX with clean JSX/Unicode (`<em>x<sub>ij</sub></em>`, `10⁻⁶`, `1.24 × 10⁻⁵`, `8.17%`, `P = 373.31`) | Benchmarks screen & charts render cleanly (`08`, `09`) |
| `frontend/src/components/MapView.jsx` (line 212) | Carto basemap tiles rendered `"API KEY REQUIRED"` watermarks across the Pune map | Switched Leaflet `<TileLayer>` to `https://tile.openstreetmap.org/{z}/{x}/{y}.png` | Real Pune OpenStreetMap streets render cleanly (`01`, `02`, `04`–`06`, `10`, `11`) |
