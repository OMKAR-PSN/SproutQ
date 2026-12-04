# SproutQ — SANKET 2026 Conference Live Demo Runbook (Windows)

**Estimated Live Demo Duration:** ~90 seconds (use `ppt_selected/` screenshots as instant backup if projector/network fails).

---

## 1. Startup Commands (PowerShell)

**Terminal 1 — Backend (System Python 3.13.7, offline-capable):**
```powershell
Set-Location "C:\Users\Omkar\Desktop\Hack4Hummanity"
python -m uvicorn src.api:app --port 8000
```

**Terminal 2 — Frontend (Built production preview):**
```powershell
Set-Location "C:\Users\Omkar\Desktop\Hack4Hummanity\frontend"
npx vite preview --port 5173 --strictPort
```

**Local URLs:**
- Frontend UI: `http://localhost:5173`
- Backend API / Docs: `http://127.0.0.1:8000/docs`

*(Optional scripted QAOA reproduction in Terminal 3 — uses isolated `qaoa_env` Python 3.11.6):*
```powershell
Set-Location "C:\Users\Omkar\Desktop\Hack4Hummanity"
research_revision\envs\qaoa_env\Scripts\python.exe sanket_2026/scripts/03_qubo_verification.py
```

---

## 2. Recommended Offline-Safe Click Sequence (~90 s)

1. **0:00 — Login:** Open `http://localhost:5173` → click **"Seva Sahayog Foundation • Kothrud Login →"** (demo NGO role). Confirm green `"API connected"` badge.
2. **0:10 — Scenario Setup:** Click **Scenario Setup** tab → keep `4` Sources, `4` NGOs, Seed `42` → click **Generate Pune Instance**.
3. **0:25 — Weather Sensitivity:** Click **Weather & Spoilage AI** tab → show diurnal fallback label (`"Synthetic diurnal fallback (not observed weather)"`) → click **Summer Heatwave (38.5°C)** preset → point out `2.09x` spoilage speed.
4. **0:45 — Solver & Comparison:** Click **Quantum Solver** tab → click **Solve with Classical** (`Continuous LP`, `535 kg` shipped in `<0.05 s`) → click **Run Full Solver Comparison** to contrast `Continuous LP`, `Capacity Binary`, `Baseline QUBO Exact`, and honest `QAOA unavailable` status.
5. **1:10 — Empirical QAOA Benchmarks:** Click **Benchmarks** tab → show saved 15-qubit 20-seed QAOA metrics (`65.0%` extraction hit vs. `1.24 × 10⁻⁵` state prob) and `0.0042 s` vs. `154.35 s` runtime bar chart.

---

## 3. Contingency & Failure Handling

- **No Internet / Weather API Unavailable:** Works automatically without internet. `weather_service.py` falls back to `"Synthetic diurnal fallback (not observed weather)"`, and `POST /weather/simulate` presets are 100% local. Never present synthetic fallback as live observed weather. *(Note: OpenStreetMap map tiles require internet; if offline, map markers and route polylines still render over the grey canvas, or switch to `ppt_selected/`.)*
- **Backend Failure:** Restart Terminal 1 (`python -m uvicorn src.api:app --port 8000`). If port `8000` is stuck, run `Get-NetTCPConnection -LocalPort 8000 | ForEach-Object { Stop-Process -Id $_.OwningProcess -Force }`.
- **Unavailable Live QAOA:** Expected in the web API (isolated in `qaoa_env`). Direct the audience to the **Benchmarks** tab (saved 15q 20-seed results) and `sanket_2026/results/03_qubo_verification.json` (13q capacity-QUBO/QAOA).
- **Instant Fallback to Captured Screenshots:** Open `C:\Users\Omkar\Desktop\Hack4Hummanity\artifacts\SANKET2026_Paper174\ppt_selected\` in Windows Photos / PowerPoint.
