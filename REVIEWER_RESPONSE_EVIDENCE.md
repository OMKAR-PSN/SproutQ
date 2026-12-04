# SproutQ Research Paper Revision: Reviewer Response & Empirical Evidence Dossier

**Target Repository:** `C:\Users\Omkar\Desktop\Hack4Hummanity`  
**Evaluation Suite:** `research_revision/`  
**Date:** November 2026 (Reconciled Edition)  
**Auditor / Research Engineer:** Antigravity Research Engineering Desk  
**Submitted Manuscript Status:** Preserved untouched (`SproutQ_IEEE_Research_Paper.docx`)

---

## 1. Input, Model, and Objective Reconciliations

To eliminate discrepancies across drafts, previous logs, and fresh evaluation runs, this section documents the exact inputs, SHA-256 hashes, weather parameters, and mathematical formulations for all compared cases.

### A. 4x4 Instance: 15 Eligible Pairs vs. 16 Reported Pairs
- **Instance Files & Distinct Checksums:**
  - `data/instance_4x4.json` (Active application, API endpoints & scaling benchmark):
    - Raw On-Disk SHA-256 (CRLF): `fa1fa153061c72b819cc0f518f37a2dd9921b2fc74b95b0cc45c63c793b56edb`
    - LF-Normalized SHA-256 (UNIX): `e9fa94b3a0647586bb6b12995973125856f9b24a0bfde57b2c1cde7bf488c811`
    - Canonical-JSON SHA-256 (key-sorted): `7d2033516a46c91c8310e4fd29fc79bad4d14192754be157598b1b32b199b25f`
    - Vehicle Capacities: `[100, 250]` kg
  - `research_revision/data/original/instance_4x4.json` (Archived QAOA campaign input):
    - Raw On-Disk SHA-256 (CRLF): `2ac1d47b6510a8e6300386120c9496d6e4337625dd3d5c6c4bf02232574b7bfc`
    - LF-Normalized SHA-256 (UNIX): `88ec464b8f195999bfc6257538b3d8e54a74f3a0154c80d8315aeb34fac57a4e`
    - Canonical-JSON SHA-256 (key-sorted): `3e27fbf1a650b5f6b4f07c514e095664f78fea6ec03646396c51d1792e682e76`
    - Vehicle Capacities: `[100, 150]` kg
  - *Note on Model Provenance:* Sources and NGOs (coordinates, categories, supplies, demands) are identical across both files; vehicle capacity differences affect only continuous transport constraints and do not enter the binary QUBO or QAOA model.
- **Cartesian Product:** 4 sources x 4 NGOs = 16 possible pairs.
- **Category Compatibility Filter:**
  - Source SRC_PUN_04 provides akery products (.0\text{ kg}$).
  - NGO NGO_PUN_04 accepts only ['produce', 'dairy', 'cooked_meals', 'canned_goods'] (it does **not** accept bakery items).
  - Therefore, the pair (SRC_PUN_04, NGO_PUN_04) is strictly incompatible and excluded from the decision space.
- **Resolution:** Exactly **15 eligible pairs** exist for both 4x4 instance files. Descriptions citing '16 pairs' mistakenly reported the unconstrained 4 x 4 Cartesian product without applying the application's category compatibility rule. The actual qubit allocation in Qiskit is **15 qubits**.

### B. Binary Optimum: 100.974595 vs. 102.4978 (102.50)
The difference between the two reported binary objective values stems entirely from the **weather context applied during evaluation**:
- **Baseline Optimum (100.974595):**
  - **Weather:** `weather=None` (or nominal temperature $T=25.0^\circ\text{C}$, $\text{spoilage\_multiplier} = 1.00$, $\text{transit\_delay\_multiplier} = 1.00$).
  - **Objective Function:**
    $$c_{ij} = W_{\text{demand}} \cdot \frac{q_i}{100} + (W_{\text{urgency}} \cdot 1.00) \cdot u_i \cdot p_j - W_{\text{cost}} \cdot d_{ij} \cdot 0.1$$
  - **Linear Reward (first edge `SRC_PUN_01` $\to$ `NGO_PUN_01`):** $31.1092$
  - **Exact Optimum:** **100.974595** (reached when all 4 sources route to `NGO_PUN_01`).
