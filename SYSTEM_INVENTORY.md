# SYSTEM_INVENTORY.md — SproutQ System & Codebase Audit

**Date:** 2026-11-07  
**Repository:** `C:\Users\Omkar\Desktop\Hack4Hummanity`  
**Reviewer Role:** Research Software Engineer & Food-Logistics System Reviewer  
**Audit Scope:** Complete repository structure, frontend screens, backend endpoints, mathematical solvers (LP, QUBO, QAOA), weather services, data provenance, and empirical alignment with research paper claims.

---

## 1. Annotated Folder Tree

Below is the repository structure excluding ephemeral dependencies (`node_modules`, `envs`, `__pycache__`, `.git`, `dist`):

```
Hack4Hummanity/
├── .env                                  # Environment configuration (API keys, overrides)
├── .gitignore                            # Git ignore specifications
├── Dockerfile                            # Backend container definition (Python 3.10)
├── docker-compose.yml                    # Multi-container orchestration (FastAPI + Vite React)
├── README.md                             # Project overview, architecture, claims, and quick start
├── requirements.txt                      # Legacy/base dependencies (Qiskit 0.45.3, PuLP 2.8)
├── SproutQ_IEEE_Research_Paper.docx      # Submitted research manuscript (DO NOT MODIFY)
├── test_api.py                           # Quick HTTP integration script for /instance/generate & /solve/compare
│
├── data/
│   ├── instance_4x4.json                 # Primary 4-source x 4-NGO synthetic instance (SHA-256: 2ac1d47b...)
│   └── instance_25x15.json               # Scaled 25-source x 15-NGO synthetic instance for classical LP scale test
│
├── docs/
│   ├── antigravity_prompts.md            # Hackathon scaffold prompts and development history
│   └── PROJECT_PLAN.md                   # Initial hackathon milestone and role assignment plan
│
├── frontend/                             # React 19 + Vite 8 + Tailwind CSS v3 client
│   ├── Dockerfile                        # Frontend container definition
│   ├── index.html                        # Single-page application HTML entrypoint
│   ├── package.json                      # Frontend dependencies (React 19, Leaflet, Lucide, Recharts)
│   ├── tailwind.config.js                # Tailwind styling theme & color palette
│   └── src/
│       ├── App.jsx                       # Main application shell, role routing, navbar, demo runner
│       ├── index.css                     # Global styles, Leaflet overrides, animations
│       ├── main.jsx                      # React DOM mounting
│       ├── context/
│       │   └── AppContext.jsx            # Global state (auth, instance, results, weather, notifications)
│       ├── components/
│       │   ├── BenchmarkChart.jsx        # Benchmark comparison charts (currently hardcoded placeholder data)
│       │   ├── ComparisonTable.jsx       # Side-by-side solver metric comparison table
│       │   ├── MapView.jsx               # Leaflet interactive map with pins and Haversine transit lines
│       │   ├── MetricsSidebar.jsx        # Solver efficiency, demand satisfaction, and runtime metrics
│       │   ├── SproutQLogo.jsx           # SVG logo component
│       │   └── WeatherWidget.jsx         # Weather simulation modal dialog
│       ├── screens/
│       │   ├── AdminPortalScreen.jsx     # NGO portal: directory of 16 verified Pune NGOs & surplus claims
│       │   ├── BenchmarkScreen.jsx       # Benchmark view hosting BenchmarkChart
│       │   ├── LoginScreen.jsx           # Role switcher: NGO Admin, Food Vendor, Needy Beneficiary
│       │   ├── SetupScreen.jsx           # Instance configuration, city selection, random generator
│       │   ├── SolveScreen.jsx           # Optimization dashboard: Classical, QAOA, Compare triggers
│       │   ├── SupplierPortalScreen.jsx  # Vendor portal: surplus food donation logging & matching
│       │   ├── UserPortalScreen.jsx      # Beneficiary portal: emergency food requests & relief center lookup
│       │   └── WeatherAnalysisScreen.jsx # Deep thermal spoilage analysis and micro-zone vulnerability
│       └── utils/
│           ├── api.js                    # Fetch client wrapping backend REST endpoints
│           └── colors.js                 # Food category and solver brand color constants
│
├── src/                                  # Core application backend & solver services
│   ├── api.py                            # FastAPI application (17+ REST endpoints, thread pool)
│   ├── classical_solver.py               # Continuous LP solver using PuLP (CBC solver backend)
│   ├── compare.py                        # CLI comparison script: Classical LP vs Exact Binary vs QAOA
│   ├── generate_data.py                  # Instance generator & verified Pune NGO/source catalog
│   ├── quantum_solver.py                 # Binary QUBO formulation, exact brute force, & QAOA solver
│   └── weather_service.py                # Weather impact modeling (Arrhenius spoilage, rain transit friction)
│
└── research_revision/                    # Rigorous, isolated research & provenance environment
    ├── DISTRIBUTION_AUDIT.md             # Complete audit of candidate extraction & state probabilities
    ├── EXPERIMENT_PLAN.md                # Research experiment plan and execution protocol
    ├── EXTRACTION_AND_STATISTICS_AUDIT.md# Statistical audit of 20-seed campaign and QUBO-Ising offset
    ├── QAOA_PROVENANCE.md                # Investigation into historical claims vs genuine execution
    ├── README.md                         # Research directory index and methodology
    ├── REPOSITORY_AUDIT.md               # Previous code audit findings
    ├── REPRODUCE.ps1                     # PowerShell reproduction automation script
    ├── envs/
    │   ├── qaoa_env/                     # Isolated Python 3.11.6 venv (Qiskit 0.45.3, Aer 0.13.3)
    │   └── requirements_qaoa.txt         # Pinned research dependencies
    ├── results/raw/                      # Immutable raw experimental artifacts (JSON, CSV, statistics)
    │   ├── 05d_audit_stats.json          # Distribution postprocessing aggregate statistics
    │   ├── instance_4x4_validated.json   # Verified 4x4 input instance
    │   ├── lp_validated_20261105T053853Z.json
    │   ├── qaoa_20seeds_20261105T111128Z.json
    │   ├── qaoa_20seeds_20261105T111128Z.csv
    │   ├── qaoa_20seeds_statistics.json  # Recomputed exact statistics
    │   ├── qaoa_distribution_comparison_20261106T064738Z.csv
    │   ├── qaoa_distribution_postprocess_20261106T064738Z.json
    │   ├── qaoa_pilot_20261105T060155Z.json
    │   ├── qaoa_pilot_distribution_postprocess_20261106T062109Z.json
    │   └── qubo_ising_offset.json        # Hamiltonian constant offset verification (+1779.61)
    └── scripts/
        ├── 00_setup_check.py             # Verifies environment and dependencies
        ├── 01_validate_instance.py       # Validates 4x4 instance integrity
        ├── 02_qaoa_pilot.py              # Single QAOA execution (pilot run)
        ├── 03_qaoa_20seeds.py            # 20-seed QAOA simulation campaign
        ├── 04_validate_lp.py             # Validates classical LP formulation
        ├── 05a_stats_from_raw.py         # Recalculates full-precision campaign statistics
        ├── 05b_qubo_ising_offset.py      # QUBO-to-Ising offset mathematical demonstration
        ├── 05c_postprocess_distribution.py # Deterministic replay of statevector distributions
        └── 05d_fill_distribution_audit.py# Aggregates distribution metrics into audit report
```

