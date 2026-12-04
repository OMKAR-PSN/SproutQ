# SproutQ — SANKET 2026 (Paper ID 174) Readiness & Audit Deliverables

**Project:** SproutQ — Weather-Aware Surplus Food Redistribution Using Continuous Allocation and Binary Quadratic Optimization  
**Conference:** SANKET 2026, IIT Bombay | **Paper ID:** 174  
**Authors:** Omkar Nikam, Atharva Gonde, Dishan Shaikh, Prof. Pradnya Narkhede, Prof. Pallavi Dhade, Prof. Pranita Chaudhary

## Folder Contents

- `screenshots/` — 11 real Chrome screenshots (`3840×2160` @2x DPI from `1920×1080` viewport) of the live SproutQ application.
- `ppt_selected/` — Best 5 screenshots selected for the 10-minute SANKET 2026 presentation.
- `reports/`
  - `FINAL_READINESS_REPORT.md` — Executive readiness verdict and environment/solver status.
  - `FEATURE_VERIFICATION.md` — Complete feature verification matrix.
  - `RESEARCH_VALIDATION.md` — Scenario-by-scenario mathematical & empirical validation against reference values.
  - `SCREENSHOT_GUIDE.md` — Slide mapping, academic captions, and 15–25 s speaker notes.
  - `CHANGES_AND_FIXES.md` — Exact defects found during audit and minimal fixes applied.
  - `DEMO_RUNBOOK.md` — Step-by-step offline-safe Windows conference demo runbook.
- `evidence/`
  - `test_results.txt` — Full `pytest tests/ -v` output (`47 passed, 1 skipped`).
  - `validation_results.json` — Automated cross-check of all 7 representative classical scenarios, 166-run summary, and 13q/15q QUBO/QAOA metrics.
  - `screenshot_manifest.json` — Complete metadata for all 11 screenshots.
  - `environment_versions.txt` — Exact Python 3.13.7, `qaoa_env` Python 3.11.6 (`Qiskit 0.45.3`), and Node `v22.19.0` package versions.