- **Warm Weather Override Optimum (102.4978):**
  - **Weather Setting:** $T = 28.5^\circ\text{C}$, $\text{spoilage\_multiplier} = 1.2625$, $\text{transit\_delay\_multiplier} = 1.00$.
  - **Objective Function:** Urgency weight scaled by $1.2625$ ($W_{\text{urgency}}^{\text{eff}} = 6.3125$).
  - **Linear Reward (first edge `SRC_PUN_01` $\to$ `NGO_PUN_01`):** Increased from $31.1092$ to $31.3994$ ($+0.2902$).
  - **Exact Optimum:** Shifts upward to **102.4978** due to the higher linear rewards on the same assignment.
- **Resolution:** $100.974595$ is the exact binary optimum under nominal weather. $102.4978$ is the exact binary optimum under the $28.5^\circ\text{C}$ weather override.

### C. 25×15 Scale Shipped Mass: 1045.9 kg vs. 1820.0 kg
The difference between the $1,045.9\text{ kg}$ reported in historical preliminary logs and the $1,820.0\text{ kg}$ in fresh scaling runs arises from two distinct instance files with different demand parameters:
- **Archived Instance (`research_revision/data/original/instance_25x15.json`):**
  - **SHA-256 Hash:** `07c6f12df6c4e0ffd1faad8d2194f58b9fb4bf3efdd97576e25a78170e4928dd`
  - **Total Supply:** $3,135.9\text{ kg}$
  - **Total NGO Demand:** **$1,188.8\text{ kg}$**
  - **Compatible Edges:** 271 of 375
  - **Delivered Mass:** **$1,045.9\text{ kg}$** ($88.0\%$ of total demand satisfied; limited by 150 kg vehicle caps and category constraints).
- **Procedurally Generated Instance (`data/instance_25x15.json`):**
  - **SHA-256 Hash:** `2f7946448ba7e019ea7c4a7baceff1757a4e043b49b42bde9aad79287b8a9b6c`
  - **Total Supply:** $3,142.5\text{ kg}$
  - **Total NGO Demand:** **$1,820.0\text{ kg}$** (Storage Capacity: $3,100.0\text{ kg}$)
  - **Compatible Edges:** 266 of 375
  - **Delivered Mass:** **$1,820.0\text{ kg}$** ($100.0\%$ of total demand satisfied).
- **Resolution:** The two experiments evaluated two different instances generated with different random seeds. The archived instance had $1,188.8\text{ kg}$ demand (shipping $1,045.9\text{ kg}$), while the dynamically generated instance had $1,820.0\text{ kg}$ demand (shipping $1,820.0\text{ kg}$).

---

## 2. Corrected Claim-to-Evidence Table

| Paper Claim / Topic | Original Manuscript Claim | Corrected Empirical Finding | Evidence Source |
| :--- | :--- | :--- | :--- |
| **Qiskit Version** | Qiskit 0.45.3 | Recreated in isolated Python 3.11 with Qiskit 0.45.3, Aer 0.13.3, `qiskit-optimization` 0.6.1. | `research_revision/envs/qaoa_env` |
| **Continuous Model** | Mixed-Integer Linear Programming (MILP) | **Corrected to Linear Programming (LP):** Decision variables are continuous mass allocations ($x_{ijk} \ge 0$). | `src/classical_solver.py`, `04_validate_lp.py` |
| **Binary Optimum** | 100.97 | **Verified:** Exactly 100.974595 under nominal weather; 102.4978 under 28.5°C weather override. | `research_revision/results/raw/exact_optimum_4x4.json` |
| **QAOA Simulation Runtime** | 89.30 s / 85.12 s (historical) | Unverified in historical logs. 20-seed campaign mean is **154.35 s** (excluding Run 11 sleep outlier; full mean is 252.94 s). | `research_revision/results/raw/05a_stats_summary.json` |
| **QAOA Optimality Rate** | 100.97 (0.00% gap) reported as single run | **Verified across 20 seeds:** Reached exact optimum in **13 of 20 runs (65.0%)** via candidate extraction; 7 runs converged to sub-optima (100.05 to 100.67). | `research_revision/results/raw/05d_audit_stats.json` |
| **Statevector Extraction** | Implied most-probable bitstring sampling | **Corrected:** Existing distribution reconstruction **reruns optimization** from seeds; it is not direct evaluation of saved original final angles (not saved in full precision). Most-probable decoding yielded optimum in **0/20 runs (0%)**; MinimumEigenOptimizer cutoff (~1e-6) returned optimum in **13/20 runs (65%)**. | `research_revision/results/raw/05c_postprocess_distribution_*.json` |
| **Feasible Subspace Probability** | Not reported | **Measured:** Under default penalty ($P=373.31$), mean feasible probability is **8.17%** ($\pm 3.82\%$). Exact-optimal state probability is **$1.24 \times 10^{-5}$**. | `research_revision/results/raw/05d_audit_stats.json` |
| **Shared-Capacity in QAOA** | Assumed present in binary formulation | **Corrected:** 15-qubit QUBO only enforces source exclusivity. Capacity-constrained binary model was evaluated **strictly using the classical ILP solver**. | `src/classical_solver.py`, `06_reviewer_evaluations.py` |
| **Weather Urgency Model** | Asserted benefits without ablation | **Controlled Evaluation:** When transport friction is held fixed, urgency weight shifts leave allocations unchanged on the unconstrained 4×4 instance, but redirect flows toward perishables under binding capacity bottlenecks. | `test_tradeoff.py`, `06_reviewer_evaluations.py` |

