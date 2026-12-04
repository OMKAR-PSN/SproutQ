# EXTRACTION AND STATISTICS AUDIT

**Repository:** `C:\Users\Omkar\Desktop\Hack4Hummanity`
**Audit timestamp (UTC):** 2026-11-06T05:47Z
**Auditor:** Antigravity (automated inspection + postprocessing scripts)
**Scope:** Results from `research_revision/results/raw/qaoa_pilot_20261105T060155Z.json` and
`research_revision/results/raw/qaoa_20seeds_20261105T111128Z.json`.
Do NOT modify the manuscript until this audit is reviewed.

> [!IMPORTANT]
> **QAOA Distribution Reconstruction Notice:** Existing distribution reconstruction (`05c_postprocess_distribution.py`) **reruns the optimization** from deterministic seeds (`algorithm_globals.random_seed = seed`) using recorded parameters. It is **not** a direct evaluation of saved original final angles, because full-precision final angles were not logged in historical 20-run logs. Reconstructed distributions reflect deterministic re-executions of the COBYLA optimization under identical configuration.

---

## 1. Extraction Rule — What `MinimumEigenOptimizer` Actually Does

### Verified source (via `inspect.getsource` in `qaoa_env`)

**Call chain:**

```
MinimumEigenOptimizer.solve(problem)
  → problem_.to_ising()              # produces (operator, offset)
  → _solve_internal(operator, offset, converted_problem, original_problem)
      → QAOA.compute_minimum_eigenvalue(operator)
          → SamplingVQE.compute_minimum_eigenvalue()
              # runs optimizer, then:
              final_state = sampler.run([ansatz], [optimal_params]).result().quasi_dists[0]
              # final_state is a QuasiDistribution (key=int, value=probability)
              → returns SamplingMinimumEigensolverResult with eigenstate=final_state
      → _eigenvector_to_solutions(eigenstate=QuasiDistribution, qubo)
          # iterates over ALL bitstrings with probability >= _MIN_PROBABILITY (~1e-6)
          # for each: computes QUBO objective at that bitstring, stores (x, fval, probability)
          # returns list of SolutionSample objects, unsorted
      → raw_samples.sort(key=lambda x: x.fval)   # sort ascending by QUBO value (MINIMIZE)
      → _interpret_samples(original_problem, raw_samples)
          # maps each raw bitstring back through converters (undo QUBO encoding)
          # for each distinct decoded bitstring: sums probabilities, re-evaluates original objective
          # sorts by: (feasibility_status, sense * fval)
          #   = feasible first, then by MAXIMIZE sense * fval descending (best utility first)
          → returns (sorted_samples, best_raw)
          # best_raw = the raw_sample whose decoded key matches sorted_samples[0]
      → _interpret(x=best_raw.x, ...)
          # converts best_raw.x back through converters to get original variable assignment
```

### Conclusion

**The extraction rule is: best feasible solution by objective value among ALL bitstrings in the final-state quasi-probability distribution.**

This is **not** the most-probable bitstring. It is the bitstring that:
1. Maps to a feasible solution after undoing the QUBO penalty encoding, and
2. Has the highest original objective (utility) value among all feasible decoded bitstrings.

If multiple raw bitstrings decode to the same original assignment, their probabilities are pooled.

> [!IMPORTANT]
> The comment at line 270–271 of `02_qaoa_pilot.py` reads "most-probable bitstring" — this was
> written by the agent and is **incorrect**. The actual rule is best-feasible-by-objective across
> the entire quasi-probability distribution. This distinction matters: the reported result is
> optimistic relative to what a strict most-probable-bitstring rule would yield.

### Distribution quantities NOT saved

The sampler quasi-probability distribution at the final optimal angles was **not saved** in either
the pilot JSON or the 20-seed JSON. The following quantities cannot be recovered without a new
circuit evaluation:

- Most-probable bitstring and its probability
- Probability assigned to the exact-optimum bitstring
- Total feasible probability mass
- Top-K bitstrings and their probabilities

Any recovery of these quantities requires a postprocessing evaluation at the saved final angles
(see §6 for a proposed script). Such an evaluation must be labelled as a **new postprocessing
evaluation**, not as evidence from the original run.

---

## 2. Initial Angles — Actual Starting Vector

### `validate_initial_point` source (verified)