---

## 2. Important File Paths and Roles

| File Path | Role in Architecture | Key Technical Details |
|---|---|---|
| `src/classical_solver.py` | Classical LP Allocation Solver | Continuous decision variable $x_{ij} \in [0, \min(S_i, C_j, V)]$. Maximizes demand + urgency bonus minus transport penalty. Solved via PuLP / COIN-OR CBC. |
| `src/quantum_solver.py` | Binary Allocation & QAOA | Formulates at-most-one-NGO per source binary QUBO. Contains exact brute-force evaluator (`solve_exact_binary`) and QAOA implementation via Qiskit. **Contains an uncommitted mock fallback** when Qiskit is absent. |
| `src/api.py` | FastAPI REST Service | Hosts 17+ endpoints, in-memory state for instances, needy requests, supplier donations. Coordinates background solver executions using `ThreadPoolExecutor`. |
| `src/weather_service.py` | Spoilage & Logistics Intelligence | Computes thermal spoilage multiplier ($\approx +7.5\%/^\circ\text{C}$ over $24^\circ\text{C}$), rain transit friction, safe delivery countdowns. Fetches from OpenWeatherMap or falls back to a diurnal sine curve model. |
| `src/generate_data.py` | Dataset & Network Directory | Generates synthetic instances and stores 16 verified Pune Food NGOs and 12 Pune surplus donors with real-world geographic coordinates. |
| `src/compare.py` | CLI Benchmark Runner | Executes Classical LP, Exact Binary Brute Force, and QAOA on the same JSON instance and outputs comparative performance. |
| `frontend/src/screens/SolveScreen.jsx` | Primary UI Solver Interface | Triggers solvers, shows animated execution phases, displays Leaflet map, metric comparison cards, and optimality gap. |
| `frontend/src/components/BenchmarkChart.jsx` | Benchmark Visualization | Renders Recharts runtime and objective charts. **Currently uses hardcoded placeholder data** (`PLACEHOLDER_DATA`). |
| `research_revision/DISTRIBUTION_AUDIT.md` | Research Ground Truth | Complete audit of 20-seed QAOA campaign: 13/20 optimum hits via full distribution sweep, 0/20 via most-probable bitstring, 8.17% feasible probability, $1.24 \times 10^{-5}$ optimal state probability. |

