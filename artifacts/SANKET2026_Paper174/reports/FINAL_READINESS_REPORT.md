# Final Readiness Report — SproutQ (SANKET 2026, Paper ID 174)

**Audit Date:** 2026-12-04  
**Base Git Commit:** `0f6882986168b30e89129c7cce00c3fbcd539f07`  
**Overall Readiness Verdict:** **READY WITH MINOR LIMITATIONS**

---

## 1. Executive Summary

SproutQ's core optimization solvers (Continuous LP, Base Separable Binary, Capacity-Constrained Binary via PuLP/CBC), independent allocation validator, SQLite donor-to-NGO offer workflow, weather fallback/simulation engine, React/Vite frontend, and archived SANKET 2026 experimental evidence (`166` classical runs across `15` instances / `53` cases, plus `13`-qubit Capacity-QUBO/QAOA and `15`-qubit 20-seed QAOA) are verified and functioning cleanly.

Three legitimate frontend/backend defects uncovered during live browser and API verification were resolved with minimal targeted fixes:
1. Unchecked `.toLocaleString()` crash on `AdminPortalScreen.jsx` and `SupplierPortalScreen.jsx` when `GET /supplier/donations` omitted legacy metric keys.
2. React `ReferenceError: ijk is not defined` crash on `BenchmarkScreen.jsx` caused by raw LaTeX `$x_{ijk}$` inside JSX.
3. Missing `import time` in `src/api.py` causing `500 Internal Server Error` on `POST /weather/simulate`, plus Carto basemap `"API KEY REQUIRED"` tile watermarks in `MapView.jsx` (switched to OpenStreetMap tiles).

## 2. Source-of-Truth Note

- `SproutQ_Sanket_26_Final.pdf` is **not** present under that exact filename in the repository; `manuscript_revision/sanket_camera_ready_20261116/SproutQ_Sanket_26_Updated.pdf` and `sanket_2026/docs/FINDINGS_REPORT.md` are present alongside the verified reference values.

## 3. Component & Environment Status

| Component | Status | Details |
|---|---|---|
| **Frontend (React 19 / Vite 8.1)** | READY | Builds cleanly (`2.59 s`), served at `http://localhost:5173`, 0 console errors during final verification |
| **Backend (FastAPI / Python 3.13.7)** | READY | Running at `http://127.0.0.1:8000` (`version 3.0.0`), SQLite WAL persistence active |
| **Continuous LP (`solve`)** | READY | PuLP 3.3.2 / CBC; reproduces 4×4 (`535 kg`), bottleneck (`100 kg`), 3×3 (`160 kg`), Pune 12×16 (`1325 kg`), Delaware (`700 kg`) |
| **Base Binary (`solve_binary_separable_exact`)** | READY | Enforces source exclusivity; intentionally omits shared storage (reproduces `120 kg` overload on 3×3) |
| **Capacity-Aware Binary (`solve_binary_capacity_constrained`)** | READY | Enforces exclusivity + shared storage (`0 kg` overload across all scenarios) |
| **QAOA (Isolated `qaoa_env`, Python 3.11.6)** | READY (Offline/Scripted) | Qiskit `0.45.3` / Aer `0.13.3` verified (`13q` smoke test `SUCCESS` in `2.866 s`). Intentionally isolated from main API env; live `/solve/quantum` returns honest `UNAVAILABLE_NO_QISKIT` |
| **Weather Integration** | READY | `POST /weather/simulate` and `GET /weather/analysis` verified; falls back to clearly labeled `"Synthetic diurnal fallback (not observed weather)"` when offline |

## 4. Remaining Limitations (Disclosed)

- **Live QAOA in Web UI:** Because `qaoa_env` (`Python 3.11.6`, `Qiskit 0.45.3`) is isolated from system Python `3.13.7`, clicking live QAOA in the browser reports `QAOA unavailable` rather than running live; saved 15-qubit empirical QAOA results are shown on **Benchmarks**, and 13-qubit Capacity-QUBO/QAOA results are documented in `sanket_2026/results/03_qubo_verification.json`.
- **Single Skipped Test:** `tests/test_api_integration.py::test_real_http_requests_integration` is skipped by default unless explicitly opted in; live HTTP endpoints were separately verified directly against `http://127.0.0.1:8000`.
- **Operational Scope:** Benchmark scenarios (`Category 2/3`) use documented semi-synthetic quantities; demo auth uses fixed tokens; road-network routing and physical delivery receipts are not implemented.