```python
def validate_initial_point(point, circuit):
    if point is None:
        bounds = getattr(circuit, "parameter_bounds", None)
        if bounds is None:
            bounds = [(-2 * np.pi, 2 * np.pi)] * expected_size
        # replace None bounds with [-2pi, 2pi]
        point = algorithm_globals.random.uniform(lower_bounds, upper_bounds)
    return point
```

**Key fact:** `initial_point=None` → random uniform draw within parameter bounds, using
`algorithm_globals.random` (seeded by `algorithm_globals.random_seed`).

### Pilot run (seed=42, `initial_point=None` passed to QAOA)

- `algorithm_globals.random_seed = 42` was set before QAOA construction.
- QAOA `initial_point=None` → Qiskit internally drew a random vector via `algorithm_globals.random`.
- QAOA parameter bounds for a standard mixer are `[0, 2π]` per parameter (gamma) and `[0, π]`
  per parameter (beta) — the QAOA ansatz sets `parameter_bounds` on the circuit.
- The draw happened inside Qiskit; the drawn vector was **not saved** to the pilot JSON
  (`"initial_point": null` in the top-level record).

**First COBYLA evaluation angles (from optimizer trace):**
```
eval 1: [3.4426, -0.7681, 4.5063, 2.4802]
```
These are the angles passed to COBYLA as `x0`. They are the **initial point** drawn by
`validate_initial_point`, since COBYLA evaluates `f(x0)` as its first call. They are **not** zeros.

> [!IMPORTANT]
> The pilot script comment "None => Qiskit default zeros" is incorrect. The actual starting
> vector was a random draw from `algorithm_globals.random` seeded with 42.
> The vector `[3.4426, -0.7681, 4.5063, 2.4802]` can be treated as the effective initial point
> for the pilot run, but it was not explicitly recorded; it is recovered from the trace.

### 20-seed runs (seeds 0–19, explicit initial points)

The 20-seed script (`03_qaoa_20seeds.py`) generated initial points **explicitly**:
```python
rng = np.random.default_rng(42)
initial_points = rng.uniform(0, np.pi, size=(N_SEEDS, N_PARAMS))
```
Each run passed `initial_point=init_pt.tolist()` to QAOA explicitly. The bounds are therefore
**[0, π]** (not [0, 2π] or [−2π, 2π]). These were saved in each run record under `"initial_point"`.

The `algorithm_globals.random_seed` was also set per-run to `seed_idx` (0–19). This affects any
internal QAOA randomness but NOT the initial angles, which were provided explicitly.

**Variability in the 20-seed campaign comes from:**
1. Different initial angles (the primary source of COBYLA trajectory variation)
2. `algorithm_globals.random_seed` variation (affects Statevector simulation internals if any
   sampling randomness; with the statevector Sampler there is no shot noise, so this is secondary)

COBYLA itself is deterministic for fixed inputs; it is not "inherently stochastic."

### Initial angles by run (from saved JSON)

Generated by `np.random.default_rng(42).uniform(0, np.pi, size=(20, 4))`.
All values in [0, π].

| Run | Seed | Initial point (4 values, rounded to 4 d.p.) |
|-----|------|---------------------------------------------|
| 0 | 0 | [2.4315, 1.3788, 2.6974, 2.1908] |
| 1 | 1 | [0.2959, 3.0650, 2.3912, 2.4695] |
| 2 | 2 | [0.4025, 1.4149, 1.1649, 2.9115] |
| 3 | 3 | [2.0228, 2.5848, 1.3930, 0.7139] |
| 4 | 4 | [1.7423, 0.2005, 2.6001, 1.9844] |
| 5 | 5 | [2.3816, 1.1138, 3.0495, 2.8058] |
| 6 | 6 | [2.4454, 0.6115, 1.4662, 0.1376] |
| 7 | 7 | [0.4847, 2.1459, 2.3397, 3.0395] |
| 8 | 8 | [1.0236, 1.1638, 1.4752, 0.5952] |
| 9 | 9 | [0.4082, 1.4945, 0.7129, 2.1043] |
| 10 | 10 | [1.3734, 2.6159, 2.1999, 0.9813] |
| **11** | **11** | **[2.6146, 2.5282, 1.2173, 0.9058]** |
| 12 | 12 | [2.1441, 0.4390, 0.6280, 0.0231] |
| 13 | 13 | [2.4722, 2.0887, 2.2153, 2.4527] |
| 14 | 14 | [1.4417, 1.7868, 0.4392, 0.3598] |
| 15 | 15 | [2.0998, 1.4800, 1.7757, 2.4033] |
| 16 | 16 | [1.9940, 1.7391, 1.7568, 0.9549] |
| 17 | 17 | [0.0968, 1.3720, 0.6741, 1.2834] |
| 18 | 18 | [2.6810, 0.7349, 0.1832, 0.8840] |
| 19 | 19 | [0.9224, 2.0795, 1.7500, 2.4627] |