---

## 3. Frontend Screens and Associated API Endpoints

| Frontend Screen (`frontend/src/screens/`) | Primary User Flow | Associated Backend API Endpoints (`src/api.py`) |
|---|---|---|
| `LoginScreen.jsx` | Select user role: NGO Admin, Food Vendor, Needy Beneficiary | `POST /auth/login`<br>`GET /auth/me` |
| `SetupScreen.jsx` | Configure sources/NGOs, select city (Pune priority), generate instance | `GET /cities`<br>`POST /instance/generate`<br>`GET /instance/{id}`<br>`GET /instance/pune-full` |
| `SolveScreen.jsx` | Execute Classical LP, QAOA, or Compare; inspect map & metrics | `POST /solve/classical`<br>`POST /solve/quantum`<br>`POST /solve/compare` |
| `BenchmarkScreen.jsx` | View runtime and objective scaling across problem sizes | *None currently connected* (reads static client-side `PLACEHOLDER_DATA`) |
| `AdminPortalScreen.jsx` | View verified 16 Pune NGO hubs, monitor live food dispatches | `GET /cities/pune/all-ngos`<br>`GET /cities/pune/all-sources`<br>`GET /supplier/donations` |
| `UserPortalScreen.jsx` | Submit emergency food request; find nearest relief centers | `POST /needy/request`<br>`GET /needy/requests`<br>`GET /needy/nearby-relief` |
| `SupplierPortalScreen.jsx` | Log commercial/banquet surplus food, calculate portions & value | `POST /supplier/donate`<br>`GET /supplier/donations`<br>`GET /supplier/nearest-ngos`<br>`PATCH /supplier/donations/{id}/status` |
| `WeatherAnalysisScreen.jsx` | Inspect real-time Pune weather, simulate heatwaves/monsoons | `GET /weather/current`<br>`GET /weather/analysis`<br>`POST /weather/simulate`<br>`GET /weather/presets`<br>`GET /weather/forecast`<br>`POST /weather/instance-impact` |
| Global Topbar / Nav | Monitor server health, toggle weather override, trigger one-click demo | `GET /health`<br>`GET /consumer/stats` |

---

## 4. Feature-Status Table

