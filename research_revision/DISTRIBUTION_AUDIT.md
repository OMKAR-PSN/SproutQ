# DISTRIBUTION AUDIT

**Repository:** `C:\Users\Omkar\Desktop\Hack4Hummanity`
**Audit timestamp (UTC):** 2026-11-06T06:11Z — updated 2026-11-06T06:49Z — updated 2026-11-06T11:56Z — **final update 2026-11-06T06:53:11Z**
**Scope:** Extraction pipeline verification, distribution postprocessing for pilot and 20-seed
campaign. All distribution results come from a NEW postprocessing evaluation (task-405,
deterministic replay). Do not modify the manuscript until remaining experiments are complete.

> [!IMPORTANT]
> **QAOA Distribution Reconstruction Notice:** Existing distribution reconstruction (`05c_postprocess_distribution.py`) **reruns the optimization** from deterministic seeds (`algorithm_globals.random_seed = seed`) using recorded parameters. It is **not** a direct evaluation of saved original final angles, because full-precision final angles were not logged in historical 20-run logs. Reconstructed distributions reflect deterministic re-executions of the COBYLA optimization under identical configuration.

**Postprocessing script:** `research_revision/scripts/05c_postprocess_distribution.py`
**Result files (new — originals unmodified):**
- `research_revision/results/raw/qaoa_distribution_postprocess_<ts>.json` (20-seed, task-405)
- `research_revision/results/raw/qaoa_distribution_comparison_<ts>.csv` (task-405)
- `research_revision/results/raw/qaoa_pilot_distribution_postprocess_20261106T061809Z.json` ✓ saved

---

## 1. Extraction Pipeline — Verified from Installed Package Source

### 1.1 Complete call chain

```
MinimumEigenOptimizer.solve(qubo)         ← NOTE: original scripts pass QUBO, not QP
  → _convert(qubo, converters)            # QUBO already has no constraints → no-op beyond MaximizeToMinimize
  → qubo_.to_ising()                      # → (H_Ising: SparsePauliOp, offset: float)
  → _solve_internal(H_Ising, offset, qubo_, qubo_original)
      → QAOA.compute_minimum_eigenvalue(H_Ising)
            == SamplingVQE.compute_minimum_eigenvalue(H_Ising)
            → initial_point = validate_initial_point(self.initial_point, ansatz)
                  if initial_point is None:
                      bounds = ansatz.parameter_bounds  # QAOA sets bounds per parameter
                      point = algorithm_globals.random.uniform(lower, upper)
            → _get_evaluate_energy(H_Ising, ansatz, return_best_measurement=True)
                  returns: (evaluate_energy, best_measurement_dict)
                  evaluate_energy(params):
                      → _DiagonalEstimator.run([ansatz], [H_Ising], [params])
                          → sampler.run([ansatz], [params]) → quasi_dists[0]  # sample distribution
                          → for each (state_int, prob): value = H_diagonal(state_int)
                          → aggregation = sum(prob * value) = <psi|H_Ising|psi>  # expectation
                          → best_i = argmin_{state_int}(H_diagonal) for this evaluation
                          → store_best_measurement(best_i)  # tracks best across ALL evals
                      → returns <psi|H_Ising|psi>  (THIS is what COBYLA minimizes)
            → optimizer.minimize(fun=evaluate_energy, x0=initial_point, bounds=bounds)
                  COBYLA minimizes Ising expectation; returns OptimizerResult
                  result.x   = best parameter vector found by COBYLA
                  result.fun = min Ising expectation found
                  result.nfev = number of function evaluations
            → final_state = sampler.run([ansatz], [result.x]).result().quasi_dists[0]
                            QuasiDistribution at the FINAL optimizer parameters result.x
                            ← THIS distribution is used for extraction
            → result.eigenstate = final_state
            → result.best_measurement = best_measurement_dict["best"]
                            Best single basis-state seen across ALL COBYLA evaluations
      → _eigenvector_to_solutions(eigenstate=final_state, qubo=qubo_)
            QuasiDistribution branch:
              probabilities = final_state.binary_probabilities()
              for bitstr, prob in probabilities.items():
                  if prob >= 1e-6:              ← probability cutoff (default arg)
                      x = np.fromiter(bitstr[::-1], int)   ← REVERSED: qubit 0 at index 0
                      fval = qubo_.objective.evaluate(x)   ← QUBO objective (MINIMIZE)
                      solutions.append(SolutionSample(x, fval, prob, SUCCESS))
      → raw_samples.sort(key=lambda s: s.fval)   # ascending QUBO value
      → _interpret_samples(original_problem=qubo_original, raw_samples, converters)
            # Since qubo_original has NO constraints, _get_feasibility_status = SUCCESS for all x
            # Sorts by: (status.value=0, sense.value * fval) = (0, 1 * fval) for MINIMIZE
            # = ascending QUBO fval = descending original utility (for feasible states)
            # best_raw = entry with MINIMUM QUBO fval = MAXIMUM original utility
      → _interpret(x=best_raw.x, ...)
            # converts best_raw.x back; for no-constraint QUBO, identity mapping
            # result.fval = qubo_original.objective.evaluate(result.x) = QUBO MINIMIZE value
            # For feasible optimal: result.fval = -original_utility = -100.9746 (negative)
```

