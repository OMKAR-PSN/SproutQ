# SproutQ QAOA Results Summary

> [!NOTE]
> **Status:** All practical evaluations (weather urgency ablation using application solver, shared-capacity binary MILP, classical LP scaling, and QUBO/Ising penalty polynomial audits) are **COMPLETE**.
> Historical raw results, failed runs, and original campaign outputs are preserved and unmodified.

**Last updated:** 2026-11-08 (Audit & Repair Edition)
**Repository:** `C:\Users\Omkar\Desktop\Hack4Hummanity`
**Detailed audits:**
- `research_revision/EXTRACTION_AND_STATISTICS_AUDIT.md`
- `research_revision/DISTRIBUTION_AUDIT.md`
- `research_revision/results/raw/penalty_polynomial_audit.json`
- `research_revision/results/raw/reviewer_evaluations.json`

> [!IMPORTANT]
> The submitted manuscript (`SproutQ_IEEE_Research_Paper.docx`) is intentionally preserved untouched pending final review synthesis. All new findings and corrected figures are documented in `REVIEWER_RESPONSE_EVIDENCE.md` and `SproutQ_review_package.zip`.

> [!IMPORTANT]
> **QAOA Distribution Reconstruction Notice:** The distribution postprocessing script (`05c_postprocess_distribution.py`) **reruns the optimization** from the original deterministic seeds using recorded parameters. It is **not** a direct evaluation of saved original final angles (which were not logged at full floating-point precision in historical 20-run logs). Reconstructed distributions reflect deterministic re-executions of the COBYLA optimization under identical configuration.


---

## Environment

| Item | Value |
|------|-------|
| Python | 3.11.6 |
| Qiskit (meta) | 0.45.3 |
| qiskit-terra | 0.45.3 |
| qiskit-algorithms | 0.2.2 |
| qiskit-optimization | 0.6.1 |
| numpy | 1.26.4 |
| scipy | 1.11.4 |
| Interpreter | `research_revision/envs/qaoa_env/Scripts/python.exe` |

---

## Instance

| Item | Value |
|------|-------|
| Active Frozen File | `data/instance_4x4.json` |
| Raw On-Disk SHA-256 (CRLF) | `fa1fa153061c72b819cc0f518f37a2dd9921b2fc74b95b0cc45c63c793b56edb` |
| LF-Normalized SHA-256 (UNIX) | `e9fa94b3a0647586bb6b12995973125856f9b24a0bfde57b2c1cde7bf488c811` |
| Canonical JSON SHA-256 | `7d2033516a46c91c8310e4fd29fc79bad4d14192754be157598b1b32b199b25f` |
| Historical Archive File | `research_revision/data/original/instance_4x4.json` |
| Archived Raw SHA-256 (CRLF) | `2ac1d47b6510a8e6300386120c9496d6e4337625dd3d5c6c4bf02232574b7bfc` |
| Archived LF-Normalized SHA-256 | `88ec464b8f195999bfc6257538b3d8e54a74f3a0154c80d8315aeb34fac57a4e` |
| Archived Canonical JSON SHA-256 | `3e27fbf1a650b5f6b4f07c514e095664f78fea6ec03646396c51d1792e682e76` |
| Sources × NGOs | 4 × 4 |
| Eligible pairs (qubits) | 15 |
| Exact binary optimum | **100.974595** |
| Optimal assignment | All 4 sources → NGO_PUN_01 |
| Penalty P | 373.310319 |
| QUBO Ising offset | **+1779.609328** |

---

## QAOA Configuration

| Parameter | Value |
|-----------|-------|
| Algorithm | QAOA via `MinimumEigenOptimizer` (qiskit-optimization 0.6.1) |
| Reps (p) | 2 |
| Parameters | 4 (2 gamma + 2 beta) |
| Optimizer | COBYLA (`maxiter=100` = max function evaluations) |
| Sampler | `qiskit.primitives.Sampler` (statevector, no shot noise) |
| Extraction rule | Best-feasible-by-objective across full quasi-probability distribution |

---

## Pilot Run (seed=42)

| Item | Value |
|------|-------|
| `algorithm_globals.random_seed` | 42 |
| `initial_point` | None → random draw via `algorithm_globals.random` (seeded=42) |
| Effective starting angles (eval 1) | [3.4426, −0.7681, 4.5063, 2.4802] |
| COBYLA evaluations | 58 |
| Wall time | 105.531 s |
| Utility (re-evaluated) | **100.974595** |
| Feasible | Yes |
| Optimality gap | **0.00%** |

