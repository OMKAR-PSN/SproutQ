# PRIORITIZED_IMPROVEMENT_PLAN.md — SproutQ Engineering & Research Plan

**Date:** 2026-11-07  
**Project:** SproutQ Quantum-Assisted Food Redistribution Platform  
**Author:** Research Software Engineer & Logistics Reviewer  
**Goal:** Address critical allocation reliability flaws, eliminate synthetic solver fallbacks, improve frontend transparency, execute missing reviewer evaluations, and prepare a rigorous revision evidence package.

---

## 1. Executive Summary & Principles

Every improvement in this plan satisfies three strict criteria:
1. **Physical & Logistical Reality:** Allocations must respect material supply, demand, category, recipient storage capacity, and vehicle transfer limits.
2. **Mathematical & Scientific Honesty:** Solvers must be benchmarked against identical mathematical models. No artificial runtimes, randomized fake scores, or silent solver substitutions.
3. **Model & Semantic Clarity:** The system must clearly distinguish between **Continuous Flow Allocation (kg)** and **Atomic Binary Allocation (whole batches)**, as well as between **Research Baseline (separable)** and **Capacity-Constrained Binary**.

---

## 2. Priority Matrix

| Phase | Workstream | Priority | Impact | Effort |
|---|---|---|---|---|
| **Phase 2** | Fix Allocation Reliability & Models (Continuous vs Binary + Capacity + Validator + Expiry Safety) | **P0 (Critical)** | Core system correctness; eliminates invalid logistics plans | High |
| **Phase 2** | Eliminate Mock QAOA Fallback & Fix Backend API Sign/Gap Reporting | **P0 (Critical)** | Stops deceptive fallback execution; ensures genuine solver provenance | Medium |
| **Phase 3** | Frontend Transparency (Model distinction, Diagnostics, Real benchmarks, True runtime) | **P1 (High)** | Accurate judge/user understanding; eliminates fake loading bars | Medium |
| **Phase 4** | Missing Reviewer Evaluations (Weather ablation, LP scaling, Capacity-constrained binary) | **P1 (High)** | Provides empirical evidence required by paper reviewers | High |
| **Phase 5** | Bounded QAOA Investigation (Feasible probability, Hamiltonian scale, Penalty bounds) | **P2 (Medium)** | Explains why QAOA has low feasible probability and tests bounded remedies | High |
| **Phase 6** | Comprehensive Documentation & Evidence Package | **P1 (High)** | Final reviewable audit, reviewer response matrix, claim alignment | Medium |

---

## 3. Detailed Work Breakdown

### Workstream 1: Allocation Models & Independent Validator (Phase 2)
1. **Model A: Continuous Allocation (`src/classical_solver.py`)**
   - Formulate strictly as continuous linear programming (LP).
   - Variables: $x_{ij} \ge 0$ (kilograms shipped from source $i$ to NGO $j$).
   - Constraints:
     - Source supply: $\sum_{j} x_{ij} \le S_i$.
     - NGO capacity & demand: $\sum_{i} x_{ij} \le \min(D_j, C_j)$.
     - Transfer limit: $x_{ij} \le V_{\text{cap}}$ (vehicle capacity cap).
     - Category compatibility: $x_{ij} = 0$ if category incompatible.
   - Food Safety: Exclude or flag sources where $\text{expiry} \le 0$.

2. **Model B1: Atomic Binary Baseline (`src/quantum_solver.py` - Separable Baseline)**
   - Retain the original at-most-one-NGO per source model as `binary_unconstrained_recipient` (Research Baseline).
   - Decision: $x_{ij} \in \{0, 1\}$.
   - Constraint: $\sum_{j} x_{ij} \le 1$ for each source $i$.
   - Objective: Linear match reward minus distance cost.

3. **Model B2: Capacity-Constrained Atomic Binary Model (New)**
   - Formulate atomic whole-batch allocation enforcing recipient storage capacity:
     $$\sum_{j} x_{ij} \le 1 \quad \forall i \in \text{Sources}$$
     $$\sum_{i} q_i x_{ij} \le C_j \quad \forall j \in \text{NGOs}$$
   - Implement exact classical solver for this model using PuLP binary variables (`LpBinary`).
   - Implement QUBO formulation using slack variables / quadratic penalty for recipient capacity.

4. **Independent Allocation Validator (`src/validator.py`)**
   - Independent function: `validate_allocation(instance, allocation, model_type="continuous"|"binary_baseline"|"binary_capacity")`.
   - Checks:
     - Nonnegativity & variable bounds.
     - Source supply limits (does allocated kg exceed source availability?).
     - Recipient capacity limits (does allocated load exceed NGO storage?).
     - Category compatibility.
     - Source exclusivity (in binary models, $\sum_j x_{ij} \le 1$).
     - Food safety gate: checks whether any allocated batch has $\text{expiry\_hours} \le 0$.
   - Returns structured validation report: `{valid: bool, errors: list, warnings: list, metrics: dict}`.

5. **Edge Case Test Suite (`tests/test_allocation_edge_cases.py`)**
   - No compatible NGO (all categories mismatch).
   - Insufficient recipient capacity ($C_j < \sum q_i$).
   - Single batch too large for every recipient ($q_i > C_j \forall j$).
   - Zero supply or zero demand.
   - Negative assignment rewards (distance cost exceeds demand reward).
   - Expired food ($\text{expiry} \le 0$ or missing expiry).
   - Missing or stale weather observations.
   - Solver failure handling.

---