### 1.2 Key architectural finding: TWO distributions, one used for extraction

| Mechanism | What it tracks | Used for extraction? |
|-----------|---------------|---------------------|
| `best_measurement` (internal to `_DiagonalEstimator`) | Best single basis state seen across **all COBYLA evaluations** — the state with minimum H_Ising diagonal eigenvalue | **NO** — stored in `result.best_measurement` only |
| `final_state` = `eigenstate` | Full quasi-probability distribution at **final optimizer parameters** `result.x` | **YES** — this is what `_eigenvector_to_solutions` receives |

**Implication:** A basis state that appeared with high probability during optimization exploration but was absent from the final-state distribution would NOT be returned. Conversely, a state with probability just above 1e-6 at the final angles IS a valid extraction candidate, even if it was never the most probable state at any point.

### 1.3 Probability cutoff

**`_MIN_PROBABILITY = 1e-6`** — this is the **default argument** to `_eigenvector_to_solutions`,
not a module-level constant. With a 15-qubit statevector sampler, all 2^15 = 32,768 basis states
receive a probability entry. In practice, many are below 1e-6. Per-run counts are reported in §4.

### 1.4 Source-exclusivity in the extraction

When `eigen_optimizer.solve(qubo)` is called with the already-converted QUBO (no constraints),
`_interpret_samples` calls `_get_feasibility_status(qubo_original, x)`. Since `qubo_original`
has **no constraints** (penalty was embedded in the quadratic objective), every bitstring
receives `OptimizationResultStatus.SUCCESS`. Feasibility is therefore **not explicitly re-checked
against source-exclusivity** during extraction.

Infeasible bitstrings are excluded implicitly because their QUBO objective values (high, due to
positive penalty terms in the MINIMIZE problem) sort after the feasible minimum. For this instance:
- Feasible optimal: QUBO_obj ≈ −100.97
- Infeasible with 1 constraint violated: QUBO_obj ≈ −reward + penalty ≈ −31 + 373 ≈ +342 >> −100.97

So the minimum-QUBO-fval extraction reliably returns the feasible optimal state *if* it appears
above the 1e-6 cutoff. It does not check constraints; it relies on the penalty magnitude.

### 1.5 `result.fval` sign convention

When solving `qubo` (MINIMIZE sense), `result.fval` = QUBO objective = **negative** of original
utility for feasible states. The script `03_qaoa_20seeds.py` stored `raw_fval` and separately
computed `reeval_obj` (the original utility, positive). The sign difference between `result.fval`
and `reeval_obj` is by design.

### 1.6 Why seven runs did not return the exact optimum

**Determined from pilot postprocessing (see §4.1):**

The QAOA final-state distribution at `result.x` has very low probability on feasible states
overall (pilot: total feasible probability ≈ 0.021). The exact-optimal state's probability is
approximately 2×10^−6 (pilot: `opt_p = 0.000002`), just barely above the 1e-6 extraction cutoff.

The extraction scans all 32,768 states, finds all candidates ≥1e-6, and returns the one with
minimum QUBO fval (= maximum original utility). Whether the exact optimum is returned depends
on whether the optimal state's probability exceeds 1e-6 at the final angles. For the 7 sub-optimal
runs, the optimal state either:
1. Had probability below 1e-6 at the final angles (not included in candidates), or
2. Had a higher QUBO fval than another state in the candidate set (some other feasible assignment
   ranked first by QUBO objective).

This is NOT a failure of the QAOA to "find" the solution in a measurement sense — it is a
consequence of the final-state distribution at COBYLA's converged parameters. The extraction
behaves like a **sweep of the full distribution** rather than a single measurement, giving
it effectively deterministic access to any state above the probability floor.