---

## 20-Seed Campaign

**File:** `research_revision/results/raw/qaoa_20seeds_20261105T111128Z.json`

### Per-run results

| Run | Seed | Utility | Gap % | Evals | Wall (s) | Hits opt |
|-----|------|---------|-------|-------|----------|----------|
| 0 | 0 | 100.974595 | 0.0000 | 50 | 113.8 | YES |
| 1 | 1 | 100.974595 | 0.0000 | 53 | 191.9 | YES |
| 2 | 2 | 100.366158 | 0.6026 | 54 | 167.8 | — |
| 3 | 3 | 100.974595 | 0.0000 | 54 | 173.2 | YES |
| 4 | 4 | 100.974595 | 0.0000 | 43 | 154.0 | YES |
| 5 | 5 | 99.469824 | 1.4902 | 43 | 129.4 | — |
| 6 | 6 | 100.974595 | 0.0000 | 47 | 139.3 | YES |
| 7 | 7 | 99.161704 | 1.7954 | 41 | 119.5 | — |
| 8 | 8 | 100.974595 | 0.0000 | 41 | 146.7 | YES |
| 9 | 9 | 100.974595 | 0.0000 | 50 | 174.0 | YES |
| 10 | 10 | 100.974595 | 0.0000 | 55 | 178.0 | YES |
| **11** | **11** | **100.591418** | **0.3795** | **52** | **15623.6** | — |
| 12 | 12 | 100.974595 | 0.0000 | 65 | 102.8 | YES |
| 13 | 13 | 100.674278 | 0.2974 | 54 | 87.4 | — |
| 14 | 14 | 100.974595 | 0.0000 | 70 | 189.7 | YES |
| 15 | 15 | 100.974595 | 0.0000 | 47 | 141.7 | YES |
| 16 | 16 | 100.974595 | 0.0000 | 48 | 161.9 | YES |
| 17 | 17 | 100.587226 | 0.3836 | 59 | 168.7 | — |
| 18 | 18 | 100.974595 | 0.0000 | 69 | 260.8 | YES |
| 19 | 19 | 99.469824 | 1.4902 | 49 | 132.1 | — |

### Summary statistics (from raw JSON, full precision)

| Metric | Mean | Std dev (sample) | Median | Min | Max |
|--------|------|-----------------|--------|-----|-----|
| Utility | 100.6495 | 0.5830 | 100.9746 | 99.1617 | 100.9746 |
| Gap % | 0.3219 | 0.5774 | 0.0000 | 0.0000 | 1.7954 |
| COBYLA evals | 52.20 | 8.40 | 51.0 | 41 | 70 |
| Wall time — all 20 (s) | 927.811 | 3459.232 | 157.938 | 87.375 | 15623.578 |
| Wall time — excl. run 11 (s) | **154.349** | 38.949 | 153.969 | 87.375 | 260.797 |

**Feasibility:** 20/20 · **Optimum hits:** 13/20 (65%) · **Infeasible:** 0/20

---

## Energy Convention

| Quantity | Value |
|----------|-------|
| QUBO sense | MINIMIZE (negated from original MAXIMIZE) |
| Ising offset C | +1779.609328 |
| Identity | QUBO_obj(x) = Ising_energy(z) + offset |
| raw_fval_qiskit | QUBO_obj at the best decoded bitstring |
| Callback fval | Ising expectation at each optimizer step — not decoded utility |

Callback fval range (pilot): min = −691.77, max = +599.39.
All correspond to exploratory or infeasible states; QUBO_obj = fval + 1779.61.

---

## Historical Claims

All pre-experiment claims are **unverified in evidence inspected**. No saved outputs from the alleged
original run were found. The new campaign reproduces the 100.97 / 0.00% gap result independently.

---

## Key Audit Corrections

1. **Extraction rule** was mis-stated as "most-probable bitstring" — correct rule is best-feasible-by-objective across the entire distribution
2. **`initial_point=None`** was mis-stated as "zeros" — actual behavior is random uniform draw via `algorithm_globals.random`
3. **Runtime statistics** now include std dev and median; corrected mean (excl. run 11) = **154.349 s** ✓
4. **Machine sleep** for run 11 is a hypothesis only — not confirmed
5. **Script provenance gap** for `03_qaoa_20seeds.py` — original overwritten; computational logic preserved