---

## 3. Corrected Weather Analysis (Controlled Common-Metric Evaluation)

### Methodological Correction Regarding Objective Scale
In previous drafts, higher numerical objective values under heatwave conditions were cited as evidence of "improved food recovery." **This reasoning was methodologically flawed**: when the optimizer's urgency weight $W_{\text{urgency}}$ is multiplied by $\text{spoilage\_multiplier} = 2.0125$, the objective coefficients increase, which raises the mathematical objective score without necessarily altering the physical allocation or recovering more food.

To evaluate weather impacts correctly:
1. **Urgency effects** must be tested holding road transit friction fixed ($\text{transit\_delay} = 1.00$).
2. Both policies must be evaluated using **common physical metrics**: total shipped mass, unmet demand, and a defined **Urgency-Weighted Delivered Mass (UWDM)**:
   $$\text{UWDM} = \sum_{(s, n, v)} x_{s, n, v} \cdot u_s^{\text{actual}}$$
   where $u_s^{\text{actual}} = \max(0.1, 1.0 - \text{eff\_expiry}_s / 48.0)$ is computed from the physical thermal shelf-life under the evaluated climate.
3. **Rain and transit friction effects** must be evaluated separately from thermal urgency.

### Experiment 3A: Urgency Comparison with Transport Friction Held Fixed (1.00×)

| Test Scenario | Instance Conditions | Policy A (Fixed Urgency: $W=5.0$) | Policy B (Weather-Aware: $W=5.0 \times S_m$) | Allocation Changed? | Physical Observation |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Unconstrained Supply (`instance_4x4.json`)** | Total supply: 535 kg<br>Total demand: 570 kg<br>(Specific Unconstrained Case) | Shipped: **535.0 kg**<br>Unmet: 35.0 kg<br>UWDM: **459.8** | Shipped: **535.0 kg**<br>Unmet: 35.0 kg<br>UWDM: **459.8** | **No (0.0 kg shift)** | On this specific 4×4 instance, network capacity accommodates all source supplies across viable edges without inter-recipient competition, so all available food is dispatched identically under both policies. This invariance reflects the specific instance geometry, rather than a general principle that supply being below demand prevents urgency from changing routing. |
| **Bottlenecked Capacity (Constructed Prioritization Example)** | Perishable Cooked Meals (100 kg, 18h expiry, 30.58 km)<br>Shelf-Stable Canned Goods (100 kg, 720h expiry, 0.69 km)<br>NGO Capacity: 100 kg | Shipped: **100.0 kg**<br>Cooked meals: **0.0 kg**<br>Canned goods: **100.0 kg**<br>Distance: **0.69 km**<br>UWDM: **10.0** | Shipped: **100.0 kg**<br>Cooked meals: **100.0 kg**<br>Canned goods: **0.0 kg**<br>Distance: **30.58 km**<br>UWDM: **81.3665** | **Yes (100.0 kg shift)** | **Constructed prioritization example (not measured food-waste reduction):** Under heatwave multiplier $S_m = 2.0125$, Policy A routes closer canned goods (0.69 km) to minimize transit cost. Policy B shifts all 100 kg to cooked meals (increasing distance from 0.69 to 30.58 km), increasing UWDM from **10.0 to 81.3665 (+71.3665 units)**. |