---

## 2. QP/QUBO Construction — Exact Reproduction Required

**Critical finding:** The original scripts (`02_qaoa_pilot.py` and `03_qaoa_20seeds.py`) did
NOT use the same QUBO as `01_validate_instance.py`. They built the QP with:
1. Penalty embedded **directly in the quadratic objective** (no linear constraints)
2. `QuadraticProgramToQubo()` with **no penalty argument** (auto-compute on unconstrained QP,
   which only applies `MaximizeToMinimize`)
3. `eigen_optimizer.solve(qubo)` called on the already-converted QUBO

The postprocessing script (`05c_postprocess_distribution.py` v3) replicates this exactly.
The penalty value is identical: `P = 3 × max|linear| × n_ngos = 373.310319`.

---

## 3. Final Parameter Recovery

### Pilot run

- `initial_point=None` → `validate_initial_point` draws random uniform within QAOA parameter
  bounds using `algorithm_globals.random` seeded at 42.
- `result.x` = COBYLA's best-found parameter vector — reconstructed by deterministic replay.
- Pilot's trace (saved in `qaoa_pilot_20261105T060155Z.json`) records `{evaluation, angles, fval}`
  per step, but the last-step angles are NOT `result.x` (COBYLA returns its best point, not last).
- Confirmed by pilot replay: `reported_utility = 100.974595` (optimal) with `result.x` from COBYLA.

### 20-seed runs

- `initial_point` explicitly provided and saved per run (from `np.random.default_rng(42).uniform(0, π, (20,4))`).
- Traces save only `fval` per step — no angle vectors.
- Final parameters recovered by deterministic replay (task-405).
- Determinism guaranteed: statevector Sampler + fixed `(initial_point, seed, reps, maxiter)`.

---

## 4. Numerical Results from Postprocessing Evaluation

> [!NOTE]
> Pilot results are from `qaoa_pilot_distribution_postprocess_20261106T062109Z.json` (v3, correct QP construction).
> **Note:** `qaoa_pilot_distribution_postprocess_20261106T061809Z.json` is a failed v1 run with wrong QP (constraints-based) — do not use.
> 20-seed results from \qaoa_distribution_postprocess_20261106T064738Z.json\ (task-405, **completed** 2026-11-06T06:47Z).

### 4.1 Pilot run distribution

| Item | Value |
|------|-------|
| Run label | pilot (seed=42, initial_point=None) |
| Postprocess type | New evaluation — deterministic replay |
| Reported utility (independent eval) | **100.974595** ✓ (matches original) |
| Total feasible probability | **~0.0208** (≈2.1%) |
| Total exact-optimal probability | **~2×10⁻⁶** (barely above cutoff) |
| Most-probable bitstring utility | **128.4** (INFEASIBLE — sum of multiple assigned sources) |
| Most-probable bitstring probability | **~0.018** |
| Extraction matches reported assignment | **True** ✓ |

> [!IMPORTANT]
> **Major finding:** In the pilot's final-state distribution, only ~2.1% of probability mass is on
> feasible states. The exact-optimal bitstring has probability ≈2×10⁻⁶, just above the 1e-6 cutoff.
> The extraction succeeded only because it scans the full distribution and the optimal state barely
> cleared the threshold. This is NOT evidence that QAOA reliably prepares the optimal state.

### 4.2 20-seed campaign distribution summary

**Completed:** 2026-11-06T06:53:11Z (`qaoa_distribution_postprocess_20261106T064738Z.json`)

#### Per-run results (n=20)