---

## Distribution Postprocessing (NEW — task-405, completed 2026-11-06T06:47Z)

> [!IMPORTANT]
> These are NEW postprocessing evaluations (deterministic reruns of the COBYLA optimization from original seeds; not evaluation of saved final angles).
> They do NOT replace the original campaign results. Script: `05c_postprocess_distribution.py` v3.
> Full details: `research_revision/DISTRIBUTION_AUDIT.md`

### Pilot run (seed=42)

| Metric | Value |
|--------|-------|
| Total feasible probability | **2.08%** |
| Total exact-optimal probability | **~2×10⁻⁶** (barely above 1e-6 cutoff) |
| Most-probable bitstring utility | **128.4** (INFEASIBLE) |
| Most-probable bitstring probability | **1.82%** |
| Extraction matches reported assignment | **True** ✓ |

### 20-seed campaign distribution

| Metric | Mean | Std | Median | Min | Max |
|--------|------|-----|--------|-----|-----|
| Total feasible probability | **8.17%** | 10.13% | 6.08% | 0.63% | 45.86% |
| Exact-optimal state probability | **1.24×10⁻⁵** | 1.59×10⁻⁵ | 7.76×10⁻⁶ | 2.97×10⁻⁸ | 6.53×10⁻⁵ |
| Most-probable bitstring probability | 1.40% | 1.73% | 0.77% | 0.02% | 7.24% |
| Most-probable bitstring utility | 115.46 | 48.65 | 113.76 | 16.37 | 197.96 |

**Key counts:**
- Extraction matches original: **20/20** ✓
- Exact-optimum hits (confirmed): **13/20** (65%)
- Most-probable bitstring IS exact optimum: **0/20**

> [!CAUTION]
> The 100% feasibility and 65% optimum-hit rate are properties of the **extraction procedure**
> (sweep of full distribution), NOT of quantum state quality. A single-shot measurement
> from the final-state distribution would yield a feasible solution with ~8% probability
> (mean) and the exact optimum with ~1.2×10⁻⁵ probability (mean, 20-seed).

---

## Completed Practical Evaluations (NEW — 2026-11-07)

### 1. Weather Urgency Ablation Study (`06_reviewer_evaluations.py`)
Controlled comparison between Policy A (Fixed urgency: $W=5.0$) and Policy B (Weather-aware urgency: $W=5.0 \times S_m$) holding transport friction fixed at 1.00x, evaluated under common physical metrics:
- **Unconstrained Supply (`data/instance_4x4.json`):** Shipped mass is identical at **535.0 kg** under both policies (0.0 kg allocation shift; UWDM = 459.8). On this specific instance, network capacity accommodates all source supplies across viable edges, leaving physical allocations identical. This behavior is an instance-specific geometric property and does not imply that supply being below demand prevents urgency from altering routing in general.
- **Capacity Bottleneck Case (`data/instance_bottleneck.json`):**
  - **Classification:** **Constructed prioritization example (illustrates algorithmic re-prioritization under thermal decay; does NOT represent measured food-waste reduction)**.
  - **Climate Settings:** Heatwave (38.5°C, 0mm rain), thermal spoilage multiplier $S_m = 2.0125$, road transit delay held fixed at 1.00x.
  - **Allocated Mass:** Exactly **100.0 kg** under both policies (storage capacity bottleneck).
  - **Perishable Cooked Meals:** Increases from **0.0 kg to 100.0 kg** (+100.0 kg).
  - **Shelf-Stable Canned Goods:** Decreases from 100.0 kg to 0.0 kg.
  - **Urgency-Weighted Delivered Mass (UWDM):** Increases from **10.0 to 81.3665 (+71.3665 units)**.
  - **Average Transit Distance:** Increases from **0.69 km to 30.58 km (+29.89 km)** because the cooked meals source is farther away (30.58 km vs 0.69 km). Policy B absorbs greater transit distance to prioritize perishable food before thermal decay.
- **Rainstorm Transit Delay Effect (Monsoon 45mm rain, 1.54x friction):** Shipped mass remains 535.0 kg; average delivery distance decreases from 9.75 km to **9.56 km (-0.19 km per shipment)** as per-km transit costs penalize longer routes.

