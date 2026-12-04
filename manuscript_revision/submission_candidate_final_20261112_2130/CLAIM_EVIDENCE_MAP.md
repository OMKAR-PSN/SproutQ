# Claim–evidence map

Paths below are relative to the repository root. All numerical work in this revision is extraction/recalculation of saved evidence; no solver or research campaign was rerun.

| Location / claim | Primary evidence and extraction |
|---|---|
| Abstract; IV-B: 166 executions, 15 instances, 53 cases | `sanket_2026/results/02_classical_baselines.json`: length of `results`; unique `instance`; unique `(instance, weather_condition, is_oracle)`. Recomputed in `recalculated_statistics.json`. |
| III; equations 1–8; Table I | `src/weather_service.py::calculate_weather_impact`; `src/classical_solver.py`: edge weights, expiry defaults, LP and capacity binary constraints. No atomic demand/vehicle constraint is asserted. |
| Table II | `02_classical_baselines.json/results`, selected by exact instance and baseline names in `manuscript_revision/revise_candidate.py::selected`. Full unrounded rows and policy labels: `tables/classical_weather.csv`. Nominal comparisons are not mixed with full-weather binary rows. |
| Fig. 2: zero canonical shift; scarcity +100 kg highly perishable, +2989.3601 kg km | `02_classical_baselines.json/baseline_comparisons`, comparison type `heatwave_forecast_urgency_only_transit_fixed_1.0`, instances `instance_4x4` and `instance_bottleneck`; exported to `tables/weather_pairs.csv`. |
| Larger LP urgency-only transport changes | Subtract nominal LP `distance_weighted_allocation_km_kg` from urgency-only LP for `pune_12x16_tight_heatwave_forecast` and `delaware_10x10_july_heat_forecast`. Respectively −6.8383 and −534.6608 kg km. |
| Common realized-weather evaluation | `02_classical_baselines.json/forecast_vs_oracle_evaluations`, `pair_id=pune_12x16_tight_monsoon`: fixed/forecast objective 27089.7557; oracle 27089.7773; regret 0.0216; oracle L1 difference 80 kg. |
| IV-A: 13 bits, Δ=40, 27 penalties, exact slack | `sanket_2026/results/03_qubo_verification.json/provenance`; `sanket_2026/scripts/03_qubo_verification.py`. Instance SHA-256: `35d3d4d025429235fb8761811806469a9e379a7625d1604feb947d7e23baf615`. |
| V-B: 11 full feasible states, 10 assignment vectors, utility 33.680657, 120 kg | `03_qubo_verification.json/enumeration`, original frozen scenario and CBC result. Bit order explicitly separated from Qiskit display. |
| Table III and Fig. 3 | `03_qubo_verification.json/qaoa/p1_multiseed` plus `p2_seed42`; do not append duplicated `p1_seed42`. CSV keeps every run, optimizer termination, time, frequencies and derived integer counts. Counts = round(saved frequency × saved shots). |
| p=1 aggregate events | Sum five runs: 50000 shots; assignment feasible 1128; encoding feasible 80; GS 7; optimal assignment irrespective of slack 89. These are separate events, not alternative names for success. |
| Initialization, statevector objective, sampling and timing | `03_qubo_verification.py::run_single_qaoa`: separate gamma/beta uniform draws; SciPy COBYLA; timer starts immediately before minimization, stops after final Aer counts. |
| V-C historical statistics | `research_revision/results/raw/qaoa_20seeds_20261105T111128Z.json`, original run records. `historical_recalculated.json` in this package recalculates mean/sample SD, gap, hit count and timing sensitivity. |
| Historical extraction cutoff and reconstruction caveat | `research_revision/scripts/05c_postprocess_distribution.py` (`MIN_PROB_CUTOFF=1e-6`); associated distribution audit and original 20-run evidence. Reconstruction is optimization rerunning, not original-angle replay. |
| Environment | `research_revision/results/raw/environment.json`, `qaoa_environment.json`; `03_qubo_verification.json/provenance`; `sanket_2026/docs/requirements_system_py313.txt` and `requirements_qaoa_py311.txt`. Hardware evidence records 16 logical CPUs, not CPU model/RAM. |
| Data provenance | `sanket_2026/data/scenarios/SCENARIOS_MANIFEST.json`, scenario JSONs, `data/assumptions/pune_operational_assumptions.json`, `docs/DATA_SOURCE_AUDIT.md`. Public geography/weather do not make assumed operations observed. |
| Integration scope | `research_revision/integration_verification/2026-11-11_final/LIVE_INTEGRATION_REPORT.md`. No smoke-test utility, runtime or benchmark value enters scientific tables. |

## External source verification

Bibliographic metadata checked against publisher/author sources on 2026-11-12:

1. UNEP: https://wedocs.unep.org/items/dbe2cd4c-8384-4636-8359-5847f42b9711
2. Blackburn/Scudder: https://doi.org/10.1111/j.1937-5956.2009.01016.x — corrected year, full title, volume and pages from the input candidate.
3. Phillips/Hoenigman/Higbee technical report: https://arxiv.org/abs/1108.5768 — cited as the 2011 report, not conflated with its later journal version.
4. PuLP: https://coin-or.github.io/pulp/ — current documentation citation does not replace recorded experimental versions.
5. CBC: https://github.com/coin-or/Cbc
6. Farhi/Goldstone/Gutmann: https://arxiv.org/abs/1411.4028
7. Lucas: https://doi.org/10.3389/fphy.2014.00005
8. Zhou et al.: https://doi.org/10.1103/PhysRevX.10.021067 — corrected author list, journal and article identifier.
9. Open-Meteo history: https://open-meteo.com/en/docs/historical-weather-api
10. Open-Meteo previous runs: https://open-meteo.com/en/docs/previous-runs-api
11. Hersbach et al.: https://doi.org/10.1002/qj.3803

References occur in first-citation order, 1–11. No unsupported runtime, field outcome, emissions reduction or quantum advantage claim is retained.
