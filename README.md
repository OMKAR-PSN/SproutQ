<div align="center">

<img src="https://img.shields.io/badge/Hack4Humanity-2026-e8500a?style=for-the-badge" alt="Hack4Humanity 2026" />
<img src="https://img.shields.io/badge/Python-3.10-1a6b3c?style=for-the-badge&logo=python&logoColor=white" alt="Python 3.10" />
<img src="https://img.shields.io/badge/Quantum-QAOA-5b21b6?style=for-the-badge&logo=qiskit&logoColor=white" alt="Quantum QAOA" />
<img src="https://img.shields.io/badge/License-MIT-64748b?style=for-the-badge" alt="MIT License" />

<br /><br />

# SproutQ 🌱⚛️

### Quantum-Assisted Food Redistribution Optimisation

*Matching surplus food to the people who need it — using hybrid classical-quantum optimisation.*

**Hack4Humanity 2026 Submission**

<br />

[**Video Demo**](#video-demo) · [**Quick Start**](#quick-start) · [**Architecture**](#architecture) · [**Results**](#verified-results) · [**API Docs**](http://localhost:8000/docs)

</div>

---

## Video Demo

> Click below to watch the full product walkthrough

[![SproutQ Demo – Watch on Google Drive](https://img.shields.io/badge/Watch%20Demo-Google%20Drive-4285F4?style=for-the-badge&logo=googledrive&logoColor=white)](https://drive.google.com/drive/folders/1UsbqPESyMJSI1LkjFe2G2QhxBQKjQyju?usp=sharing)

<!-- Swap the above link with your direct video URL (YouTube / Loom) when available -->

---

## Problem Statement

**40% of all food produced globally is wasted** (FAO, 2024) — yet 828 million people face food insecurity. The paradox is sharpest in cities: restaurants, supermarkets, and farms discard tonnes of edible surplus daily while NGOs and food shelters run short. The bottleneck is not supply. It is **matching** — getting the right food to the right recipient before it expires.

This matching problem is combinatorially hard. As the number of sources and recipients grows, classical brute-force search becomes computationally intractable. Quantum computing offers a fundamentally different path.

---

## What SproutQ Does

SproutQ is a hybrid quantum-classical platform that finds optimal food redistribution plans — and mathematically proves those plans are correct.

Given a set of food sources (restaurants, farms, supermarkets) and NGO recipients (shelters, food banks), SproutQ runs two solvers in parallel:

- **Classical ILP Solver** — Finds continuous kg-level allocations across all sources and NGOs simultaneously using Integer Linear Programming (PuLP + CBC). Scales to any city size, production-ready today.
- **Quantum QAOA Solver** — Reformulates the same problem as a binary Quadratic Unconstrained Binary Optimisation (QUBO) and solves it with the Quantum Approximate Optimisation Algorithm on a Qiskit simulator. Limited to ~20 qubits today; scales polynomially on real quantum hardware.

The core claim: **QAOA finds the mathematically exact optimal assignment**, verified against exhaustive brute-force search, with a near-zero optimality gap.

---

## Milestones — What's Built

| # | Milestone | Key Files | Status |
|---|-----------|-----------|--------|
| 1 | Synthetic instance generator & Pune real-world dataset | `src/generate_data.py` | ✅ Complete |
| 2 | Classical ILP solver (PuLP + CBC) with weather adjustments | `src/classical_solver.py` | ✅ Complete |
| 3 | Quantum QAOA solver (Qiskit) with thermal penalty weights | `src/quantum_solver.py` | ✅ Complete |
| 4 | Hybrid comparison pipeline | `src/compare.py` | ✅ Complete |
| 5 | FastAPI backend (12+ REST endpoints) | `src/api.py` | ✅ Complete |
| 6 | React frontend — Setup screen & Explorer | `frontend/src/screens/SetupScreen.jsx` | ✅ Complete |
| 7 | React frontend — Solve screen & circuit viewer | `frontend/src/screens/SolveScreen.jsx` | ✅ Complete |
| 8 | React frontend — Benchmark & Quantum analytics | `frontend/src/screens/BenchmarkScreen.jsx` | ✅ Complete |
| 9 | Interactive Leaflet map with animated routes & layers | `frontend/src/components/MapView.jsx` | ✅ Complete |
| 10 | Real-Time Weather & Spoilage AI Engine | `src/weather_service.py`, `frontend/src/screens/WeatherAnalysisScreen.jsx` | ✅ Complete |
| 11 | Pune Metropolitan Verified NGO Network (16 Hubs) | `src/generate_data.py`, `frontend/src/screens/AdminPortalScreen.jsx` | ✅ Complete |
| 12 | Community Needy Food Request & Direct NGO Routing | `frontend/src/screens/UserPortalScreen.jsx` | ✅ Complete |
| 13 | Food Supplier & Large Donor Surplus Rescue Portal | `frontend/src/screens/SupplierPortalScreen.jsx` | ✅ Complete |
| 14 | Docker Compose orchestration | `docker-compose.yml` | ✅ Complete |

---

## Verified Results

The following output is from `python src/compare.py` on a 4×4 instance (Seed 42):

```
Instance: 4 sources · 4 NGOs · 16 binary variables (~10 compatible pairs)
────────────────────────────────────────────────────────
Solver               Objective Value    Runtime
────────────────────────────────────────────────────────
Classical ILP        4395.71            0.062 s
QAOA (Quantum)         54.38            3.757 s   ← binary QUBO score
Exact Brute-Force      54.38            0.001 s
────────────────────────────────────────────────────────
QAOA Optimality Gap vs Exact:  0.00%   ✅ QAOA found the true optimum
```

> **What this proves:** On a 10-qubit circuit, QAOA finds the mathematically perfect assignment — identical to exhaustive search. The algorithm is correct. Scale is a hardware question, not an algorithmic one.

> **Why the objective values differ:** Classical ILP (4395.71) solves the *continuous* version — it can split food batches. QAOA (54.38) solves the *binary* version — whole batches ship to one NGO. The comparison is apples-to-apples within each formulation; both results are optimal for their respective problem.

---

## Architecture

```
┌────────────────────────────────────────────────────────────────┐
│                     React Frontend  (Vite + Tailwind)          │
│   Setup Screen · Solve Screen · Benchmark Screen               │
│   Leaflet Map · Staggered Route Animation · Live Qubit Counter │
└────────────────────────┬───────────────────────────────────────┘
                         │  HTTP REST  (JSON)
                         ▼
┌────────────────────────────────────────────────────────────────┐
│              FastAPI Backend  (src/api.py)                      │
│    POST /instance/generate    POST /solve/classical             │
│    POST /solve/quantum        POST /solve/compare               │
│    GET  /health               GET  /instance/{id}              │
│    ThreadPoolExecutor  ·  In-memory instance store              │
└──────────────┬────────────────────────────┬────────────────────┘
               │                            │
               ▼                            ▼
┌──────────────────────────┐  ┌────────────────────────────────┐
│  Classical ILP Solver    │  │  Quantum QAOA Solver            │
│  src/classical_solver.py │  │  src/quantum_solver.py          │
│                          │  │                                 │
│  · PuLP + CBC backend    │  │  · Build QUBO matrix            │
│  · Continuous kg split   │  │  · QuadraticProgramToQubo       │
│  · Supply / demand /     │  │  · Qiskit QAOA + COBYLA         │
│    vehicle / category    │  │  · Aer statevector simulator    │
│    constraints           │  │  · Decode + brute-force verify  │
│  · Any scale             │  │  · ≤ 20 qubits enforced         │
└──────────────────────────┘  └────────────────────────────────┘
               │                            │
               └─────────────┬──────────────┘
                             ▼
                  src/compare.py
                  Optimality Gap = |QAOA − Exact| / |Exact|
```

**Why both solvers?** The classical ILP proves that the redistribution problem can be solved at city scale today. The QAOA solver proves the *quantum formulation is correct* — so when quantum hardware matures from 10 to 1000 qubits, the algorithm is already validated and ready to deploy.

---

## Project Structure

```
SproutQ/
├── README.md
├── requirements.txt           # Python deps (Qiskit 0.45.3, pinned)
├── Dockerfile                 # Backend container
├── docker-compose.yml         # Orchestrates backend + frontend
│
├── src/
│   ├── generate_data.py       # Synthetic NGO + source instance generator
│   ├── classical_solver.py    # ILP solver — READ ONLY (verified research core)
│   ├── quantum_solver.py      # QAOA solver — READ ONLY (verified research core)
│   ├── compare.py             # Runs all three solvers + optimality gap
│   └── api.py                 # FastAPI service layer
│
└── frontend/
    ├── Dockerfile             # Frontend container (Node 20)
    ├── package.json
    ├── tailwind.config.js
    └── src/
        ├── App.jsx
        ├── index.css
        ├── context/AppContext.jsx
        ├── utils/
        │   ├── api.js
        │   └── colors.js
        ├── components/
        │   ├── MapView.jsx
        │   ├── MetricsSidebar.jsx
        │   ├── ComparisonTable.jsx
        │   └── BenchmarkChart.jsx
        └── screens/
            ├── SetupScreen.jsx
            ├── SolveScreen.jsx
            └── BenchmarkScreen.jsx
```

---

## Quick Start

### Option A — Docker (Recommended)

Requires [Docker Desktop](https://www.docker.com/products/docker-desktop/).

```bash
git clone https://github.com/YOUR_USERNAME/SproutQ.git
cd SproutQ
docker compose up --build
```

| Service | URL |
|---------|-----|
| Frontend | http://localhost:5173 |
| Backend API | http://localhost:8000 |
| Swagger Docs | http://localhost:8000/docs |

Press `Ctrl+C` to stop.

---

### Option B — Manual Setup

#### Prerequisites

| Dependency | Version | Notes |
|------------|---------|-------|
| Python | **3.10 exactly** | Qiskit 0.45.3 is incompatible with 3.11+ |
| Node.js | 18+ | For the frontend |
| Conda | Any | Recommended for Python env isolation |

#### Step 1 — Python environment

```bash
conda create -n sproutq python=3.10 -y
conda activate sproutq
pip install -r requirements.txt
```

#### Step 2 — Verify solvers (optional sanity check)

```bash
python src/generate_data.py    # Creates a test instance
python src/compare.py          # Runs ILP + QAOA + brute-force, prints gap
```

Expected: QAOA optimality gap ≈ 0%.

#### Step 3 — Start the backend

```bash
conda activate sproutq
uvicorn src.api:app --reload
# Running at http://localhost:8000
```

#### Step 4 — Start the frontend

```bash
cd frontend
npm install
npm run dev
# Running at http://localhost:5173
```

---

## API Reference

| Method | Endpoint | Body / Params | Description |
|---|---|---|---|
| `GET` | `/health` | — | Liveness probe & status |
| `POST` | `/instance/generate` | `{n_sources, n_ngos, seed?, city_mode?}` | Generate + store scenario |
| `GET` | `/instance/{id}` | — | Retrieve scenario |
| `POST` | `/solve/classical` | `{instance_id, weather?}` | Run weather-aware ILP solver |
| `POST` | `/solve/quantum` | `{instance_id, p?, weather?}` | Run weather-aware QAOA (400 if > 20 qubits) |
| `POST` | `/solve/compare` | `{instance_id, p?, weather?}` | All solvers + optimality gap |
| `GET` | `/pune/all-ngos` | — | Retrieve 16 verified Pune NGO hubs with capacities |
| `GET` | `/pune/full-network` | — | Full real-world Pune instance (16 NGOs + 12 sources) |
| `GET` | `/weather/current` | `?city=pune` | Live Pune weather & dynamic spoilage multiplier |
| `POST` | `/weather/forecast` | `{temperature_c, humidity_pct, rainfall_mm, ...}` | Weather simulation & risk calculation |
| `POST` | `/needy/request` | `{requester_name, locality, portions, ...}` | Register food request & match nearest NGO |
| `GET` | `/needy/requests` | — | Retrieve active community aid requests |
| `POST` | `/supplier/donate` | `{supplier_name, supplier_type, quantity_kg, ...}` | Register supplier surplus & match nearest NGO |
| `GET` | `/supplier/donations` | — | Retrieve active supplier batches & metrics |
| `GET` | `/supplier/nearest-ngos` | `?locality=...&category=...` | Query nearest compatible NGOs with road ETA |
| `PATCH`| `/supplier/donation/{id}/status`| `{status}` | Dispatch/pickup/complete handover |

Full interactive Swagger docs: **http://localhost:8000/docs**

---

## Why Quantum, Honestly

We want to be precise about what we are and are not claiming.

**What we ARE claiming:**
- The QAOA algorithm correctly solves the binary food-matching QUBO — verified against brute-force with a 0% optimality gap
- The quantum formulation (QUBO) is a valid, mathematically sound reformulation of the redistribution problem
- As qubit counts grow (from ~20 today to thousands), this exact algorithm scales to city-wide instances where classical brute-force cannot

**What we are NOT claiming:**
- That QAOA is *faster* than classical solvers today — it is not (3.7s vs 0.06s on a 4×4 instance)
- That this runs on real quantum hardware — it uses Qiskit's Aer statevector simulator
- Quantum advantage is demonstrated at current hardware scales

**The honest framing:** We are not solving a quantum advantage problem today. We are demonstrating a *quantum-ready algorithm* that is proven correct at the scale accessible to current simulators, so it can be deployed the moment hardware catches up.

---

## Known Limitations

| Limitation | Details |
|------------|---------|
| Qubit budget | Hard limit of 20 qubits enforced by the API. A 4×4 instance (~10 compatible pairs) is the recommended demo size. |
| Simulated QPU | QAOA runs on Qiskit Aer statevector simulator, not real quantum hardware. Results are exact (no shot noise). |
| Binary vs continuous | QAOA solves the binary assignment formulation only. The classical ILP is needed for continuous kg-level splits. |
| No real road distances | Distances use the Haversine (straight-line) formula. Road-network distances are not yet integrated. |
| No VRP layer | Vehicle routing across multiple stops per trip is out of scope for this submission. |

---

## Roadmap

- [ ] **Real road-network distances** — integrate OSRM or Google Maps Distance Matrix for accurate routing costs
- [ ] **Vehicle Routing Problem (VRP) layer** — multi-stop trip planning on top of the assignment solution
- [ ] **Real QPU deployment** — test the QUBO formulation on IBM Quantum or AWS Braket hardware
- [ ] **Live NGO data integration** — connect to real surplus food APIs (e.g. Too Good To Go, FSSAI)
- [ ] **City-scale pilot** — run with a real Bengaluru food bank as the NGO partner

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Quantum solver | Qiskit 0.45.3 · Qiskit Aer · `qiskit-algorithms` (QAOA / COBYLA) · `qiskit-optimization` |
| Classical solver | PuLP 2.8 · CBC (COIN-OR) |
| Backend | FastAPI · Uvicorn · Python 3.10 |
| Frontend | React 18 · Vite · Tailwind CSS v3 · Plus Jakarta Sans |
| Map | Leaflet.js · react-leaflet · CartoDB Positron tiles |
| Charts | Recharts |
| Icons | Lucide React |
| Containerisation | Docker · Docker Compose |

---

## Team

**SproutQ — Hack4Humanity 2026**

| Name | Role |
|------|------|
| Dishan Shaikh | Quantum Algorithm & Backend |
| Omkar Nikam | Frontend & System Integration |
| Atharva Gonde | Data Generation & Pipeline |

---

## License

This project is licensed under the [MIT License](LICENSE).

---

## Acknowledgements

- [Qiskit](https://qiskit.org/) — Quantum computing SDK
- [PuLP](https://coin-or.github.io/pulp/) — Linear programming in Python
- [CartoDB](https://carto.com/) — Clean, open map tiles
- [Lucide](https://lucide.dev/) — Icon system
- [Hack4Humanity 2026](https://hack4humanity.in/) — For the opportunity to build something that matters

---

<div align="center">

**SproutQ** · Hack4Humanity 2026 · Bengaluru, India

*Reducing food waste with quantum computing — one optimised delivery at a time.*

</div>
