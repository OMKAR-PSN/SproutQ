# Research & Mathematical Validation Report — SproutQ (SANKET 2026, Paper ID 174)

All numerical checks were reproduced directly against `src/classical_solver.py`, `src/validator.py`, `sanket_2026/results/02_classical_baselines.json`, `sanket_2026/results/03_qubo_verification.json`, and `research_revision/results/raw/qaoa_20seeds_20261105T111128Z.json` (see `evidence/validation_results.json`).

---

## 1. Classical Evaluation Coverage

| Metric | Reference Value | Observed (`02_classical_baselines.json`) | Status |
|---|---:|---:|---|
| Total experimental runs | 166 | 166 | PASS |
| Unique problem instances | 15 | 15 | PASS |
| Instance–weather–oracle cases | 53 | 53 | PASS |

---

## 2. Representative Scenarios Cross-Check

| Scenario ID | Metric | Expected | Actual | Tol | Status | Provenance |
|---|---|---:|---:|---:|---|---|
| `canonical_4x4_nominal` | LP allocated mass | 535.0 kg | 535.0 kg | 0.2 | PASS | `data/instance_4x4.json` |
| `canonical_4x4_nominal` | LP UWDM proxy | 454.17 kg | 454.17 kg | 0.2 | PASS | `data/instance_4x4.json` |
| `canonical_4x4_nominal` | Transportation effort | ~5242.9 kg·km | 5242.87 kg·km | 0.2 | PASS | `data/instance_4x4.json` |
| `canonical_4x4_nominal` | Storage overload | 0 kg | 0.0 kg | 0.0 | PASS | `data/instance_4x4.json` |
| `canonical_4x4_heatwave` | LP allocated mass | 535.0 kg | 535.0 kg | 0.2 | PASS | `data/instance_4x4.json` + Pune heatwave |
| `canonical_4x4_heatwave` | LP UWDM proxy | 492.51 kg | 492.51 kg | 0.2 | PASS | `data/instance_4x4.json` + Pune heatwave |
| `scarcity_bottleneck_nominal` | LP allocated / UWDM | 100 kg / 10.00 kg | 100.0 kg / 10.00 kg | 0.2 | PASS | `data/instance_bottleneck.json` |
| `scarcity_bottleneck_heatwave` | LP allocated / UWDM | 100 kg / 83.62 kg | 100.0 kg / 83.62 kg | 0.2 | PASS | `data/instance_bottleneck.json` + Pune heatwave |
| `scarcity_bottleneck_heatwave` | Additional transport effort | ~2989.36 kg·km | 2989.36 kg·km (`3058.32 - 68.96`) | 0.2 | PASS | `data/instance_bottleneck.json` |
| `shared_storage_3x3` | Continuous LP (mass / overload) | 160 kg / 0 kg | 160.0 kg / 0.0 kg | 0.2 | PASS | `synth_capacity_binding_small.json` |
| `shared_storage_3x3` | Base binary (mass / overload) | 200 kg / 120 kg | 200.0 kg / 120.0 kg | 0.2 | PASS | `synth_capacity_binding_small.json` |
| `shared_storage_3x3` | Capacity-aware binary (mass / overload) | 120 kg / 0 kg | 120.0 kg / 0.0 kg | 0.2 | PASS | `synth_capacity_binding_small.json` |
| `pune_12x16_tight_heatwave` | LP / Cap-binary mass | 1325 kg / 570 kg | 1325.0 kg / 570.0 kg | 0.2 | PASS | `pune_12x16_tight_heatwave_forecast.json` |
| `delaware_10x10_july_heat` | LP / Cap-binary mass | 700 kg / 155 kg | 700.0 kg / 155.0 kg | 0.2 | PASS | `delaware_10x10_july_heat_forecast.json` |

---

## 3. Capacity-Constrained 13-Qubit QUBO & QAOA Verification

Verified from `sanket_2026/results/03_qubo_verification.json` plus a bounded live `qaoa_env` smoke test (`Qiskit 0.45.3` / `Aer 0.13.3`, `SUCCESS` in `2.866 s`):
- **Structure:** `9` assignment qubits + `4` slack qubits = `13` total qubits; allocation mass unit = `40.0 kg`; exclusivity and capacity penalties = `27.0` each.
- **Exact Enumeration (`8192` states):** `11` feasible complete encodings (`(x, s)`), `10` distinct feasible allocation vectors (`x`), `1` unique ground state, optimal utility `33.680657`, optimal mass `120.0 kg`.
- **Verification:** CBC and exact enumeration agree (`matches_enumeration_ground_state: true`); polynomial vs. Ising max energy difference = `4.547 × 10⁻¹³` (`~4.55 × 10⁻¹³`).
- **Capacity QAOA (Classical Simulation, NOT Hardware):** `5` depth-1 runs (`seeds 42–46`, `10,000` shots each = `50,000` total shots) observed `1128` feasible allocation samples and `7` ground-state samples, plus `1` exploratory depth-2 run (`seed 42`).

## 4. Historical 15-Qubit Baseline QAOA Distinction

Verified from `research_revision/results/raw/qaoa_20seeds_20261105T111128Z.json` (`4×4`, `15` qubits, `reps = 2`):
- **Support-based extraction:** `13/20` (`65%`) seeds hit exact optimum `100.9746` after candidate filtering (cutoff `10⁻⁶`).
- **Actual sampling probability:** `1.24 × 10⁻⁵` mean exact optimum probability — raw most-probable bitstring sampling does **not** directly recover the optimum.
- **Model boundary:** The `15`-qubit baseline QUBO omits shared recipient storage constraints and must not be conflated with the `13`-qubit capacity-constrained QUBO.