| Run | Seed | Reported utility | Top bitstring util (feasible?) | Top prob | Feas prob | Opt prob | Match orig | Result |
|-----|------|------------------|-------------------------------|----------|-----------|----------|------------|--------|
| 0 | 0 | 100.974595 | 86.0757 (✗) | 0.0024 | 0.0843 | 1.55e-05 | ✓ | [OPT] |
| 1 | 1 | 100.974595 | 152.4452 (✗) | 0.0002 | 0.0244 | 2.85e-05 | ✓ | [OPT] |
| 2 | 2 | 100.366158 | 86.5998 (✓) | 0.0238 | 0.0919 | 2.97e-08 | ✓ | [SUB] |
| 3 | 3 | 100.974595 | 20.0912 (✓) | 0.0050 | 0.1751 | 1.13e-05 | ✓ | [OPT] |
| 4 | 4 | 100.974595 | 197.9550 (✗) | 0.0014 | 0.0189 | 8.66e-06 | ✓ | [OPT] |
| 5 | 5 | 99.469824 | 86.6431 (✓) | 0.0079 | 0.0701 | 1.38e-07 | ✓ | [SUB] |
| 6 | 6 | 100.974595 | 115.8065 (✗) | 0.0371 | 0.0127 | 6.85e-06 | ✓ | [OPT] |
| 7 | 7 | 99.161704 | 178.9045 (✗) | 0.0151 | 0.0063 | 1.75e-07 | ✓ | [SUB] |
| 8 | 8 | 100.974595 | 139.6091 (✗) | 0.0022 | 0.0171 | 2.21e-06 | ✓ | [OPT] |
| 9 | 9 | 100.974595 | 167.0812 (✗) | 0.0015 | 0.0179 | 2.50e-05 | ✓ | [OPT] |
| 10 | 10 | 100.974595 | 118.2008 (✗) | 0.0075 | 0.0681 | 1.25e-05 | ✓ | [OPT] |
| 11 | 11 | 100.591418 | 94.4532 (✗) | 0.0384 | 0.2067 | 1.98e-07 | ✓ | [SUB] |
| 12 | 12 | 100.974595 | 111.8421 (✗) | 0.0083 | 0.0535 | 6.53e-05 | ✓ | [OPT] |
| 13 | 13 | 100.674278 | 115.6801 (✗) | 0.0107 | 0.0305 | 4.24e-07 | ✓ | [SUB] |
| 14 | 14 | 100.974595 | 94.5230 (✗) | 0.0177 | 0.0831 | 3.24e-05 | ✓ | [OPT] |
| 15 | 15 | 100.974595 | 96.6951 (✗) | 0.0031 | 0.0977 | 1.15e-05 | ✓ | [OPT] |
| 16 | 16 | 100.974595 | 187.1220 (✗) | 0.0046 | 0.0182 | 3.41e-06 | ✓ | [OPT] |
| 17 | 17 | 100.587226 | 166.1491 (✗) | 0.0026 | 0.0124 | 3.12e-07 | ✓ | [SUB] |
| 18 | 18 | 100.974595 | 16.3731 (✓) | 0.0187 | 0.4586 | 2.40e-05 | ✓ | [OPT] |
| 19 | 19 | 99.469824 | 76.9271 (✗) | 0.0724 | 0.0869 | 2.06e-07 | ✓ | [SUB] |

#### Aggregate statistics

| Metric | Mean | Std | Median | Min | Max |
|--------|------|-----|--------|-----|-----|
| Total feasible probability | 0.0817 | 0.1013 | 0.0608 | 0.0063 | 0.4586 |
| Exact-optimal state probability | 1.24e-05 | 1.59e-05 | 7.76e-06 | 2.97e-08 | 6.53e-05 |
| Most-probable bitstring probability | 0.0140 | 0.0173 | 0.0077 | 0.0002 | 0.0724 |
| Most-probable bitstring utility | 115.4589 | 48.6461 | 113.7611 | 16.3731 | 197.9550 |

**Counts (n=20 runs):**
- Returned feasible assignment: 20/20 (consistent with original 100%)
- Extraction matches original reported assignment: 20/20
- Exact-optimum returned (reported utility = 100.9746): 13/20 (65%)
- Most-probable bitstring IS exact-optimal: 0/20

---

## 5. Corrected Descriptions

### 5.1 Returned-assignment feasibility vs. feasible probability

- **Returned-assignment feasibility (reported):** 20/20 (100%) — the extraction rule, by scanning
  the full final-state distribution and picking the minimum-QUBO-fval candidate, reliably returns
  a feasible assignment because feasible states dominate in QUBO fval ordering (penalty >> reward).
  This says nothing about how much of the quantum state concentrates on feasible solutions.

- **Total feasible probability:** Pilot ≈ 2.1%. For 20-seed runs: mean 8.2% (range 0.6–45.9%, std 10.1%).
  This measures the actual quantum state quality. Values are expected to be similarly low.

### 5.2 Optimizer-returned optimum-hit rate vs. measurement probability

- **Campaign optimum-hit rate:** 13/20 (65%) — the fraction of runs where the extraction returned
  an assignment with utility ≥ 100.9745. This is a property of the extraction procedure applied
  to the final-state distribution.