### Experiment 3B: Road Transit Friction Evaluated Separately (Urgency Held Fixed)
Holding thermal spoilage constant ($S_m = 1.00$), rainstorm friction was evaluated on `instance_4x4.json`:
- **Dry Conditions (0 mm rain, 1.00× friction):** Total shipped = 535.0 kg, Average weighted distance = **9.75 km**.
- **Rainstorm Conditions (45 mm rain, 1.54× friction):** Total shipped = 535.0 kg, Average weighted distance = **9.56 km** (a reduction of **0.19 km per shipment**).
- **Physical Observation:** Increased per-kilometer transport friction induces the model to favor closer NGO recipients where feasible, reducing total vehicle exposure distance.

---

## 4. Classical LP Scaling Observations

The continuous LP relaxation was benchmarked on instances from 4x4 to 100x50 (10 repeated solves each using classical_solver.solve, monotonic timer 	ime.perf_counter()). Rather than reporting raw Cartesian products ( \times M$), decision variable counts reflect actual category-compatible variables modeled in the LP (compatible_variables_count). Every repetition recorded its actual solver status (pulp.LpStatus[prob.status], never hardcoded), objective value, runtime, and instance SHA-256 hashes.

To prevent hash ambiguity across different operating systems and serializations, **raw on-disk SHA-256** (CRLF on Windows: `fa1fa153061c...`), **LF-normalized SHA-256** (`e9fa94b3a064...`), and **canonical-JSON SHA-256** (`7d2033516a46...`) are explicitly distinguished. The 4×4 scaling case is frozen directly to `data/instance_4x4.json`.

| Instance Scale | Cartesian Pairs ( \times M$) | Compatible LP Variables | Mean Runtime | Runtime Std Dev | Median Runtime | Status Distribution (10 Reps) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **4 x 4 (Frozen)** | 16 | **15** | 121.50 ms | 85.13 ms | 109.87 ms | Optimal: 10/10 (100%) |
| **8 x 8** | 64 | **54** | 183.21 ms | 96.71 ms | 195.23 ms | Optimal: 10/10 (100%) |
| **16 x 16** | 256 | **202** | 236.65 ms | 87.71 ms | 223.73 ms | Optimal: 10/10 (100%) |
| **25 x 15** | 375 | **285** | 225.68 ms | 87.00 ms | 214.80 ms | Optimal: 10/10 (100%) |
| **50 x 30** | 1,500 | **1,103** | 603.88 ms | 323.44 ms | 523.23 ms | Optimal: 10/10 (100%) |
| **100 x 50** | 5,000 | **3,471** | 1,048.18 ms | 433.99 ms | 859.42 ms | Optimal: 10/10 (100%) |

**Bounded Observation:** Within the evaluated range (15 to 3,471 compatible decision variables), CBC solved the continuous relaxation with mean runtimes ranging from **121.50 ms to 1.05 s** across 10/10 optimal solves.

---

## 5. Mathematical Proof of Quadratic Penalty Double-Counting & Polynomial Verification

An independent polynomial audit was conducted across all 2^15 = 32,768 bitstrings (
esearch_revision/scripts/08_check_qubo_polynomial.py) comparing direct polynomial evaluation, Qiskit objective evaluation, and matrix representations:

E_{\\text{poly}}(x) = \\sum_i c_i x_i - P \\sum_{s} \\sum_{a < b} x_{sa} x_{sb}

### Empirical Verification Results:
1. **Direct Polynomial vs Qiskit vs Ising:**
   For all 32,768 states, the direct polynomial evaluation matches Qiskit qp.objective.evaluate(x) and the Ising Hamiltonian expectation value -(<x|H|x> + offset) exactly within floating-point tolerance (< 1e-12).