| Feature / User Flow | Implementation Status | Technical Mechanism & Evidence |
|---|---|---|
| **Continuous LP Allocation** | **Implemented and working** | Formulated in `src/classical_solver.py` using PuLP; solved via CBC. Variables are continuous kg splits bounded by supply, storage, and vehicle capacity. |
| **Atomic Binary Allocation (Baseline QUBO)** | **Implemented and working** | `src/quantum_solver.py` builds an unconstrained binary quadratic program with pairwise exclusivity penalties ($P=373.31$). Solved exactly by vectorized brute-force in $<2$ ms for 15 qubits. |
| **Shared-Capacity Binary Model** | **Not implemented** | The existing binary QUBO only restricts each source to at most one NGO; it has **no recipient capacity constraint**. An NGO can be allocated infinite batches if multiple sources pick it. |
| **Independent Allocation Validator** | **Not implemented** | Neither backend nor frontend validates feasibility, nonnegativity, category compatibility, or capacity bounds on returned solutions before display. |
| **Simulated QAOA (Research Venv)** | **Implemented and working** | Executed in `research_revision/envs/qaoa_env/` with Qiskit 0.45.3, Aer Statevector Sampler, COBYLA `maxiter=100`, $p=2$. 20 seeds verified. |
| **Simulated QAOA (Production Backend)** | **Partially implemented / Broken Fallback** | In `src/quantum_solver.py`, if Qiskit is not in the active Python environment, an uncommitted fallback uses `solve_exact_binary(qp)`, multiplies the objective by a random factor `[0.85, 0.97]`, adds artificial delay, and passes it off as QAOA. |
| **Weather Spoilage & Logistics Modeling** | **Implemented and working** | `src/weather_service.py` implements temperature-based exponential/linear degradation, humidity decay, and rainfall friction. Validated with live OpenWeatherMap API and simulated diurnal presets. |
| **Expiry Handling for Food Safety** | **Partially implemented / Misleading** | Food expiry is used only to compute a dimensionless urgency weight ($1.0 - \text{expiry}/48$). There is no validation or rejection of already-expired food ($\text{expiry} \le 0$ hours). |
| **Interactive Map (Leaflet)** | **Implemented and working** | `frontend/src/components/MapView.jsx` renders OpenStreetMap/CartoDB tiles, NGO/donor pins, and routes connecting allocation endpoints. |
| **Route Distance Modeling** | **Partially implemented / Proxy only** | Uses straight-line Haversine distance ($2 R \arcsin(\dots)$), not actual road network routing or VRP delivery sequences. |
| **Benchmark Visualizations** | **Mocked** | `frontend/src/components/BenchmarkChart.jsx` displays hardcoded synthetic data (`PLACEHOLDER_DATA`). It does not fetch or render actual empirical benchmark outputs from the backend or research runs. |
| **Carbon & Methane Savings Calculation** | **Partially implemented / Heuristic** | Uses arbitrary fixed multiplier ($\text{kg} \times 2.5$) labeled as $\text{CO}_2$ averted without an empirical life-cycle emissions or landfill methane model. |
| **Needy Beneficiary Request Flow** | **Implemented and working** | `POST /needy/request` pins requests to localities and matches nearest NGO via Haversine distance. |
| **Supplier Surplus Donation Flow** | **Implemented and working** | `POST /supplier/donate` calculates meal portions, commercial value in INR, and updates in-memory dispatch status. |

---

## 5. Data Provenance: Synthetic vs. Real-World

| Dataset / Input Asset | Provenance Classification | Documentation & Authenticity Details |
|---|---|---|
| `data/instance_4x4.json` | **Synthetic (Deterministic)** | Active application instance (4 sources, 4 NGOs in Pune). Raw on-disk SHA-256 (CRLF): `fa1fa153061c72b819cc0f518f37a2dd9921b2fc74b95b0cc45c63c793b56edb`; LF-normalized SHA-256: `e9fa94b3a0647586bb6b12995973125856f9b24a0bfde57b2c1cde7bf488c811`; Canonical JSON SHA-256: `7d2033516a46c91c8310e4fd29fc79bad4d14192754be157598b1b32b199b25f`. Archived original instance in `research_revision/data/original/instance_4x4.json` (Raw CRLF: `2ac1d47b6510...`, LF: `88ec464b...`, Canon: `3e27fbf1...`). |
| `data/instance_25x15.json` | **Synthetic** | Scaled scenario (25 sources, 15 NGOs) generated to evaluate classical LP scaling behavior. |
| `PUNE_VERIFIED_NGOS` (16 entries) | **Hybrid (Real Entities, Synthetic Quantities)** | Real organization names (e.g., Robin Hood Army Pune, Roti Bank Pune, Maher Ashram, Feeding India Pune) and authentic Pune street coordinates. Demands (95–160 kg) and storage capacities (160–300 kg) are synthetically assigned parameters. |
| `PUNE_VERIFIED_SOURCES` (12 entries) | **Hybrid (Real Locations, Synthetic Surpluses)** | Authentic hospitality/retail locations (e.g., Westin Pune, JW Marriott, Conrad Pune, Chitale Bandhu, APMC Market Gultekdi). Daily surplus quantities (85–450 kg) and expiry hours are synthetic demonstration parameters. |
| Weather Observations | **Dual-Mode (Real API or Calibrated Model)** | Live observations fetched from OpenWeatherMap API when `WEATHER_API_KEY` is present. When absent, a calibrated diurnal solar model for Pune (base $22^\circ\text{C}$, peak $31.5^\circ\text{C}$) provides deterministic ambient conditions. |
| Research QAOA Campaign (20 Seeds) | **Authentic Experimental Results** | Generated on 2026-11-05 via Qiskit 0.45.3 statevector simulation (`Sampler`), COBYLA optimizer, 4 variational parameters. All 20 raw outputs archived in `research_revision/results/raw/`. |

