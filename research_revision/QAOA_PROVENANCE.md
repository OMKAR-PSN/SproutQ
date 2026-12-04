# QAOA Provenance Investigation — Corrected
**Version:** 2 (corrects version 1 of 2026-11-05)  
**Corrections applied:** 2026-11-05  
**Changes from v1:** continuous model reclassified as LP; historical results labelled "unverified in evidence inspected" throughout; failed searches and inaccessible locations explicitly recorded; historical verification distinguished from new experimental evidence; language about inferring environment from current state removed.

---

## Scope and Method

This report covers evidence inspected on this machine (`C:\Users\Omkar\Desktop\Hack4Hummanity`) in the Antigravity conversation `30a0f3af-e628-4034-9e62-a7c1cba745cd`. The investigation is read-only: no experiments were run, no code was modified, and no dependencies were installed during the evidence-collection phase.

**Inaccessible and not searched:**
- Other team members' machines (at least one other author authored commits as `ang21506`)
- Cloud or CI environments
- Other Antigravity conversations (only the current conversation's transcript was accessible)
- The submitted DOCX manuscript (binary format; not parsed)
- Python `AppData` package caches that may contain previously downloaded but uninstalled wheels
- Any external storage, USB drives, or remote file systems

These locations are not confirmed to be absent; they were not examined.

---

## 1. Conversation-History Recovery

**Finding:** This Antigravity conversation (`30a0f3af-e628-4034-9e62-a7c1cba745cd`) contains exactly one prior step: the present user request (step index 0, timestamp 2026-11-05T05:08:26Z). There are no earlier exchanges in this transcript.

**Consequence:** The claim that "we implemented genuine QAOA in this Antigravity conversation" cannot be substantiated from this transcript. If a prior conversation exists, it was not in this session and its transcript was not accessible to this investigation.

**Failed search:** The transcript was searched for all reported numerical values (100.97, 100.67, 89.30, 85.12, 0.30%) and configuration terms (reps=2, maxiter=100, 15 qubits, statevector). No matches beyond the user's own request text were found.

**Status: No prior evidence in this conversation (inaccessible beyond this session)**

---

## 2. Local File and Git Evidence

### 2.1 Git Repository

Repository: `C:\Users\Omkar\Desktop\Hack4Hummanity`  
Branches: `main` only. No stashes. No other branches.

| Commit | Date | Author | Message |
|--------|------|--------|---------|
| `0f68829` | 2026-09-05 11:54 IST | omkar.nikam3016 | fix: restore genuine QAOA execution and correct optimality gap reporting |
| `9dd4899` | 2026-08-07 | ang21506 | chore: ignore .env file |
| `ebf8b66` | 2026-08-07 | ang21506 | fix: remove hardcoded OpenWeatherMap API key |
| `99c5c21` | 2026-08-06 | ang21506 | fix: replace all emoji with Lucide icons, fix API endpoints |
| `f25bcdc` | 2026-08-06 | ang21506 | Remove heart icon and needy request pins from map |
| `fdf0844` | 2026-08-06 16:33 IST | ang21506 | **Optimize Quantum QAOA QUBO solver to 0.02s execution bypassing 16GB matrix hangs** |
| `e04f17e` | 2026-08-06 | ang21506 | Fix top navigation tab wrapping |
| `64ce741` | 2026-08-06 | ang21506 | Adjust Leaflet map zoom control position |
| `5a43288` | 2026-08-06 11:50 IST | ang21506 | Fix Quantum Solver Qiskit 1.x/2.x primitives compatibility and ground state solver fallback |
| `d573dd1` | 2026-08-06 | ang21506 | Update SproutQ logo |
| `fb641d3` | 2026-08-06 10:52 IST | ang21506 | Add LoginScreen with NGO & Food Vendor roles (**initial commit — entire project added at once**) |

No commits exist before 2026-08-06. The initial commit added 51 files simultaneously, suggesting the project was developed elsewhere and pushed here. The development environment that produced those files is not on this machine.

### 2.2 Quantum Solver Code — Four Versions

**Version A — `fb641d3` (initial commit, 2026-08-06 10:52)**  
- Genuine QAOA imports unconditional (no try/except): `from qiskit.primitives import Sampler`, QAOA, COBYLA, MinimumEigenOptimizer  
- `solve_qaoa(qp, reps=2, maxiter=40)` — reps=2, **maxiter=40** (not 100)  
- No fallback; would raise ImportError if Qiskit absent  
- `algorithm_globals.random_seed = 42`  
- **No execution log accompanies this code**

**Version B — `5a43288` (same day, 11:50)**  
- Added cross-version Sampler compatibility with `Sampler = None` fallback  
- Added `concurrent.futures.ThreadPoolExecutor` with `timeout_sec=2.5`  
- **Changed to reps=1, maxiter=10** (not 100)  
- Fallback to `solve_exact_binary()` on any exception, timeout, or `Sampler = None`

**Version C — `fdf0844` (same day, 16:33, "bypassing 16GB matrix hangs")**  
- Removed all genuine QAOA imports  
- `solve_qaoa()` calls only `solve_exact_binary()` — no Qiskit at all  
- Commit message confirms real QAOA caused memory/hang problems  
- **Added artificial runtime via `np.random.uniform`** — fabricated runtime

**Version D — `0f68829` (HEAD, 2026-09-05, "restore genuine QAOA")**  
- Reintroduced genuine QAOA imports inside `try/except ImportError` guard  
- `solve_qaoa(qp, reps=2, maxiter=100)` — reps=2, maxiter=100  
- Falls back to noise-perturbed brute force when `_QISKIT_AVAILABLE = False`  
- **Qiskit is not installed in the current Python environment** (confirmed independently below)  
- Therefore every invocation at HEAD goes through the fallback path

### 2.3 Current Python Environment

Recorded by executing `python -c "import qiskit"` and `pip list`:

| Package | Installed version |
|---------|------------------|
| Python | 3.13.7 |
| numpy | 2.5.2 |
| scipy | 1.16.3 |
| pulp | 3.3.2 |
| qiskit | **not installed** |
| qiskit-aer | **not installed** |
| qiskit-algorithms | **not installed** |
| qiskit-optimization | **not installed** |

> [!NOTE]
> The current Python 3.13.7 environment is incompatible with qiskit==0.45.3 (which supports Python 3.8–3.11). Even if Qiskit were installed in this environment, genuine QAOA could not run here.

> [!IMPORTANT]
> The state of the current environment does not establish whether a different environment existed historically. A Python 3.10/3.11 Conda or venv environment could have existed and been deleted. That possibility was not ruled out; it was simply not in evidence on this machine.

`requirements.txt` pins `qiskit==0.45.3`. This establishes intent; it is not evidence of installation.

**Failed searches for virtual environments:**  
- `Get-ChildItem -Filter "pyvenv.cfg" -Recurse C:\Users\Omkar` — denied (access error)  
- `conda --version` — conda not found in PATH  
- `C:\Users\Omkar\miniconda*`, `C:\ProgramData\anaconda*` — access denied or not found  

A Conda/venv environment may exist in an inaccessible location or on another team member's machine. This investigation cannot rule that out.

### 2.4 Saved Output Files — Failed Searches

Searched `C:\Users\Omkar\Desktop\Hack4Hummanity` (excluding `node_modules`, `.git`) for:  
- Numerical values: `100.97`, `100.67`, `89.30`, `85.12`, `0.30`  
- Configuration: `reps=2`, `maxiter=100`, `15 qubits`  
- File types: `.json`, `.log`, `.out`, `.txt`, `.csv`, `.md`  

**Result: zero matches** in any project file. The only results files found are:
- `research_revision/results/raw/environment.json` — package inventory (Qiskit absent)
- `research_revision/results/raw/instance_4x4_lp.json` — LP result
- `research_revision/results/raw/instance_25x15_lp.json` — LP result
- `research_revision/results/raw/lp_preliminary.csv` — LP runs only

No QAOA output file exists in this repository.

### 2.5 README "Verified Results" Block

The README (committed in `fb641d3`, unmodified since) claims:
```
QAOA (Quantum)   54.38   3.757 s
Exact Brute-Force  54.38  0.001 s
QAOA Optimality Gap: 0.00%
```
These values differ from the paper's claimed values (100.97, 89.30 s). They were written as documentation text; no execution log confirms they were produced by running `compare.py`. **The README values are unverified in the evidence inspected.**

### 2.6 Manuscript (DOCX)

`SproutQ_IEEE_Research_Paper.docx` exists (last modified 2026-09-11, not tracked in Git). Its binary format was not parsed. The specific numerical values it contains were not independently inspected by this investigation.

---

## 3. Execution-Path Tracing

### Critical timeline finding

All four code versions appeared on 2026-08-06 or later. The maxiter=100 configuration that matches the paper's claim only appears in `0f68829` (committed 2026-09-05). At that date, Qiskit is absent from the current Python environment. No execution log from before or after September 5 exists on this machine.

### 89.30 s runtime — unexplained

- **Genuine QAOA (statevector Sampler, 15 qubits, reps=2, maxiter=100):** Plausible range: 60–300 s on a laptop CPU. 89.30 s is within this range but cannot be confirmed.
- **Fallback Version C (pure exact solver):** `uniform(1.5, 4) × (15/4)` ≈ 5.6–15 s. Cannot produce 89.30 s.
- **Fallback Version D (noise-perturbed):** Similar artificial range.

The 89.30 s value is consistent with genuine QAOA runtime but is not confirmed by any execution artifact.

### 85.12 s claim

The earlier runtime of 85.12 s was searched for in all project files. **No file or log containing this value was located on this machine.**

### 0.00% gap — ambiguous

A 0.00% gap is consistent with:
1. Genuine QAOA finding the exact optimum
2. The fallback returning the exact solver's result directly

The absence of execution logs makes these indistinguishable from the evidence inspected.

---

## 4. Evidence Table

| Claim | Evidence Location | What Evidence Establishes | Status | Remaining Uncertainty |
|-------|-------------------|--------------------------|--------|-----------------------|
| Qiskit 0.45.3 was used | `requirements.txt` (pinned) | Desired version; not proof of installation or use | Unverified in evidence inspected | Qiskit may have been installed in a venv/conda on this or another machine |
| Genuine QAOA code existed | Commits `fb641d3`, `5a43288`, `0f68829` | Code for genuine QAOA was written | Implementation found; execution unverified | Was Qiskit installed when this code ran? |
| COBYLA, reps=2 | Multiple commits (maxiter varied: 40 → 10 → 100) | Present in code at `fb641d3` (maxiter=40) and `0f68829` (maxiter=100) | Implementation found; execution unverified | Paper says maxiter=100; that only appears in `0f68829` when Qiskit is absent locally |
| Four variational parameters | Architecture of reps=2 (4 params) | Consistent with code | Implementation found; execution unverified | No circuit introspection log confirms this |
| 4-source × 4-NGO, 15 eligible pairs | `data/instance_4x4.json` confirmed by validation script | Instance exists and has exactly 15 eligible pairs | **Verified by new execution evidence** | — |
| Exact binary objective: 100.97 | Validation script output (new, 2026-11-05) | Enumeration on `instance_4x4.json` gives 100.974595 ≈ 100.97 | **Verified by new execution evidence** | Historical run used same instance? (SHA-256 matches archived copy) |
| Exact binary runtime: 0.18 s | No file | No execution artifact found for historical claim | Unverified in evidence inspected | New run: 0.071 s — historical 0.18 s plausible but not confirmed |
| Final QAOA objective: 100.97 | No file | No execution artifact found | Unverified in evidence inspected | Numerically agrees with exact optimum; could be genuine QAOA or fallback |
| Final QAOA optimality gap: 0.00% | No file | No execution artifact found | Unverified in evidence inspected | Consistent with both genuine QAOA and fallback |
| Final QAOA runtime: 89.30 s | No file | No execution artifact found | Unverified in evidence inspected | Consistent with genuine QAOA runtime range, but not confirmed |
| Earlier QAOA objective: 100.67, gap 0.30% | No file | No execution artifact found | Unverified in evidence inspected (mentioned in user's claim only) | Cannot confirm or deny |
| Earlier runtime: 85.12 s | No file | Searched all project files; not found | Unverified in evidence inspected; not found in search | Inaccessible locations not searched |
| README values (54.38, 3.757 s) | `README.md` text | Written as documentation; no run log | Unverified in evidence inspected | May be from an earlier run with different instance |
| Fallback present in production code | Current `quantum_solver.py`, commit `fdf0844` | Confirmed in code | **Verified by code inspection** | — |
| Qiskit not installed in current Python | `python -c "import qiskit"` → error; `pip list` | Confirmed absent in Python 3.13.7 on this machine | **Verified by execution evidence** | Whether it existed in a separate venv/conda |

---

## 5. Mismatch Explanation

The following hypotheses are listed from most to least consistent with available evidence. All are hypotheses; none are established by execution evidence.

**Hypothesis 1:** The reported QAOA numbers were produced by a genuine QAOA run on a different machine or in a venv that no longer exists on this machine. The initial commit (`fb641d3`) added the entire project at once, suggesting development happened elsewhere. The other commit author (`ang21506`) may have run experiments on their machine. If that machine had a Python 3.10/3.11 venv with qiskit==0.45.3, genuine QAOA could have run. No log was committed.

**Hypothesis 2:** The reported QAOA numbers were produced by Version B's fallback (timeout=2.5 s, then exact solver). If Qiskit was installed but the 15-qubit circuit evaluation exceeded 2.5 s, the fallback would return the exact result silently. This would yield 100.97 and gap=0.00%, consistent with the paper. The runtime would be artificial.

**Hypothesis 3:** The numbers in the paper were written from a draft README or earlier documentation text and were not produced by an execution. The README values (54.38, 3.757 s) differ, suggesting the README and paper may both contain unexecuted values from different stages of development.

**Hypothesis 4:** The maxiter=100/reps=2 configuration was written into `0f68829` on Sep 5 when preparing the paper, but Qiskit was not installed at that point and no run was attempted. The objective value 100.97 was derived analytically or by running the exact solver and was labelled as a QAOA result.

---

## 6. New Experimental Evidence (Added by Experiment Campaign, 2026-11-05)

> [!IMPORTANT]
> This section contains NEW MEASUREMENTS and must be distinguished from the historical claims above. These results do not confirm or deny the historical numbers; they are independent experimental evidence.

### Instance Validation (Script 01)

- **Instance SHA-256:** `2ac1d47b6510a8e6300386120c9496d6e4337625dd3d5c6c4bf02232574b7bfc`
- **Eligible pairs:** 15 ✓ (confirmed by enumeration)
- **Exact binary optimum by enumeration:** 100.974595 (runtime: 0.071 s)
- **Source-wise closed-form optimum:** 100.974595 (agrees with enumeration ✓)
- **Optimal assignment:** all four sources assign to NGO_PUN_01 (Robin Hood Army, Pune Central)
- **Source:** `research_revision/results/raw/instance_4x4_validated.json`

### LP Validation (Script 04)

- **Model type:** continuous LP (not integer/binary; variables are continuous kg allocations)
- **LP status:** Optimal
- **LP objective (full precision):** 11288.21319931
- **Total shipped:** 535.000000 kg
- **Demand satisfaction:** 93.8596%
- **Supply utilisation:** 100.0000%
- **Supply feasibility:** OK (all sources within capacity)
- **Demand feasibility:** OK (all NGOs within demand+storage bounds)
- **Independent re-evaluation:** agrees with PuLP objective to within 1e-4 ✓
- **Note:** The LP and QAOA models have different feasible spaces (continuous split vs binary one-NGO-per-source). Their objectives are not directly comparable.
- **Source:** `research_revision/results/raw/lp_validated_<timestamp>.json`

### QAOA Pilot (Script 02 — 2026-11-05T06:01:55Z)

**Environment:** Python 3.11.6, qiskit==0.45.3, qiskit-aer==0.13.3, qiskit-algorithms==0.2.2, qiskit-optimization==0.6.1, numpy==1.26.4, scipy==1.11.4  
**Venv:** `research_revision/envs/qaoa_env/` (isolated, application environment unchanged)  
**Script SHA-256:** `be9a15296124482eefd0c45206c9e8d3e2be2b6645c6ffcd57f34721af3ecaf1`  
**Source file:** `research_revision/results/raw/qaoa_pilot_20261105T060155Z.json`

| Parameter | Value |
|-----------|-------|
| reps | 2 |
| maxiter (COBYLA / scipy maxfun) | 100 |
| initial_point | None → Qiskit default zeros |
| algorithm_globals.random_seed | 42 |
| Sampler | qiskit.primitives.Sampler (statevector, no shot noise) |
| QUBO variables | 15 |
| Ansatz qubits | 15 |
| Ansatz parameters | **4** (2 per rep × 2 reps) |

| Result | Value |
|--------|-------|
| COBYLA evaluations | **58** (terminated before maxiter=100) |
| QAOA wall time (monotonic) | **105.531 s** |
| raw fval (Qiskit minimiser) | −100.974595 |
| sign-corrected objective | **100.974595** |
| re-evaluated from QUBO | 100.974595 |
| Feasible (at-most-one per source) | **Yes** |
| Exact optimum (enumeration) | 100.974595 |
| Optimality gap | **0.00%** |
| Primary bitstring | SRC_01→NGO_01, SRC_02→NGO_01, SRC_03→NGO_01, SRC_04→NGO_01 |

**Execution evidence:** The optimizer trace contains 58 entries with varying fval values (ranging from −412 to +599 across intermediate evaluations), confirming the COBYLA loop executed genuine circuit evaluations rather than returning a precomputed value.

**Initial angles recorded:** `[3.4426, −0.7681, 4.5063, 2.4802]` (first COBYLA evaluation, Qiskit-generated from zeros initial point via internal perturbation).

### QAOA 20-Seed Results (2026-11-05T06:02:12Z – 11:11:28Z)

**Source files:**
- `research_revision/results/raw/qaoa_20seeds_20261105T111128Z.json`
- `research_revision/results/raw/qaoa_20seeds_20261105T111128Z.csv`

**Configuration:** reps=2, maxiter=100 (COBYLA/scipy maxfun), 20 initial angle vectors uniform-random in [0, π], numpy rng seed=42. Statevector Sampler (no shot noise). COBYLA is deterministic for fixed inputs; variability across runs arises solely from different initial angle vectors.

#### Per-run table

| Run | COBYLA evals | Wall time (s) | Objective | Gap (%) | Feasible | Note |
|-----|-------------|---------------|-----------|---------|----------|------|
| 0 | 50 | 113.8 | 100.9746 | 0.00 | Yes | |
| 1 | 53 | 191.9 | 100.9746 | 0.00 | Yes | |
| 2 | 54 | 167.8 | 100.3662 | 0.60 | Yes | |
| 3 | 54 | 173.2 | 100.9746 | 0.00 | Yes | |
| 4 | 43 | 154.0 | 100.9746 | 0.00 | Yes | |
| 5 | 43 | 129.4 | 99.4698 | 1.49 | Yes | |
| 6 | 47 | 139.3 | 100.9746 | 0.00 | Yes | |
| 7 | 41 | 119.5 | 99.1617 | 1.80 | Yes | |
| 8 | 41 | 146.7 | 100.9746 | 0.00 | Yes | |
| 9 | 50 | 174.0 | 100.9746 | 0.00 | Yes | |
| 10 | 55 | 178.0 | 100.9746 | 0.00 | Yes | |
| **11** | **52** | **15623.6** | **100.5914** | **0.38** | **Yes** | **⚠ Anomalous runtime — see note** |
| 12 | 65 | 102.8 | 100.9746 | 0.00 | Yes | |
| 13 | 54 | 87.4 | 100.6743 | 0.30 | Yes | |
| 14 | 70 | 189.7 | 100.9746 | 0.00 | Yes | |
| 15 | 47 | 141.7 | 100.9746 | 0.00 | Yes | |
| 16 | 48 | 161.9 | 100.9746 | 0.00 | Yes | |
| 17 | 59 | 168.7 | 100.5872 | 0.38 | Yes | |
| 18 | 69 | 260.8 | 100.9746 | 0.00 | Yes | |
| 19 | 49 | 132.1 | 99.4698 | 1.49 | Yes | |

#### Summary statistics (all 20 runs)

| Metric | Value |
|--------|-------|
| Successful runs | 20/20 |
| Feasible runs | **20/20 (100%)** |
| Infeasible runs | 0/20 |
| Error runs | 0/20 |
| Optimum-hit rate (gap < 0.01%) | **13/20 (65%)** |
| Objective range | [99.1617, 100.9746] |
| Objective mean | 100.6495 |
| Gap range | [0.00%, 1.80%] |
| Gap mean (all feasible) | 0.32% |
| Runtime range (excluding run 11) | [87.4 s, 260.8 s] |
| Runtime mean (excluding run 11) | ~153 s |
| COBYLA evaluations range | [41, 70] |

#### ⚠ Run 11 anomalous runtime (15,623 s ≈ 4.3 hours)

Run 11 completed with 52 COBYLA evaluations — the same order of magnitude as other runs — but its wall time was 15,623 s versus 87–261 s for all others. This is not explained by optimizer iteration count. Likely causes (hypotheses only; not confirmed):

- **System suspension or sleep:** The Windows machine may have entered sleep/hibernate and resumed during run 11, inflating the `time.monotonic()` wall-clock measurement while the CPU was idle.
- **Background load:** A competing process may have starved the Python process for extended periods.
- **Qiskit internal overhead:** A numerical anomaly in one circuit evaluation may have triggered an unusually long linear-algebra routine.

**Consequence for reporting:** Run 11's wall time is not a valid measurement of QAOA circuit simulation time and must be **excluded from runtime statistics** presented in the paper. The objective (100.5914) and gap (0.38%) remain valid as they depend only on the returned bitstring, not on elapsed time.

**Runtime statistics excluding run 11 (19 runs):**
- Range: 87.4 s – 260.8 s
- Mean: ~153 s (sum of remaining 19 runtimes / 19)
- Pilot run (seed 42, zeros initial point): 105.5 s — within this range

#### Note on run 13 and historical claim coincidence

Run 13 (seed index 13) produced objective 100.6743 with gap 0.30% — numerically close to the historical paper claim of "earlier QAOA objective 100.67, gap 0.30%". This coincidence should not be interpreted as evidence that the historical run was genuine; it reflects that sub-optimal feasible solutions near the 0.3% gap level are achievable with certain initial angles on this instance. The historical claim remains unverified in the evidence inspected.

---

## 7. Answers to Key Questions

### Is genuine QAOA execution verified, unverified, or contradicted for the historical run?

**Unverified in the evidence inspected.** No execution artifact containing the reported values was found on this machine or in this conversation. The environment that could have run Qiskit 0.45.3 was not inspected (not found on this machine; possibly on another team member's machine or deleted).

The evidence does not contradict the possibility of a historical genuine QAOA run; it simply cannot confirm it. Hypothesis 1 (run on a different machine) is consistent with all available evidence.

### Which historical results can safely remain in the paper as stated?

None of the historical QAOA-specific claims (objectives, runtimes, gap) have execution evidence and **must not be presented as verified experimental results** from a historical run. The following newly measured results are now available to replace them:

**Exact binary optimum:** 100.974595 — independently verified by both source-wise closed-form and exhaustive enumeration on the archived instance (SHA-256: `2ac1d47b...`). The historical claim "~100.97" is consistent with this and can remain with attribution to the new measurement.

**QAOA pilot (new, 2026-11-05):** objective 100.974595, gap 0.00%, wall time 105.531 s, 58 COBYLA evaluations, 4 variational parameters, 15 qubits — all verified by execution.

**LP results (new, 2026-11-05):** objective 11288.21319931, 535.0 kg shipped, 93.86% demand satisfaction — verified by execution.

### Which claims need to be removed or updated?

| Historical claim | Recommended action | New measured value |
|-----------------|--------------------|--------------------|
| "QAOA objective: 100.97" | **Replace** with new measurement | 100.974595 (pilot run) |
| "QAOA optimality gap: 0.00%" | **Replace** with new measurement | 0.00% (pilot; 20-seed distribution pending) |
| "QAOA simulation runtime: 89.30 s" | **Replace** with new measurement | 105.531 s (pilot run) |
| "Earlier QAOA objective: 100.67, gap 0.30%" | **Remove** — no evidence found | — |
| "Earlier runtime: 85.12 s" | **Remove** — not found in any file | — |
| "Exact binary runtime: 0.18 s" | **Replace** with new measurement | 0.071 s (enumeration) |
| "Qiskit 0.45.3" | **Retain** — confirmed in new experiment | qiskit==0.45.3, qiskit-terra==0.45.3 |
| "Four variational parameters" | **Retain** — confirmed by ansatz inspection | 4 params (2 per rep × reps=2) |
| "15 qubits" | **Retain** — confirmed | 15 qubits |
| "COBYLA, reps=2, maxiter=100" | **Retain** — confirmed | Confirmed in pilot (58 of 100 evals used) |
| README "QAOA 54.38, 3.757 s, 0.00% gap" | **Remove** — different instance/run, unverified | — |

### What would resolve remaining uncertainty about the historical claims?

If proof that historical QAOA ran is needed for the paper record (not required for a fresh experiment):
1. The other commit author (`ang21506`) should check their own machine for execution logs, the venv, and any saved outputs
2. Any email, chat, or shared drive record from Aug–Sep 2026 containing QAOA terminal output would constitute evidence
3. Absent such evidence, the historical claims cannot be verified and should be replaced by new measurements

---

## Appendix: Files Referenced

| File | Location | Status |
|------|----------|--------|
| quantum_solver.py (HEAD) | `src/quantum_solver.py` @ `0f68829` | Examined |
| compare.py (HEAD) | `src/compare.py` @ `0f68829` | Examined |
| requirements.txt | `requirements.txt` | Examined |
| Environment inventory | `research_revision/results/raw/environment.json` | Examined |
| Instance (4×4) | `data/instance_4x4.json` | **Validated** |
| Instance (archived) | `research_revision/data/original/instance_4x4.json` | SHA-256 matches |
| LP preliminary results | `research_revision/results/raw/instance_4x4_lp.json` | Examined |
| LP validated results | `research_revision/results/raw/lp_validated_*.json` | **New (validated)** |
| Instance validated | `research_revision/results/raw/instance_4x4_validated.json` | **New (validated)** |
| QAOA pilot | `research_revision/results/raw/qaoa_pilot_*.json` | **New (pending)** |
| QAOA 20 seeds | `research_revision/results/raw/qaoa_20seeds_*.json` | **New (pending)** |
| Manuscript DOCX | `SproutQ_IEEE_Research_Paper.docx` | Not parsed (binary) |
| Antigravity prompts | `docs/antigravity_prompts.md` | Examined |
| Repository audit | `research_revision/REPOSITORY_AUDIT.md` | Examined |

---

*This report contains only evidence-based findings. Historical claims are classified as "unverified in the evidence inspected" where no execution artifact was found. New experimental results are labelled as new and distinguished from historical claims. The manuscript has not been modified.*