2. **Quadratic Penalty Matrix Double-Counting Identified:**
   - In previous scripts, Q_mat[ia, ib] += coef AND Q_mat[ib, ia] += coef both assigned the full penalty coef = -P to off-diagonal matrix entries.
   - For an upper-triangular matrix Q_tri or a properly scaled symmetric matrix Q_sym[ia, ib] = Q_sym[ib, ia] = -P / 2.0, x^T Q x = -P \\sum_{a < b} x_{sa} x_{sb}.
   - For the unscaled symmetric matrix Q_buggy, x^T Q_buggy x = -2P \\sum_{a < b} x_{sa} x_{sb}, doubling the penalty.
3. **Exact Mathematical Breakdown Across All 32,768 States:**
   - **500 Feasible States** (at most 1 NGO per source): x_{sa} x_{sb} = 0, so Q_buggy and Q_sym are mathematically identical (Max Diff = 0.00). The exact optimum (100.974595) was entirely unaffected.
   - **32,268 Infeasible States** (at least one source assigned to >= 2 NGOs): Q_buggy penalized states by exactly P * \\sum_s \\binom{k_s}{2} more than the true polynomial, with a max discrepancy of 7,839.52 objective points (3.64e-12 difference from theoretical formula).
4. **Distinction Between Solution Quality and Measurement Probability:**
   - QAOA statevector simulation produces a continuous quantum amplitude distribution.
   - The mean measurement probability of the exact ground state |opt> is 1.24e-5 (0.00124%).
   - Most-probable bitstring decoding (k=1 mode) succeeded in **0/20 runs (0%)**.
   - Classical candidate filtering in MinimumEigenOptimizer (sampling cutoff ~1e-6 and objective evaluation) recovered the exact optimum in **13/20 runs (65%)**. Feasible subspace probability was 8.17% +/- 3.82%.

---

## 6. Capacity-Constrained Binary Allocation: Evaluation Scope
The baseline binary QUBO formulation enforces source exclusivity ($\sum_j x_{ij} \le 1$) but omits aggregate recipient storage capacity constraints ($\sum_i q_i x_{ij} \le C_j$).

### Clarification of Implementation & Tested Scope
- **What Was Evaluated:** The **Capacity-Constrained Binary Model** was evaluated **strictly using the classical branch-and-cut integer linear program** (`classical_solver.solve_binary_capacity_constrained` with binary decision variables in PuLP/CBC).
- **What Was NOT Evaluated:** Capacity-constrained QUBO / QAOA was **not evaluated on quantum simulators or hardware**. Mapping inequality storage constraints into a QUBO via binary slack variables would add approximately 32 slack qubits for a 4×4 problem (totaling ~47 qubits), which exceeds the 20-qubit limit of classical statevector simulation.
- **Classical Operational Findings:**
  - **4×4 Instance:** The unconstrained baseline allocates all 4 sources ($535\text{ kg}$) to `NGO_PUN_01` (capacity $220\text{ kg}$), creating a **$315.0\text{ kg}$ storage violation**. The classical capacity-constrained model reroutes allocations to achieve **0.0 kg overload** with an objective value of $101.20$ (a difference of $1.30$ points, or $1.27\%$, from the unconstrained optimum of $102.50$).
  - **6×4 Instance:** Unconstrained baseline overloads storage by $555.0\text{ kg}$; capacity-constrained solver routes with **0.0 kg overload** ($130.00$ objective).
  - **8×6 Instance:** Unconstrained baseline overloads storage by $705.0\text{ kg}$; capacity-constrained solver routes with **0.0 kg overload** ($178.37$ objective).

---

## 6. Exploratory QAOA Feasibility Investigation

The seven QAOA runs executed in `research_revision/scripts/07_qaoa_bounded_investigation.py` are **exploratory pilot evaluations** intended to observe the sensitivity of statevector amplitudes to penalty magnitude, evaluation budgets, and circuit depth.

> [!NOTE]
> Each comparison below is paired strictly against the matching configuration on the **same random seed**. Runs are not compared against the 20-run campaign average because seed-to-seed variance in the baseline is large (e.g., Seed 42 baseline feasible probability is $2.08\%$, whereas Seed 101 baseline is $23.47\%$).