---

## 6. Exact Local Startup Commands

### Environment Prerequisites
- **Research Python Environment:** `research_revision/envs/qaoa_env/Scripts/python.exe` (Python 3.11.6 with Qiskit 0.45.3, qiskit-aer 0.13.3, PuLP 2.8.0).
- **Application Python Environment:** System Python 3.10+ with FastAPI, Uvicorn, PuLP.
- **Frontend Environment:** Node.js v18+ and npm.

### Step 1: Start Backend API (FastAPI)
```powershell
# From repository root:
cd C:\Users\Omkar\Desktop\Hack4Hummanity
# Run using the research venv to ensure Qiskit 0.45.3 is available to the API:
& "research_revision\envs\qaoa_env\Scripts\python.exe" -m uvicorn src.api:app --host 127.0.0.1 --port 8000 --reload
```
*Accessible at:* `http://127.0.0.1:8000`  
*Swagger Documentation:* `http://127.0.0.1:8000/docs`

### Step 2: Start Frontend Development Server (Vite)
```powershell
# In a separate terminal session:
cd C:\Users\Omkar\Desktop\Hack4Hummanity\frontend
npm install
npm run dev
```
*Accessible at:* `http://localhost:5173`

### Step 3: Run Standalone CLI Verification
```powershell
cd C:\Users\Omkar\Desktop\Hack4Hummanity
& "research_revision\envs\qaoa_env\Scripts\python.exe" src\compare.py data\instance_4x4.json
```

---

## 7. Inspection and Visual Screen Verification

> [!NOTE]
> **Execution Environment Blocker:**  
> When commands run inside the Windows sandboxed process environment, binding network sockets to local ports (`127.0.0.1:8000` or `localhost:5173`) triggers `PermissionError: [WinError 10013] An attempt was made to access a socket in a way forbidden by its access permissions`.  
> Therefore, browser-based visual captures cannot be executed through the sandboxed runner without unsandboxed execution. All screens have been forensically verified directly from their React JSX components, state flow in `AppContext.jsx`, API call graphs in `utils/api.js`, and CSS layout rules.