- **Most-probable-bitstring optimum-hit rate:** **0/20** — the most-probable state
  is virtually never the exact-optimal assignment. Pilot top bitstring utility = 128.4 (infeasible);
  20-seed top bitstring utility mean = 115.46 (std 48.65).

- **Exact-optimal probability:** Pilot ≈ 2×10⁻⁶. 20-seed mean: 1.24×10⁻⁵ (range 2.97×10⁻⁸–6.53×10⁻⁵, std 1.59×10⁻⁵).

> [!CAUTION]
> The 100% feasibility and 65% optimum-hit rate are properties of the **extraction procedure**,
> not of the quantum state. A single-shot measurement from the pilot's final-state distribution
> would yield a feasible solution with ~2% probability and the optimal solution with ~0.0002%
> probability. These distinctions must be explicit in the manuscript.

### 5.3 Callback values as quantum expectation energies

The callback `fval` at each COBYLA evaluation is `<ψ(θ)|H_Ising|ψ(θ)>`, a quantum mechanical
expectation value over the full 2^15-dimensional probability distribution. It is not the energy
of any single infeasible assignment. The range (pilot: −691.77 to +599.39) reflects how the
Ising expectation varies over the QAOA parameter landscape.

Separately, `best_measurement["value"]` (tracked by `_DiagonalEstimator`) IS a single-state
Hamiltonian eigenvalue — the minimum H_Ising diagonal value seen in any single-call distribution
across all COBYLA evaluations. This is also not used for the final extraction.

### 5.4 Campaign description (corrected)

The 20-seed campaign ran 20 independent QAOA optimizations (reps=2, COBYLA maxiter=100) on the
4×4 SproutQ instance (15 qubits). Initial parameter vectors were drawn from Uniform[0, π]^4 using
`numpy.random.default_rng(42)` as the master RNG. Each run additionally set
`algorithm_globals.random_seed = run_index` (0–19). The statevector sampler was used; there is no
shot noise. COBYLA is deterministic; variation across runs reflects differences in starting
parameters, not optimizer stochasticity. Source-exclusivity feasibility is enforced by the penalty
term (P=373.31) in the QUBO, not by explicit constraints in the QP passed to the optimizer.

### 5.5 Script-version provenance gap

The original `03_qaoa_20seeds.py` was overwritten while task-155 was running. Original is not
recoverable. Computational logic (QP construction, penalty, QAOA parameters, re-evaluation)
matches the current on-disk version and is confirmed by the saved JSON structure.

---

## 6. Per-run Comparison Table

Populated from `qaoa_distribution_comparison_20261106T064738Z.csv` on 2026-11-06T06:53:11Z.

| Run | Seed | Reported utility | Top bitstring util (feasible?) | Top prob | Feas prob | Opt prob | Match orig | Result |
|-----|------|------------------|-------------------------------|----------|-----------|----------|------------|--------|
| 0 | 0 | 100.974595 | 86.0757 (✗) | 0.0024 | 0.0843 | 1.55e-05 | ✓ | [OPT] |
| 1 | 1 | 100.974595 | 152.4452 (✗) | 0.0002 | 0.0244 | 2.85e-05 | ✓ | [OPT] |
| 2 | 2 | 100.366158 | 86.5998 (✓) | 0.0238 | 0.0919 | 2.97e-08 | ✓ | [SUB] |
| 3 | 3 | 100.974595 | 20.0912 (✓) | 0.0050 | 0.1751 | 1.13e-05 | ✓ | [OPT] |
| 4 | 4 | 100.974595 | 197.9550 (✗) | 0.0014 | 0.0189 | 8.66e-06 | ✓ | [OPT] |
| 5 | 5 | 99.469824 | 86.6431 (✓) | 0.0079 | 0.0701 | 1.38e-07 | ✓ | [SUB] |
| 6 | 6 | 100.974595 | 115.8065 (✗) | 0.0371 | 0.0127 | 6.85e-06 | ✓ | [OPT] |
| 7 | 7 | 99.161704 | 178.9045 (✗) | 0.0151 | 0.0063 | 1.75e-07 | ✓ | [SUB] |
| 8 | 8 | 100.974595 | 139.6091 (✗) | 0.0022 | 0.0171 | 2.21e-06 | ✓ | [OPT] |
| 9 | 9 | 100.974595 | 167.0812 (✗) | 0.0015 | 0.0179 | 2.50e-05 | ✓ | [OPT] |
| 10 | 10 | 100.974595 | 118.2008 (✗) | 0.0075 | 0.0681 | 1.25e-05 | ✓ | [OPT] |
| 11 | 11 | 100.591418 | 94.4532 (✗) | 0.0384 | 0.2067 | 1.98e-07 | ✓ | [SUB] |
| 12 | 12 | 100.974595 | 111.8421 (✗) | 0.0083 | 0.0535 | 6.53e-05 | ✓ | [OPT] |
| 13 | 13 | 100.674278 | 115.6801 (✗) | 0.0107 | 0.0305 | 4.24e-07 | ✓ | [SUB] |
| 14 | 14 | 100.974595 | 94.5230 (✗) | 0.0177 | 0.0831 | 3.24e-05 | ✓ | [OPT] |
| 15 | 15 | 100.974595 | 96.6951 (✗) | 0.0031 | 0.0977 | 1.15e-05 | ✓ | [OPT] |
| 16 | 16 | 100.974595 | 187.1220 (✗) | 0.0046 | 0.0182 | 3.41e-06 | ✓ | [OPT] |
| 17 | 17 | 100.587226 | 166.1491 (✗) | 0.0026 | 0.0124 | 3.12e-07 | ✓ | [SUB] |
| 18 | 18 | 100.974595 | 16.3731 (✓) | 0.0187 | 0.4586 | 2.40e-05 | ✓ | [OPT] |
| 19 | 19 | 99.469824 | 76.9271 (✗) | 0.0724 | 0.0869 | 2.06e-07 | ✓ | [SUB] |

