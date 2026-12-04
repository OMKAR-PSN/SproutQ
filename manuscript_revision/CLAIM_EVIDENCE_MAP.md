# Claim–evidence map

All paths relative to project root. No experiments rerun.

| Claim | Raw evidence |
|---|---|
| 166 executions, 15 instances, 53 cases | sanket_2026/results/02_classical_baselines.json: results; counts independently recalculated by build_evidence.py |
| 33.680657 optimum; 120 kg CBC allocation | sanket_2026/results/03_qubo_verification.json: enumeration.ground_state_original_utility; cbc_verification.cbc_total_shipped_kg |
| 11 encoding states and 10 allocation vectors | same: enumeration.n_qubo_feasible_states and n_x_feasible_assignments |
| Seven ground-state observations and 1128 allocation-feasible observations | same: qaoa.p1_multiseed, sum shots × respective saved shot frequencies; do not count p1_seed42 duplicate |
| Bottleneck 100 kg perishable shift and 2989.3601 kg km additional transport | 02_classical_baselines.json: baseline_comparisons where instance=instance_bottleneck and comparison_type=heatwave_forecast_urgency_only_transit_fixed_1.0 |
| Canonical no allocation change | same array, instance=instance_4x4 and same comparison_type |
| Weather proxy equations | src/weather_service.py: calculate_weather_impact; src/classical_solver.py: calculate_edge_weights |
| Capacity QUBO research-only | sanket_2026/scripts/03_qubo_verification.py versus src/quantum_solver.py: build_qubo_capacity_constrained |

Historical numerical claims remain deliberately incomplete pending direct original-run statistics verification. Figures generated only from saved JSON fields. Changed-coefficient urgency scores are not claimed as policy improvements.