### Exploratory Parameter and Output Matrix

| Run ID | Configuration Description | Seed | Penalty $P$ | Reps ($p$) | COBYLA Budget | Evaluations Used | Wall Time | Feasible Subspace Prob | Exact Optimum State Prob | Most-Probable Bitstring | Extracted Opt Hit |
| :---: | :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **R1** | Baseline (Seed 42) | 42 | 373.31 | 2 | 100 | 58 | 282.8 s | 2.08% | $1.80 \times 10^{-6}$ | Infeasible (128.4) | **YES (100.97)** |
| **R2** | Tight Penalty (Seed 42) | 42 | 46.66 | 2 | 100 | 100 | 393.6 s | 1.11% | $3.79 \times 10^{-6}$ | Infeasible (159.4) | **YES (100.97)** |
| **R3** | Budget Scaling (Seed 42) | 42 | 373.31 | 2 | 200 | 58 | 174.7 s | 2.08% | $1.80 \times 10^{-6}$ | Infeasible (128.4) | **YES (100.97)** |
| **R4** | Tight Penalty + Budget | 42 | 46.66 | 2 | 200 | 200 | 546.7 s | 1.14% | $4.15 \times 10^{-6}$ | Infeasible (132.5) | **YES (100.97)** |
| **R5** | Depth Scaling ($p=3$) | 42 | 46.66 | 3 | 100 | 100 | 280.6 s | **6.15%** | **$6.30 \times 10^{-4}$** | Infeasible (144.7) | **YES (100.97)** |
| **R6** | Baseline Cross-Check | 101 | 373.31 | 2 | 100 | 53 | 160.4 s | 23.47% | $1.77 \times 10^{-5}$ | Feasible (57.0) | **YES (100.97)** |
| **R7** | Tight Cross-Check | 101 | 46.66 | 2 | 100 | 100 | 279.0 s | 10.18% | $3.17 \times 10^{-5}$ | Infeasible (133.7) | **YES (100.97)** |

*Raw data archived at:* `research_revision/results/raw/qaoa_investigation.json`.

### Controlled Paired Observations:
1. **Depth Comparison at $P=46.66$ (R5 vs. R2, Seed 42):**
   Holding penalty fixed at $P=46.66$ and budget at 100, increasing depth from $p=2$ to $p=3$ increased the exact-optimal state probability from $3.79 \times 10^{-6}$ to **$6.30 \times 10^{-4}$** (a 166-fold factor on this seed) and increased feasible probability from $1.11\%$ to **$6.15\%$**.
2. **Evaluation Budget Comparison at $P=373.31$ (R3 vs. R1, Seed 42):**
   Increasing `maxiter` from 100 to 200 had no effect under $P=373.31$; COBYLA satisfied its stopping criteria and halted at evaluation 58 in both cases.
3. **Evaluation Budget Comparison at $P=46.66$ (R4 vs. R2, Seed 42):**
   Under $P=46.66$, COBYLA utilized all 100 evaluations in R2 and all 200 evaluations in R4, with exact-optimal probability shifting from $3.79 \times 10^{-6}$ to $4.15 \times 10^{-6}$.
4. **Decoding Observations Across All 7 Runs:**
   In all 7 runs, `MinimumEigenOptimizer` objective-based filtering extracted the global exact optimum ($100.9746$). Most-probable bitstring sampling returned infeasible states in 6 of 7 runs, and in R6 returned a feasible state with lower utility ($57.04$ vs $100.97$).

---

## 7. Frontend-to-Backend Flow Verification & Root Cause of Sandbox API Hangs

### Investigation of API Hangs in Sandbox Mode
During terminal testing, invoking `asyncio.run()` or FastAPI `TestClient` commands inside standard sandboxed commands hung indefinitely.

**Root-Cause Diagnosis:**
- In Python 3.8+ on Windows, `asyncio` defaults to `ProactorEventLoop`.
- When initializing an IOCP loop or self-pipe wakeup mechanism, `ProactorEventLoop` calls `socket.socketpair()` or binds an internal loopback socket (`127.0.0.1`).
- The execution sandbox restricts socket binding and network loopbacks. Instead of raising an immediate socket exception, Windows loopback connection calls block, waiting for loopback handshake completion.
- When tested directly via `test_socketpair.py`, `socket.socketpair()` blocks inside the sandbox.
- When running outside the sandbox (or in normal deployment via `uvicorn`), loopback binds normally.