---

## 7. Corrected Manuscript-Ready Results Paragraph

> [!WARNING]
> Do not insert this paragraph into the manuscript until the weather ablation and shared-capacity binary
> experiments are complete.

We evaluated QAOA (reps p=2, COBYLA optimizer, maxiter=100 function evaluations) on a
4-source × 4-NGO food redistribution instance encoded as a 15-qubit QUBO. Source-exclusivity
constraints were encoded via a quadratic penalty term (P=373.31). We ran 20 independent
optimizations with initial parameters drawn uniformly from [0, π]^4 (master seed: numpy
default_rng(42); per-run algorithm seed: run index 0–19). A statevector simulator was used
throughout; results are exact (no shot noise).

The exact binary optimum (100.9746 utility units) was determined independently by enumeration.
The post-optimization extraction procedure scans the full final-state quasi-probability
distribution (all 32,768 basis states above a probability threshold of 10^−6) and returns
the assignment with the minimum QUBO objective value (equivalently, the feasible assignment with
the highest utility).

Of 20 runs, all 20 returned a feasible assignment (100%). Thirteen of 20 runs (65%) returned
the exact-optimal assignment. The mean utility across all 20 runs was 100.650 (std=0.583,
median=100.975). Among the 7 sub-optimal runs, utilities ranged from 99.162 to 100.674
(gaps 0.30%–1.80%). COBYLA required a mean of 52.2 evaluations (std=8.4) to converge.
Excluding one anomalous run with a 15,623 s wall time (cause unknown; hypothesized machine
suspend), mean optimization time was 154.3 s (std=38.9 s, median=154.0 s).

**Postprocessing distribution analysis** (new evaluation — deterministic optimization rerun
from original seeds): The final-state distributions exhibit low feasible probability (8.2%
mean, range 0.6–45.9%) and very low exact-optimal-state probability
(1.24e-05 mean, range 2.97e-08–6.53e-05). The 100% feasibility and 65% optimum-hit
rate reflect the extraction procedure's sweep of the full distribution, not single-shot
measurement success rates. A single measurement from the final-state distribution would yield
a feasible solution with approximately 8.2% probability and the exact-optimal solution
with approximately 2×10⁻⁶ probability (pilot run; 20-seed mean: 1.24e-05).
Most-probable bitstring optimum-hit rate: 0/20 runs.

The campaign demonstrates that QAOA with reps=2 and COBYLA can locate the exact optimum in
the QUBO distribution for this instance, but does not achieve the high feasible-state
probability that would be needed for near-term hardware experiments without post-selection.

---

## 8. Remaining Experiments

| Experiment | Status |
|-----------|--------|
| Distribution postprocessing (task-405) | **COMPLETE** (2026-11-06T06:53:11Z) |
| Weather-vs-fixed urgency ablation | NOT RUN |
| Shared-capacity binary comparison | NOT RUN |
| Full LP comparison report | PARTIAL |

---

*All original campaign files are preserved and unmodified. Distribution postprocessing complete 2026-11-06T06:47Z.*