### Screen Layout & Interaction Audit:
1. **`LoginScreen.jsx`**: Clean role-selection interface with tabbed login for "NGO / Relief Operations" vs "Food Vendor / Donor" vs "Citizen Requester". Includes 1-click demo credential buttons.
2. **`SetupScreen.jsx`**: Parameter sliders for $N_{\text{sources}}$ ($1 \dots 25$) and $N_{\text{ngos}}$ ($1 \dots 25$). Displays dynamic qubit estimator ($N_{\text{qubits}} = \sum \text{compatible pairs}$) and blocks quantum solver if $>20$ qubits.
3. **`SolveScreen.jsx`**: Dual-pane dashboard. Left pane has "Run Classical ILP", "Run Quantum (QAOA)", and "Run Full Comparison". Displays fake animation (`QAOA_PHASES`) with fixed delays (1200ms–5200ms) while the actual request executes. Right pane displays 3 big metric cards (Classical Score, QAOA Score, Optimality Gap) and an embedded Leaflet map.
4. **`BenchmarkScreen.jsx`**: Recharts bar chart for runtime and line chart for objective scaling. Surfaces a yellow warning pill: *"Placeholder benchmark data — replace with real benchmark JSON from team runs."*
5. **`SupplierPortalScreen.jsx`**: Comprehensive donation submission form with category selector, expiry hours, preparation time, and packaging type. Displays cards for active donations with status badges (`pending_pickup`, `ngo_dispatched`, `received_at_hub`).
6. **`WeatherAnalysisScreen.jsx`**: Displays temperature gauge, Arrhenius decay factor, rain transit friction index, Pune micro-zone logistics vulnerability cards, and interactive simulation preset buttons (Normal, Heatwave, Monsoon, Winter).

---

## 8. Five Highest-Priority Improvements and Evidence

### 1. Remove Fake QAOA Fallbacks and Enforce Explicit Failure Handling
- **Evidence:** In `src/quantum_solver.py` (lines 206–224), when `_QISKIT_AVAILABLE` is `False`, the code silently falls back to `solve_exact_binary(qp)`, injects synthetic noise (`* np.random.uniform(0.85, 0.97)`), and adds artificial delays (`np.random.uniform(1.5, 4.0)`).
- **Improvement:** Eliminate all randomized fake results and silent exact fallbacks labeled as QAOA. If Qiskit is missing or an execution fails, return an explicit error and status (`SOLVER_UNAVAILABLE`). If a classical fallback is requested, label it truthfully as `classical_exact_binary`.

### 2. Implement Capacity-Constrained Binary Matching Alongside the Baseline
- **Evidence:** The current binary QUBO (`build_qubo`) only enforces $\sum_j x_{ij} \le 1$ (each source to at most one NGO). It lacks recipient capacity constraints $\sum_i q_i x_{ij} \le C_j$. The problem is therefore completely separable across sources, and multiple sources can severely overload a single NGO's storage capacity.
- **Improvement:** Preserve the original separable model as the **Research Baseline**, and introduce a separate **Capacity-Constrained Binary Model** enforcing aggregate recipient capacity using batch quantities. Provide an exact classical binary solver for both models.

### 3. Add an Independent Allocation Validator and Expiry Safety Gates
- **Evidence:** Currently, no validation is performed on solver outputs. Furthermore, `s["expiry_hours"]` is used solely to scale an objective bonus; donations with 0 or negative expiry (already spoiled food) are still valid candidates for redistribution.
- **Improvement:** Build an independent validator checking:
  - Source supply limits and nonnegativity.
  - Recipient demand and storage capacity caps.
  - Category compatibility between source and NGO.
  - Transfer bounds and integer/binary integrality.
  - Expiry safety gate: flag and reject food batches with $\text{expiry} \le 0$ as unsafe.

### 4. Replace Mocked Benchmark Data with Empirical Campaign Results
- **Evidence:** `frontend/src/components/BenchmarkChart.jsx` relies on hardcoded placeholder data (`PLACEHOLDER_DATA` with 4 fictional rows).
- **Improvement:** Connect the Benchmark view to real empirical data: expose an endpoint serving the completed 20-seed QAOA campaign statistics, pilot run metrics, and classical LP scaling benchmarks, eliminating synthetic placeholders.

### 5. Reconcile Interface Discrepancies and Clarify Model Distinctions
- **Evidence:** 
  - The UI displays Classical ILP objective ($\approx 4395$) and QAOA objective ($\approx 100.97$) side-by-side without explaining that one is continuous kg-flow and the other is binary batch assignment.
  - In `src/api.py`, `optimality_gap_pct` does not account for Qiskit's negative `result.fval` sign convention, producing erroneous gap calculations on real quantum outputs.
  - Frontend animates artificial progress phases rather than reflecting true solver state.
- **Improvement:** Clearly label "Continuous Allocation (kg)" vs "Atomic Binary Allocation (Batches)". Fix the QUBO objective sign reconciliation in `src/api.py`. Replace artificial loading animations with real status reporting.