### 2. Classical LP Scalability Benchmarks (10 repeats, CBC solver, monotonic timer)
Every repetition recorded actual solver status (`pulp.LpStatus`, never hardcoded), actual unrounded objective, and compatibility-filtered decision variable counts ($x_{s,n,v}$):
- **4×4 (Frozen, Raw: `fa1fa153...`, Canon: `7d203351...`):** 15 compatible variables (16 pairs), 121.50 ms ± 85.13 ms (535.0 kg delivered, Status: Optimal 10/10)
- **8×8:** 54 compatible variables (64 pairs), 183.21 ms ± 96.71 ms (990.0 kg delivered, Status: Optimal 10/10)
- **16×16:** 202 compatible variables (256 pairs), 236.65 ms ± 87.71 ms (1,945.0 kg delivered, Status: Optimal 10/10)
- **25×15:** 285 compatible variables (375 pairs), 225.68 ms ± 87.00 ms (1,820.0 kg delivered, Status: Optimal 10/10)
- **50×30:** 1,103 compatible variables (1,500 pairs), 603.88 ms ± 323.44 ms (3,292.7 kg delivered, Status: Optimal 10/10)
- **100×50:** 3,471 compatible variables (5,000 pairs), 1,048.18 ms ± 433.99 ms (5,131.5 kg delivered, Status: Optimal 10/10)
Across the evaluated range (15 to 3,471 compatible decision variables), CBC solved the continuous relaxation with mean runtimes ranging from **121.50 ms to 1.05 s** with 100% feasibility and optimality.

### 3. Shared-Capacity Binary Allocation vs Baseline QUBO
- **4×4 Canonical Instance:**
  - Baseline Separable Binary: 102.50 obj, but overloads NGO_PUN_01 by **315.0 kg** (143% excess).
  - Capacity-Constrained Binary (Classical ILP): **101.20 obj, 0.0 kg overload** (cost of capacity safety = 1.30 points).
- **6×4 Binding Instance:**
  - Baseline overloads storage by **555.0 kg**.
  - Capacity-Constrained Binary (Classical ILP) routes with **0.0 kg overload** (130.00 obj).
- **8×6 Binding Instance:**
  - Baseline overloads storage by **705.0 kg** across 2 recipient hubs.
  - Capacity-Constrained Binary (Classical ILP) routes with **0.0 kg overload** (178.37 obj).
*(Note: Shared-capacity constraints were evaluated strictly via the classical ILP solver; shared-capacity QUBO/QAOA was not executed).*

### 4. Exploratory QAOA Feasibility Pilot (`07_qaoa_bounded_investigation.py`)
Tested 3 bounded settings across 7 exploratory configurations on 15 qubits:
- **Depth Scaling ($p=3$ vs $p=2$ on Seed 42, $P=46.66$):** Exact-optimal state probability increased from $3.79 \times 10^{-6}$ to **$6.30 \times 10^{-4}$** (166-fold factor on this seed) and feasible subspace probability shifted from $1.11\%$ to **$6.15\%$**.
- **Penalty Tuning ($P=46.66$ vs $P=373.31$):** At $P=46.66$, COBYLA continued evaluating across the full 100-200 budget rather than halting at 53-58 evaluations.
- **Optimum Extraction:** MinimumEigenOptimizer candidate extraction reached the global optimum (100.9746) in **7 of 7 exploratory runs (100%)**, whereas most-probable bitstring sampling returned infeasible states in 6/7 runs and a suboptimal state in 1/7.

---

## All Experiments Completed Status

| Experiment | Status | Location / Artifact |
| :--- | :--- | :--- |
| **Weather-vs-fixed urgency** | **COMPLETE** | `research_revision/results/raw/reviewer_evaluations.json` |
| **Shared-capacity binary comparison** | **COMPLETE** | `research_revision/results/raw/reviewer_evaluations.json` |
| **Continuous LP scaling benchmarks** | **COMPLETE** | `research_revision/results/raw/reviewer_evaluations.json` |
| **Independent allocation validator** | **COMPLETE** | `src/validator.py`, `tests/test_allocation_edge_cases.py` |
| **Distribution postprocessing** | **COMPLETE** | `research_revision/results/raw/05d_audit_stats.json` |
| **Bounded QAOA feasibility remedies** | **COMPLETE** | `research_revision/results/raw/qaoa_investigation.json` |