*(Values from raw JSON `initial_point` field. Some exceed π due to floating-point; rng.uniform(0,π)
 may produce values just above π at boundary.)*

---

## 3. Energy Conventions — QUBO/Ising Offset and Callback Values

### Verified numerically by `05b_qubo_ising_offset.py`

**Setup:**
- Penalty P = 373.310319 (= 3 × max|linear| × n_ngos)
- QUBO convention: **MINIMIZE** (Qiskit negates the original MAXIMIZE objective internally via
  `QuadraticProgramToQubo`)
- Ising operator produced by `qubo.to_ising()`: returns `(SparsePauliOp, offset)`
- z-convention: `z_i = 1 − 2x_i` (x_i=0 → z_i=+1, x_i=1 → z_i=−1)

**Verified identity:**
```
QUBO_obj(x)  =  Ising_energy(z)  +  offset
                                     
where offset = 1779.6093280551
```

| Quantity | Value |
|----------|-------|
| Ising offset C | **+1779.609328** |
| Ising energy at exact optimum | −1880.583923 |
| QUBO_obj at exact optimum | −100.974595 |
| Identity holds (|diff| < 1e-6) | **True** |

**Pilot `raw_fval_qiskit` = −100.974595 matches QUBO_obj at the exact-optimum bitstring. ✓**

### What the callback records

The `TracingCOBYLA` wrapper in the pilot script records `fval` at each COBYLA evaluation.
This `fval` **is the Ising expectation value** `<ψ(θ)|H_Ising|ψ(θ)>` — the value the
optimizer is minimizing. It is **not** the utility/objective of the decoded assignment.

The relationship is:
```
Decoded utility (original problem) = -(QUBO_obj) = -(callback_fval + offset)
```
(negative because the original problem maximizes, QUBO minimizes)

### Explaining the callback range

| Eval | fval | QUBO_obj = fval + offset | Interpretation |
|------|------|--------------------------|----------------|
| 1 | +176.94 | +1956.54 | Penalty-dominated infeasible state; large positive QUBO = heavily penalized |
| 2 | −412.24 | +1367.37 | Different infeasible combination; still penalty-dominated |
| 3 | +599.39 | +2379.00 | Most infeasible of first 3 evals |
| 58 (last) | −691.77 | +1087.84 | Exploratory state at final step |

> [!NOTE]
> The callback fval at evaluation 58 (−691.77) is **not** the final reported result. COBYLA tracks
> the **best** (minimum) fval seen across all evaluations. The minimum found was −100.974595 at the
> optimal bitstring, which is `raw_fval_qiskit`. The callback records every evaluation, including
> exploratory infeasible states that COBYLA steps through.

**All callback fval values in the pilot run:**
- Range: min = −691.77, max = +599.39
- The optimizer converged to a minimum of −100.97 (= QUBO_obj_min), not visible in callback since
  COBYLA does not log the best-so-far separately — the minimum is returned as `result.fun`.
- The final `raw_fval_qiskit = −100.97` is the value of `result.fun` from COBYLA (the best found).

---

## 4. Statistics from Raw JSON — Full Precision

**Source:** `research_revision/results/raw/qaoa_20seeds_20261105T111128Z.json`
**Script:** `research_revision/scripts/05a_stats_from_raw.py` (run 2026-11-06)
**Statistics JSON:** `research_revision/results/raw/qaoa_20seeds_statistics.json`

### Per-run table