### Workstream 2: Backend API & QAOA Truthfulness (Phase 2 & 3)
1. **Purge Fake QAOA Fallbacks:**
   - In `src/quantum_solver.py`, remove the randomized noise generator and artificial sleep timer when Qiskit is not installed.
   - When Qiskit is absent, raise `ImportError` or return status `UNAVAILABLE_NO_QISKIT` with an explicit, unmasked diagnostic message.
   - Provide an explicit endpoint parameter or flag for requesting classical exact binary solutions without mislabeling them as QAOA.
2. **Correct Objective & Optimality Gap Calculation:**
   - Reconcile Qiskit's `result.fval` (negative for minimization QUBOs) with the exact solver's positive maximization objective in `src/api.py`.
   - Provide independent re-evaluated utility alongside penalized QUBO energy.
3. **Add Model Selection to Solve Endpoints:**
   - Allow callers to choose between continuous LP, binary baseline (separable), and capacity-constrained binary.

---

### Workstream 3: Frontend Refinements (Phase 3)
1. **Model & Unit Clarity:**
   - Clearly label continuous allocations in **kilograms (kg)** with fractional splitting.
   - Clearly label binary allocations as **whole batch decisions** ($x_{ij} \in \{0, 1\}$).
2. **Diagnostics & Provenance Panel:**
   - Expandable panel showing:
     - Mathematical model name & version.
     - Real measured runtime (wall clock monotonic timer).
     - Qubit count & variational parameter count.
     - Full distribution sweep cutoff ($10^{-6}$) vs most-probable bitstring metrics.
     - Feasible probability and exact-optimal probability when QAOA is evaluated.
3. **Real Benchmark Visualizations:**
   - Replace `PLACEHOLDER_DATA` in `BenchmarkChart.jsx` with real empirical data from the 20-seed campaign and classical scaling benchmarks.
4. **Honest Progress Feedback:**
   - Remove hardcoded timer animations (`QAOA_PHASES` with synthetic delays); replace with real polling / asynchronous task status.
5. **Clear Food Safety & Weather Disclaimers:**
   - Disclose that weather spoilage acceleration is an environmental planning model, not a microbiological shelf-life guarantee.
   - Display donation expiry countdowns and explicitly flag expired items.

---

### Workstream 4: Missing Practical Evaluations (Phase 4)
1. **Weather Urgency Ablation Study:**
   - Paired instances under identical supply, demand, locations, and capacities.
   - Policy 1: Fixed urgency ($w_{\text{urgency}} = 5.0$, nominal shelf life).
   - Policy 2: Weather-aware urgency (thermal acceleration factor $+7.5\%/^\circ\text{C}$ and rain transit delay).
   - Evaluate across multiple scenarios (normal, heatwave, monsoon, high scarcity).
   - Measure: demand satisfaction, allocated kg, average transit distance, spoilage risk mitigation score.
2. **LP Scaling Evaluation:**
   - Synthetic benchmark suite across instance sizes: $4\times 4$, $8\times 8$, $16\times 16$, $25\times 15$, $50\times 30$, $100\times 50$.
   - Measure: solve status, objective value, runtime mean and standard deviation over 10 repeats, memory footprint.
3. **Shared-Capacity Binary Model Evaluation:**
   - Create instances where recipient capacity binds (e.g., total supply exceeds total NGO capacity).
   - Solve with exact classical binary solver vs separable baseline to demonstrate the necessity of capacity constraints.
   - Formulate QUBO with slack variables for small instances ($2\times 2$, $3\times 3$) and record required qubits.

---

### Workstream 5: Bounded QAOA Investigation (Phase 5)
1. **Diagnose Low Feasible Probability:**
   - Current state: Mean feasible probability is only $8.17\%$; exact optimum probability is $1.24 \times 10^{-5}$.
   - Investigate three concrete hypotheses:
     - *H1 (Penalty Scaling):* Penalty $P=373.31$ is so large compared to linear rewards ($\approx 10\dots 31$) that the cost landscape is steep, causing COBYLA to get trapped in flat valleys.
     - *H2 (Evaluation Budget):* `maxiter=100` function evaluations is insufficient for 4 variational parameters on a rough penalty landscape.
     - *H3 (Ansatz Depth):* Reps $p=2$ has limited expressiveness for 15 qubits.
2. **Controlled Bounded Experiment:**
   - Compare baseline ($P=373.31$, $p=2$, `maxiter=100`) against:
     - Tight valid penalty ($P = \max(\text{linear}) + \epsilon$).
     - Increased evaluation budget (`maxiter=200`).
     - Reps $p=3$.
   - Record: feasible probability, exact-optimal probability, wall runtime, COBYLA convergence status.

---

## 4. Execution Schedule

1. **Step 1:** Implement Validator (`src/validator.py`) and Model B2 (Capacity-Constrained Binary) in `src/classical_solver.py` and `src/quantum_solver.py`.
2. **Step 2:** Write and pass comprehensive edge-case test suite (`tests/test_allocation_edge_cases.py`).
3. **Step 3:** Purge fake fallbacks in `src/quantum_solver.py` and fix sign/gap handling in `src/api.py`.
4. **Step 4:** Run Phase 4 practical evaluations (Weather ablation, LP scaling, Capacity-constrained binary).
5. **Step 5:** Run Phase 5 bounded QAOA investigation.
6. **Step 6:** Update frontend components (`BenchmarkChart.jsx`, `SolveScreen.jsx`, `ComparisonTable.jsx`, `MapView.jsx`).
7. **Step 7:** Compile Reviewer Response Package and final documentation.

