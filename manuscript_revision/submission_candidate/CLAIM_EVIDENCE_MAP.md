# Claim-evidence map

| Manuscript claim | Evidence |
|---|---|
| 166 solver executions cover 15 instances and 53 instance-weather-oracle cases | `sanket_2026/results/02_classical_baselines.json`; `sanket_2026/docs/EVIDENCE_INDEX.md` |
| Canonical urgency ablation has no allocation shift | `manuscript_revision/tables/weather_pairs.csv`; `sanket_2026/results/02_classical_baselines.json` |
| Constructed bottleneck shifts 100 kg and increases distance-weighted allocation by 2,989.3601 kg km | `manuscript_revision/tables/weather_pairs.csv` |
| Capacity instance uses 13 qubits and 40 kg units | `sanket_2026/results/03_qubo_verification.json` |
| 11 encoding-valid states and 10 allocation-feasible vectors | `sanket_2026/docs/EVIDENCE_INDEX.md`; `sanket_2026/results/03_qubo_verification.json` |
| P=27 is sufficient for the verified instance and P2=0.5 is insufficient | `sanket_2026/results/03_qubo_verification.json` |
| Five p=1 runs produce 7 ground-state and 1,128 allocation-feasible observations | `tables/capacity_qaoa.csv`; `sanket_2026/docs/EVIDENCE_INDEX.md` |
| Operational data are semi-synthetic and ERA5 is post-event oracle data | `sanket_2026/docs/DATA_SOURCE_AUDIT.md`; `sanket_2026/docs/FINDINGS_REPORT.md` |

No manuscript claim is based on the one-qubit browser smoke test, obsolete runtime claims, or an inferred field outcome.