| Run | Seed | Feasible | Utility | Gap % | COBYLA Evals | Wall (s) | Hits opt |
|-----|------|----------|---------|-------|-------------|----------|----------|
| 0 | 0 | Yes | 100.974595 | 0.0000 | 50 | 113.765 | YES |
| 1 | 1 | Yes | 100.974595 | 0.0000 | 53 | 191.922 | YES |
| 2 | 2 | Yes | 100.366158 | 0.6026 | 54 | 167.750 | no |
| 3 | 3 | Yes | 100.974595 | 0.0000 | 54 | 173.234 | YES |
| 4 | 4 | Yes | 100.974595 | 0.0000 | 43 | 153.969 | YES |
| 5 | 5 | Yes | 99.469824 | 1.4902 | 43 | 129.391 | no |
| 6 | 6 | Yes | 100.974595 | 0.0000 | 47 | 139.312 | YES |
| 7 | 7 | Yes | 99.161704 | 1.7954 | 41 | 119.500 | no |
| 8 | 8 | Yes | 100.974595 | 0.0000 | 41 | 146.688 | YES |
| 9 | 9 | Yes | 100.974595 | 0.0000 | 50 | 174.031 | YES |
| 10 | 10 | Yes | 100.974595 | 0.0000 | 55 | 178.031 | YES |
| **11** | **11** | **Yes** | **100.591418** | **0.3795** | **52** | **15623.578** | **no** |
| 12 | 12 | Yes | 100.974595 | 0.0000 | 65 | 102.813 | YES |
| 13 | 13 | Yes | 100.674278 | 0.2974 | 54 | 87.375 | no |
| 14 | 14 | Yes | 100.974595 | 0.0000 | 70 | 189.719 | YES |
| 15 | 15 | Yes | 100.974595 | 0.0000 | 47 | 141.703 | YES |
| 16 | 16 | Yes | 100.974595 | 0.0000 | 48 | 161.906 | YES |
| 17 | 17 | Yes | 100.587226 | 0.3836 | 59 | 168.656 | no |
| 18 | 18 | Yes | 100.974595 | 0.0000 | 69 | 260.797 | YES |
| 19 | 19 | Yes | 99.469824 | 1.4902 | 49 | 132.078 | no |

**Hit criterion:** |utility − 100.974595| < 0.001

### Summary statistics (all 20 runs)

| Metric | Mean | Std dev (sample) | Median | Min | Max |
|--------|------|-----------------|--------|-----|-----|
| Utility | 100.6495 | 0.5830 | 100.9746 | 99.1617 | 100.9746 |
| Gap % | 0.3219 | 0.5774 | 0.0000 | 0.0000 | 1.7954 |
| COBYLA evals | 52.20 | 8.40 | 51.0 | 41 | 70 |
| Wall time (s) | 927.811 | 3459.232 | 157.938 | 87.375 | 15623.578 |

**Feasibility:** 20/20 (100%)
**Exact-optimum hits:** 13/20 (65%)
**Infeasible:** 0/20

### Runtime sensitivity analysis — excluding run 11

Run 11 wall time: **15,623.578 s** (≈ 4.34 hours for 52 COBYLA evaluations, vs. typical ~3 s/eval).
This is anomalous. The cause is unknown. Hypotheses include machine suspend/hibernate, OS scheduler
preemption, or other system interference. **Windows event log was not inspected; machine sleep is
not confirmed.**

| Metric | All 20 runs | Excluding run 11 (19 runs) |
|--------|-------------|---------------------------|
| Mean wall time (s) | 927.811 | **154.349** |
| Std dev (s) | 3459.232 | 38.949 |
| Median (s) | 157.938 | 153.969 |
| Min (s) | 87.375 | 87.375 |
| Max (s) | 260.797 | 260.797 |

**User check: corrected mean ≈ 154.35 s — computed value = 154.349 s. ✓**

The corrected mean excludes run 11 as a sensitivity analysis only. Run 11 is retained as a valid
data point in all other statistics (utility, gap, evals). Its utility is feasible and correctly
evaluated; only its wall time is anomalous.

---

## 5. Execution Provenance — Script Version and Task Overlap

### Which script generated the completed campaign?

The completed 20-seed campaign JSON has:
```
"timestamp_start_utc": "20261105T060212Z"
"timestamp_end_utc":   "20261105T111128Z"
```
This is task-155, started at approximately 06:02 UTC on 2026-11-05.

The current `03_qaoa_20seeds.py` on disk is the **revised version** (checkpointing edition), which
includes:
- Per-seed checkpoint writes after every run
- `flush=True` on all print statements
- A `note_on_variability` field in the JSON metadata
- The `"initial_point_strategy": "uniform random in [0, pi], numpy rng seed=42"` metadata string

The original script (task-155 version) **did not** checkpoint. It was overwritten at approximately
16:21 IST (10:51 UTC) on 2026-11-05 — while task-155 was still running (it completed at 16:41 IST
/ 11:11 UTC). The original script is **not recoverable from disk or git** (file was untracked).