### End-to-End Functional Verification (In-Process)
To verify API business logic independently of loopback socket blocking, [test_backend_sync.py](file:///c:/Users/Omkar/Desktop/Hack4Hummanity/test_backend_sync.py) executed all routing and solver handlers:
1. **Continuous LP Route:** Successfully solved `instance_4x4.json`, returned `status: Optimal`, `obj: 11288.21`, with validator confirmation (`is_valid: True`).
2. **Capacity-Constrained Binary Route:** Solved integer program, returned `status: Optimal`, `obj: 99.6719`, with validator confirmation (`is_valid: True`).
3. **Baseline Binary Route:** Returned `status: Optimal`, `obj: 100.9746`.
4. **Unavailable Qiskit Handling:** When invoked in standard Python (where Qiskit is absent), returned `status: UNAVAILABLE_NO_QISKIT`, `is_qaoa: False`, and an informative error directing users to `research_revision/envs/qaoa_env`.
5. **Comparison Endpoint:** Correctly aggregated classical LP, capacity-constrained binary, and exact binary ground truth.
6. **Benchmark Data Retrieval:** Successfully loaded the 20-seed empirical audit file (`05d_audit_stats.json`).
7. **Validator Edge-Case Rejection:** Confirmed automatic rejection of negative quantities and expired donations ($\text{expiry} \le 0\text{h}$).
8. **Explicit Status of HTTP Integration:** Because loopback socket networking is restricted inside the execution sandbox (`socket.socketpair()` blocks), live HTTP requests cannot bind loopback ports in this environment. While backend solver logic, routing handlers, and validation have been verified in-process, end-to-end HTTP solver/frontend integration remains explicitly unverified.

---

## 8. Specific Recommendations for Manuscript Revision

*(The manuscript `SproutQ_IEEE_Research_Paper.docx` is preserved untouched. The following specific edits are recommended for the camera-ready version):*

1. **Terminology Corrections:**
   - Change "Mixed-Integer Linear Programming (MILP)" to **"Linear Programming (LP)"** when referring to the continuous flow formulation ($x_{ijk} \ge 0$).
   - Explicitly define the binary combinatorial model as a **whole-batch source-to-NGO matching formulation**.
2. **Honest Reporting of Decoding Mechanics:**
   - State in Section IV-B that the 100.97 objective was recovered via **objective-based candidate postprocessing** ($\text{cutoff} = 10^{-6}$) rather than single-shot most-probable bitstring sampling.
   - Report the 20-seed campaign metrics: **65.0% optimum hit rate**, **$154.35\text{ s}$ mean simulated runtime**, **$8.17\%$ mean feasible subspace probability**, and **$1.24 \times 10^{-5}$ optimal state probability**.
3. **Incorporate Weather Ablation & LP Scaling Evidence:**
   - Incorporate the controlled ablation table from Section 3 showing that weather-aware urgency changes allocations during bottlenecked competition (re-prioritizing $100\text{ kg}$ of perishable cooked meals over shelf-stable canned goods under heatwave conditions in the constructed bottleneck scenario), while rain friction reduces transport distance ($-0.19\text{ km}$).
   - Add the scaling benchmark showing CBC solve times from $121.50\text{ ms}$ (15 compatible variables) to $1.05\text{ s}$ (3,471 compatible variables).
4. **Distinguish Capacity-Constrained Binary from Separable QUBO:**
   - Note that the 15-qubit QUBO formulation enforces source exclusivity without shared recipient capacity constraints.
   - Present the **Capacity-Constrained Binary Model** ($101.20$ score vs $102.50$ baseline), noting that recipient storage limits can be enforced with a $1.27\%$ penalty cost in classical integer programming.
5. **Report Depth Scaling as Exploratory Pilot:**
   - Mention the exploratory finding on Seed 42 where increasing depth to $p=3$ concentrated optimal state probability from $3.79 \times 10^{-6}$ to $6.30 \times 10^{-4}$, identifying circuit depth scaling as an avenue for future QPU studies.