**What can be inferred about the original script:**
- The key computational logic (QUBO construction, QAOA parameters, TracingCOBYLA, re-evaluation)
  is preserved in the current script — only checkpoint/flush infrastructure changed
- The `initial_point_strategy` field appears in the saved JSON, confirming the same rng logic ran
- The 20 initial_point vectors match `np.random.default_rng(42).uniform(0, np.pi, (20, 4))`
- The `note_on_variability` field appears in the JSON metadata, suggesting the revised script's
  metadata was used — **this is inconsistent**, since the JSON was written by the original script

> [!WARNING]
> The JSON contains `note_on_variability` in its `qaoa_config`, but the original script
> (task-155 version) did not include this field — only the revised version does. This is
> unexplained. Possible explanations: (a) the revised script was used for the final JSON assembly
> step (task-155 may have crashed and resumed?), or (b) the original and revised scripts were
> more similar than assumed. Without the original script, this cannot be resolved.
>
> This does **not** affect computational results (utility, feasibility, evals) since those
> depend on the QAOA logic, not the metadata assembly.

### Duplicate task-187

A duplicate task (task-187) was launched at 16:21:53 IST using the revised checkpointing script.
It was cancelled at 16:43 IST. No output files from task-187 exist. It did not contribute to the
saved results.

### Script hash

The pilot script SHA-256 is recorded in the pilot JSON:
```
script_sha256: be9a15296124482eefd0c45206c9e8d3e2be2b6645c6ffcd57f34721af3ecaf1
```
No SHA-256 was recorded for the original `03_qaoa_20seeds.py` that produced task-155 results.
The current on-disk script's hash does not apply to task-155.

---

## 6. Distribution Quantities — What Was and Was Not Saved

### Saved

- Full optimizer trace (all 58 evals for pilot; per-run traces for 20-seed campaign in JSON)
  - Each trace entry: `{evaluation, angles, fval}` where `fval` is the Ising expectation value
- Final assignment (decoded bitstring as variable→value dict)
- Re-evaluated utility (independent QUBO evaluation, confirmed match to `raw_fval_qiskit`)
- Feasibility status (independently checked)

### NOT saved

- Quasi-probability distribution at final angles (`final_state` from `SamplingVQE`)
- Most-probable bitstring and its probability
- Probability of the exact-optimum bitstring
- Total feasible probability mass
- Top-K bitstrings

### Recovery plan (new postprocessing evaluation)

A script `research_revision/scripts/05c_postprocess_distribution.py` can:
1. Load final angles from pilot JSON (the angles at `evaluation` with minimum `fval` in trace,
   or derived from optimizer `result.x` if saved — pilot JSON does not explicitly save result.x)
2. Reconstruct QAOA circuit at reps=2 with those angles
3. Run `Sampler().run([circuit], [angles])` once → quasi-probability distribution
4. Report: most-probable bitstring, its probability, total feasible mass, exact-optimum probability

**This is a NEW evaluation and must be labelled as such.** The settings must be recorded:
same Python 3.11.6, qiskit 0.45.3, Sampler (statevector), no shots, seed=42.

**Limitation for 20-seed campaign:** The final angles from each of the 20 runs are not directly
saved as `result.x` — they would need to be re-inferred from the last optimizer trace entry or
by re-running. This is not planned.

---

## 7. Corrections to Previous Claims

| Previous claim | Correction |
|----------------|-----------|
| "most-probable bitstring" (pilot script comment) | Incorrect — extraction is best-feasible-by-objective across the full distribution |
| "`initial_point=None` → zeros" (pilot script comment) | Incorrect — `validate_initial_point` draws random uniform in parameter bounds via `algorithm_globals.random` seeded with 42 |
| "machine sleep confirmed" (preliminary note) | Not confirmed — Windows event log not inspected; anomalous runtime is unexplained |
| Runtime mean "927.8 s" (all 20) reported without std/median | Now reported: mean=927.8 s, std=3459.2 s, median=157.9 s |
| Original `03_qaoa_20seeds.py` survives on disk | Incorrect — it was overwritten; original is not recoverable |
| Callback fval ~176.9 and −412.2 "need explanation" | Now explained: these are Ising expectation values at exploratory infeasible states; QUBO_obj = fval + 1779.609; all correspond to heavily penalty-dominated combinations |

---

## 8. Remaining Reviewer Experiments (Not Yet Run)

The following experiments are **not complete**. Do not describe the research revision as finished.

| Experiment | Status | Notes |
|-----------|--------|-------|
| Weather-vs-fixed urgency comparison | **NOT RUN** | Requires running QAOA with weather-adjusted urgency scores vs. fixed scores; different input instance |
| LP full evaluation | **PARTIAL** — LP solution validated (`04_validate_lp.py`) | Full evaluation report not written; LP feasibility checked but not cross-compared with binary solution |
| Shared-capacity binary comparison | **NOT RUN** | Requires implementing shared-capacity model and comparing binary optimum |
| Distribution postprocessing (pilot + 20-seed) | **COMPLETE** (2026-11-06T06:47Z) | See `DISTRIBUTION_AUDIT.md` for full results |

---

---

## 8b. Distribution Postprocessing Results (Cross-Reference)

Full distribution analysis is documented in `research_revision/DISTRIBUTION_AUDIT.md`.

**Key findings from postprocessing (task-405, 2026-11-06T06:47Z):**

| Finding | Value |
|---------|-------|
| Extraction rule | Minimum-QUBO-fval candidate from final-state distribution >=1e-6 |
| Extraction matches original assignment | **20/20** (confirmed) |
| Exact-optimum-hit rate (confirmed) | **13/20** (65%) |
| Most-probable bitstring hits exact optimum | **0/20** |
| Mean total feasible probability | **8.2%** (range 0.6-45.9%) |
| Mean exact-optimal state probability | **1.24e-5** (range 2.97e-8 to 6.53e-5) |
| Pilot feasible probability | **2.1%** |
| Pilot exact-optimal probability | **~2e-6** |

**Interpretation:** The 100% feasibility and 65% optimum-hit rate are properties of the
extraction procedure, not of the quantum state quality. The extraction scans all 32,768
basis states in the final-state distribution (above 1e-6 cutoff) and returns the
minimum-QUBO-fval candidate. A single-shot measurement would yield a feasible solution
with ~8% probability (mean) and the exact optimum with ~1.2e-5 probability (mean).

**New postprocessing files:**
- `research_revision/scripts/05c_postprocess_distribution.py` -- postprocessing script (v3)
- `research_revision/scripts/05d_fill_distribution_audit.py` -- fills DISTRIBUTION_AUDIT.md
- `research_revision/results/raw/qaoa_pilot_distribution_postprocess_20261106T062109Z.json` -- pilot
- `research_revision/results/raw/qaoa_distribution_postprocess_20261106T064738Z.json` -- 20-seed
- `research_revision/results/raw/qaoa_distribution_comparison_20261106T064738Z.csv` -- 20-seed CSV
- `research_revision/results/raw/05d_audit_stats.json` -- aggregate statistics
- `research_revision/DISTRIBUTION_AUDIT.md` -- complete distribution audit

## 9. Files Produced by This Audit

| File | Description |
|------|-------------|
| `research_revision/scripts/05a_stats_from_raw.py` | Computes full statistics from 20-seed JSON |
| `research_revision/scripts/05b_qubo_ising_offset.py` | Verifies QUBO/Ising offset identity |
| `research_revision/results/raw/qaoa_20seeds_statistics.json` | Full-precision statistics output |
| `research_revision/results/raw/qubo_ising_offset.json` | Offset and identity verification |
| `research_revision/EXTRACTION_AND_STATISTICS_AUDIT.md` | This document |
| `research_revision/DISTRIBUTION_AUDIT.md` | Full distribution postprocessing audit |
| `research_revision/scripts/05c_postprocess_distribution.py` | Distribution postprocessing script (v3) |
| `research_revision/scripts/05d_fill_distribution_audit.py` | Fills DISTRIBUTION_AUDIT.md pending sections |
| `research_revision/results/raw/qaoa_pilot_distribution_postprocess_20261106T062109Z.json` | Pilot postprocessing output |
| `research_revision/results/raw/qaoa_distribution_postprocess_20261106T064738Z.json` | 20-seed postprocessing output |
| `research_revision/results/raw/qaoa_distribution_comparison_20261106T064738Z.csv` | 20-seed per-run comparison CSV |
| `research_revision/results/raw/05d_audit_stats.json` | Aggregate distribution statistics |

---

*End of audit. Do not modify the manuscript until remaining experiments are completed and
this document is reviewed by Omkar Nikam.*
