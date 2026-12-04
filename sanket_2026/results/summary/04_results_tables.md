# SproutQ SANKET 2026 — Summary Results Tables

- **Generated programmatically by**: `sanket_2026/scripts/04_export_summary_tables.py`
- **Classical Baselines Source**: `sanket_2026/results/02_classical_baselines.json` (`run_utc`: `2026-11-10T19:10:09.003281+00:00`, `166` rows across `15` instances)
- **QUBO Verification Source**: `sanket_2026/results/03_qubo_verification.json` (`run_utc`: `2026-11-10T19:10:25.283013+00:00`, Qiskit `0.45.3` / Aer `0.13.3`)

> **Methodological Notices**:
> 1. **\*ORACLE runs (`is_oracle=True`)**: Marked `ORACLE*` — use ERA5 reanalysis meteorological values that are **UNAVAILABLE AT DECISION TIME** and serve strictly as post-event hindsight references.
> 2. **`UWDM PROXY` (`urgency_weighted_mass_PROXY`)**: Heuristic priority-weighted mass proxy computed from `classical_solver.calculate_edge_weights(..., weather=policy_or_eval_weather)['urgency']`. It is **NOT** a measurement of avoided food spoilage, CO2 reduction, or completed real-world deliveries.
> 3. **Continuous LP vs Binary Objective Scales**: Continuous LP maximizes `w_demand*kg + w_urgency*urgency*prio*kg - w_cost*0.1*dist*transit*kg` with fractional splitting and vehicle fleet cap against `min(demand, storage_capacity)`; atomic binary models maximize `w_demand*(quantity_kg/100) + w_urgency*urgency*prio - w_cost*0.1*dist*transit` per whole source. Compare shipped kg, capped demand satisfaction, and NGO overload alongside objective values.

## Table 1: Classical Model Comparison Across All 15 Instances (Canonical, Cat 2 Pune 4×4 & 12×16 + Delaware 10×10, Cat 3 Synthetic)

| Instance | Category / Split | Model / Baseline | ORACLE? | Obj Value | Shipped (kg) | Capped Dem% | Raw Dem% | Sup Util% | Hi-Perish (kg) | Overload (kg) | UWDM PROXY | Dist (km·kg) | RT (s) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `instance_4x4` | Canonical (canonical) | `lp_fixed_urgency_nominal` | No | 11288.21 | 535.0 | 93.9% | 93.9% | 100.0% | 425.0 | 0.0 | 454.17 | 5242.9 | 0.0907 |
| `instance_4x4` | Canonical (canonical) | `lp_weather_full_heatwave_forecast` | No | 11799.15 | 535.0 | 93.9% | 93.9% | 100.0% | 425.0 | 0.0 | 492.51 | 5242.9 | 0.0687 |
| `instance_4x4` | Canonical (canonical) | `binary_capacity_constrained_nominal` | No | 99.67 | 535.0 | 75.4% | 93.9% | 100.0% | 425.0 | 0.0 | 454.17 | 6039.9 | 0.1057 |
| `instance_4x4` | Canonical (canonical) | `binary_capacity_constrained_heatwave_forecast` | No | 104.24 | 535.0 | 75.4% | 93.9% | 100.0% | 425.0 | 0.0 | 492.51 | 6039.9 | 0.0848 |
| `instance_4x4` | Canonical (canonical) | `binary_separable_nominal` | No | 100.97 | 535.0 | 21.1% | 93.9% | 100.0% | 425.0 | 315.0 | 454.17 | 3939.8 | 0.0002 |
| `instance_4x4` | Canonical (canonical) | `greedy_nearest_recipient` | No | 8887.23 | 425.0 | 74.6% | 74.6% | 79.4% | 425.0 | 0.0 | 380.83 | 4554.7 | 0.0002 |
| `instance_4x4` | Canonical (canonical) | `greedy_expiry_priority` | No | 11239.78 | 535.0 | 93.9% | 93.9% | 100.0% | 425.0 | 0.0 | 454.17 | 5560.5 | 0.0002 |
| `instance_bottleneck` | Canonical (canonical) | `lp_fixed_urgency_nominal` | No | 1043.10 | 100.0 | 100.0% | 100.0% | 50.0% | 0.0 | 0.0 | 10.00 | 69.0 | 0.0976 |
| `instance_bottleneck` | Canonical (canonical) | `lp_weather_full_heatwave_forecast` | No | 1112.29 | 100.0 | 100.0% | 100.0% | 50.0% | 100.0 | 0.0 | 83.62 | 3058.3 | 0.0749 |
| `instance_bottleneck` | Canonical (canonical) | `binary_capacity_constrained_nominal` | No | 10.43 | 100.0 | 100.0% | 100.0% | 50.0% | 0.0 | 0.0 | 10.00 | 69.0 | 0.1539 |
| `instance_bottleneck` | Canonical (canonical) | `binary_capacity_constrained_heatwave_forecast` | No | 11.12 | 100.0 | 100.0% | 100.0% | 50.0% | 100.0 | 0.0 | 83.62 | 3058.3 | 0.1174 |
| `instance_bottleneck` | Canonical (canonical) | `binary_separable_nominal` | No | 20.50 | 200.0 | 100.0% | 200.0% | 100.0% | 100.0 | 100.0 | 72.50 | 3127.3 | 0.0001 |
| `instance_bottleneck` | Canonical (canonical) | `greedy_nearest_recipient` | No | 1006.67 | 100.0 | 100.0% | 100.0% | 50.0% | 100.0 | 0.0 | 62.50 | 3058.3 | 0.0002 |
| `instance_bottleneck` | Canonical (canonical) | `greedy_expiry_priority` | No | 1006.67 | 100.0 | 100.0% | 100.0% | 50.0% | 100.0 | 0.0 | 62.50 | 3058.3 | 0.0002 |
| `delaware_10x10_july_heat_forecast` | Category2_SemiSynthetic_SecondaryGeography (eval) | `lp_fixed_urgency_nominal` | No | 13192.49 | 700.0 | 73.7% | 73.7% | 73.7% | 615.0 | 0.0 | 545.10 | 6819.9 | 0.1824 |
| `delaware_10x10_july_heat_forecast` | Category2_SemiSynthetic_SecondaryGeography (eval) | `lp_weather_full` | No | 13875.77 | 700.0 | 73.7% | 73.7% | 73.7% | 615.0 | 0.0 | 606.99 | 6285.3 | 0.1290 |
| `delaware_10x10_july_heat_forecast` | Category2_SemiSynthetic_SecondaryGeography (eval) | `binary_capacity_constrained_nominal` | No | 27.99 | 155.0 | 16.3% | 16.3% | 16.3% | 0.0 | 0.0 | 79.90 | 2227.3 | 0.2316 |
| `delaware_10x10_july_heat_forecast` | Category2_SemiSynthetic_SecondaryGeography (eval) | `binary_capacity_constrained_weather` | No | 32.23 | 155.0 | 16.3% | 16.3% | 16.3% | 0.0 | 0.0 | 101.54 | 2227.3 | 0.2089 |
| `delaware_10x10_july_heat_forecast` | Category2_SemiSynthetic_SecondaryGeography (eval) | `binary_separable_nominal` | No | 174.19 | 950.0 | 50.0% | 100.0% | 100.0% | 615.0 | 585.0 | 610.17 | 7647.0 | 0.0006 |
| `delaware_10x10_july_heat_forecast` | Category2_SemiSynthetic_SecondaryGeography (eval) | `greedy_nearest_recipient` | No | 13078.51 | 695.0 | 73.2% | 73.2% | 73.2% | 615.0 | 0.0 | 543.44 | 6449.3 | 0.0031 |
| `delaware_10x10_july_heat_forecast` | Category2_SemiSynthetic_SecondaryGeography (eval) | `greedy_expiry_priority` | No | 11510.33 | 700.0 | 73.7% | 73.7% | 73.7% | 615.0 | 0.0 | 543.94 | 24578.0 | 0.0016 |
| `pune_12x16_tight_heatwave_forecast` | Category2_SemiSynthetic (eval) | `lp_fixed_urgency_nominal` | No | 26813.73 | 1325.0 | 68.1% | 68.1% | 82.8% | 1215.0 | 0.0 | 1090.57 | 8013.8 | 0.1429 |
| `pune_12x16_tight_heatwave_forecast` | Category2_SemiSynthetic (eval) | `lp_weather_full` | No | 28284.43 | 1325.0 | 68.1% | 68.1% | 82.8% | 1215.0 | 0.0 | 1211.66 | 8006.9 | 0.1187 |
| `pune_12x16_tight_heatwave_forecast` | Category2_SemiSynthetic (eval) | `binary_capacity_constrained_nominal` | No | 128.35 | 570.0 | 29.3% | 29.3% | 35.6% | 570.0 | 0.0 | 481.30 | 4646.5 | 0.1379 |
| `pune_12x16_tight_heatwave_forecast` | Category2_SemiSynthetic (eval) | `binary_capacity_constrained_weather` | No | 136.14 | 570.0 | 29.3% | 29.3% | 35.6% | 570.0 | 0.0 | 529.83 | 4646.5 | 0.2937 |
| `pune_12x16_tight_heatwave_forecast` | Category2_SemiSynthetic (eval) | `binary_separable_nominal` | No | 294.93 | 1600.0 | 32.1% | 82.3% | 100.0% | 1250.0 | 1160.0 | 1170.99 | 5212.1 | 0.0014 |
| `pune_12x16_tight_heatwave_forecast` | Category2_SemiSynthetic (eval) | `greedy_nearest_recipient` | No | 26368.72 | 1325.0 | 68.1% | 68.1% | 82.8% | 1185.0 | 0.0 | 1080.57 | 9586.2 | 0.0013 |
| `pune_12x16_tight_heatwave_forecast` | Category2_SemiSynthetic (eval) | `greedy_expiry_priority` | No | 26078.47 | 1305.0 | 67.1% | 67.1% | 81.6% | 1060.0 | 0.0 | 1033.28 | 8389.8 | 0.0013 |
| `pune_12x16_tight_monsoon_forecast` | Category2_SemiSynthetic (eval) | `lp_fixed_urgency_nominal` | No | 26813.73 | 1325.0 | 68.1% | 68.1% | 82.8% | 1215.0 | 0.0 | 1090.57 | 8013.8 | 0.1988 |
| `pune_12x16_tight_monsoon_forecast` | Category2_SemiSynthetic (eval) | `lp_weather_full` | No | 27494.94 | 1325.0 | 68.1% | 68.1% | 82.8% | 1215.0 | 0.0 | 1146.32 | 8013.8 | 0.2134 |
| `pune_12x16_tight_monsoon_forecast` | Category2_SemiSynthetic (eval) | `binary_capacity_constrained_nominal` | No | 128.35 | 570.0 | 29.3% | 29.3% | 35.6% | 570.0 | 0.0 | 481.30 | 4646.5 | 0.1489 |
| `pune_12x16_tight_monsoon_forecast` | Category2_SemiSynthetic (eval) | `binary_capacity_constrained_weather` | No | 132.02 | 570.0 | 29.3% | 29.3% | 35.6% | 570.0 | 0.0 | 504.16 | 4646.5 | 0.0906 |
| `pune_12x16_tight_monsoon_forecast` | Category2_SemiSynthetic (eval) | `binary_separable_nominal` | No | 294.93 | 1600.0 | 32.1% | 82.3% | 100.0% | 1250.0 | 1160.0 | 1170.99 | 5212.1 | 0.0030 |
| `pune_12x16_tight_monsoon_forecast` | Category2_SemiSynthetic (eval) | `greedy_nearest_recipient` | No | 26368.72 | 1325.0 | 68.1% | 68.1% | 82.8% | 1185.0 | 0.0 | 1080.57 | 9586.2 | 0.0090 |
| `pune_12x16_tight_monsoon_forecast` | Category2_SemiSynthetic (eval) | `greedy_expiry_priority` | No | 26078.47 | 1305.0 | 67.1% | 67.1% | 81.6% | 1060.0 | 0.0 | 1033.28 | 8389.8 | 0.0135 |
| `pune_12x16_tight_monsoon_oracle` | Category2_SemiSynthetic (eval) | `lp_fixed_urgency_nominal` | No | 26813.73 | 1325.0 | 68.1% | 68.1% | 82.8% | 1215.0 | 0.0 | 1090.57 | 8013.8 | 0.0878 |
| `pune_12x16_tight_monsoon_oracle` | Category2_SemiSynthetic (eval) | `lp_weather_full` | ORACLE* | 27089.78 | 1325.0 | 68.1% | 68.1% | 82.8% | 1215.0 | 0.0 | 1130.16 | 8006.9 | 0.2417 |
| `pune_12x16_tight_monsoon_oracle` | Category2_SemiSynthetic (eval) | `binary_capacity_constrained_nominal` | No | 128.35 | 570.0 | 29.3% | 29.3% | 35.6% | 570.0 | 0.0 | 481.30 | 4646.5 | 0.2144 |
| `pune_12x16_tight_monsoon_oracle` | Category2_SemiSynthetic (eval) | `binary_capacity_constrained_weather` | ORACLE* | 129.82 | 570.0 | 29.3% | 29.3% | 35.6% | 570.0 | 0.0 | 497.61 | 4646.5 | 0.1028 |
| `pune_12x16_tight_monsoon_oracle` | Category2_SemiSynthetic (eval) | `binary_separable_nominal` | No | 294.93 | 1600.0 | 32.1% | 82.3% | 100.0% | 1250.0 | 1160.0 | 1170.99 | 5212.1 | 0.0011 |
| `pune_12x16_tight_monsoon_oracle` | Category2_SemiSynthetic (eval) | `greedy_nearest_recipient` | No | 26368.72 | 1325.0 | 68.1% | 68.1% | 82.8% | 1185.0 | 0.0 | 1080.57 | 9586.2 | 0.0060 |
| `pune_12x16_tight_monsoon_oracle` | Category2_SemiSynthetic (eval) | `greedy_expiry_priority` | No | 26078.47 | 1305.0 | 67.1% | 67.1% | 81.6% | 1060.0 | 0.0 | 1033.28 | 8389.8 | 0.0046 |
| `pune_cool_neutral` | Category2_SemiSynthetic (dev) | `lp_fixed_urgency_nominal` | No | 11288.21 | 535.0 | 93.9% | 93.9% | 100.0% | 425.0 | 0.0 | 454.17 | 5242.9 | 0.0909 |
| `pune_cool_neutral` | Category2_SemiSynthetic (dev) | `lp_weather_full` | No | 11296.45 | 535.0 | 93.9% | 93.9% | 100.0% | 425.0 | 0.0 | 454.77 | 5242.9 | 0.0440 |
| `pune_cool_neutral` | Category2_SemiSynthetic (dev) | `binary_capacity_constrained_nominal` | No | 99.67 | 535.0 | 75.4% | 93.9% | 100.0% | 425.0 | 0.0 | 454.17 | 6039.9 | 0.0343 |
| `pune_cool_neutral` | Category2_SemiSynthetic (dev) | `binary_capacity_constrained_weather` | No | 99.74 | 535.0 | 75.4% | 93.9% | 100.0% | 425.0 | 0.0 | 454.77 | 6039.9 | 0.0604 |
| `pune_cool_neutral` | Category2_SemiSynthetic (dev) | `binary_separable_nominal` | No | 100.97 | 535.0 | 21.1% | 93.9% | 100.0% | 425.0 | 315.0 | 454.17 | 3939.8 | 0.0003 |
| `pune_cool_neutral` | Category2_SemiSynthetic (dev) | `greedy_nearest_recipient` | No | 8887.23 | 425.0 | 74.6% | 74.6% | 79.4% | 425.0 | 0.0 | 380.83 | 4554.7 | 0.0004 |
| `pune_cool_neutral` | Category2_SemiSynthetic (dev) | `greedy_expiry_priority` | No | 11239.78 | 535.0 | 93.9% | 93.9% | 100.0% | 425.0 | 0.0 | 454.17 | 5560.5 | 0.0004 |
| `pune_heatwave_forecast` | Category2_SemiSynthetic (eval) | `lp_fixed_urgency_nominal` | No | 11288.21 | 535.0 | 93.9% | 93.9% | 100.0% | 425.0 | 0.0 | 454.17 | 5242.9 | 0.0409 |
| `pune_heatwave_forecast` | Category2_SemiSynthetic (eval) | `lp_weather_full` | No | 11799.15 | 535.0 | 93.9% | 93.9% | 100.0% | 425.0 | 0.0 | 492.51 | 5242.9 | 0.0324 |
| `pune_heatwave_forecast` | Category2_SemiSynthetic (eval) | `binary_capacity_constrained_nominal` | No | 99.67 | 535.0 | 75.4% | 93.9% | 100.0% | 425.0 | 0.0 | 454.17 | 6039.9 | 0.0818 |
| `pune_heatwave_forecast` | Category2_SemiSynthetic (eval) | `binary_capacity_constrained_weather` | No | 104.24 | 535.0 | 75.4% | 93.9% | 100.0% | 425.0 | 0.0 | 492.51 | 6039.9 | 0.1148 |
| `pune_heatwave_forecast` | Category2_SemiSynthetic (eval) | `binary_separable_nominal` | No | 100.97 | 535.0 | 21.1% | 93.9% | 100.0% | 425.0 | 315.0 | 454.17 | 3939.8 | 0.0003 |
| `pune_heatwave_forecast` | Category2_SemiSynthetic (eval) | `greedy_nearest_recipient` | No | 8887.23 | 425.0 | 74.6% | 74.6% | 79.4% | 425.0 | 0.0 | 380.83 | 4554.7 | 0.0006 |
| `pune_heatwave_forecast` | Category2_SemiSynthetic (eval) | `greedy_expiry_priority` | No | 11239.78 | 535.0 | 93.9% | 93.9% | 100.0% | 425.0 | 0.0 | 454.17 | 5560.5 | 0.0005 |
| `pune_heatwave_oracle` | Category2_SemiSynthetic (eval) | `lp_fixed_urgency_nominal` | No | 11288.21 | 535.0 | 93.9% | 93.9% | 100.0% | 425.0 | 0.0 | 454.17 | 5242.9 | 0.2312 |
| `pune_heatwave_oracle` | Category2_SemiSynthetic (eval) | `lp_weather_full` | ORACLE* | 11806.78 | 535.0 | 93.9% | 93.9% | 100.0% | 425.0 | 0.0 | 493.11 | 5242.9 | 0.0530 |
| `pune_heatwave_oracle` | Category2_SemiSynthetic (eval) | `binary_capacity_constrained_nominal` | No | 99.67 | 535.0 | 75.4% | 93.9% | 100.0% | 425.0 | 0.0 | 454.17 | 6039.9 | 0.1222 |
| `pune_heatwave_oracle` | Category2_SemiSynthetic (eval) | `binary_capacity_constrained_weather` | ORACLE* | 104.31 | 535.0 | 75.4% | 93.9% | 100.0% | 425.0 | 0.0 | 493.11 | 6039.9 | 0.1352 |
| `pune_heatwave_oracle` | Category2_SemiSynthetic (eval) | `binary_separable_nominal` | No | 100.97 | 535.0 | 21.1% | 93.9% | 100.0% | 425.0 | 315.0 | 454.17 | 3939.8 | 0.0003 |
| `pune_heatwave_oracle` | Category2_SemiSynthetic (eval) | `greedy_nearest_recipient` | No | 8887.23 | 425.0 | 74.6% | 74.6% | 79.4% | 425.0 | 0.0 | 380.83 | 4554.7 | 0.0004 |
| `pune_heatwave_oracle` | Category2_SemiSynthetic (eval) | `greedy_expiry_priority` | No | 11239.78 | 535.0 | 93.9% | 93.9% | 100.0% | 425.0 | 0.0 | 454.17 | 5560.5 | 0.0004 |
| `pune_humid_monsoon_end` | Category2_SemiSynthetic (dev) | `lp_fixed_urgency_nominal` | No | 11288.21 | 535.0 | 93.9% | 93.9% | 100.0% | 425.0 | 0.0 | 454.17 | 5242.9 | 0.0773 |
| `pune_humid_monsoon_end` | Category2_SemiSynthetic (dev) | `lp_weather_full` | No | 11418.28 | 535.0 | 93.9% | 93.9% | 100.0% | 425.0 | 0.0 | 464.11 | 5242.9 | 0.1762 |
| `pune_humid_monsoon_end` | Category2_SemiSynthetic (dev) | `binary_capacity_constrained_nominal` | No | 99.67 | 535.0 | 75.4% | 93.9% | 100.0% | 425.0 | 0.0 | 454.17 | 6039.9 | 0.0808 |
| `pune_humid_monsoon_end` | Category2_SemiSynthetic (dev) | `binary_capacity_constrained_weather` | No | 100.80 | 535.0 | 75.4% | 93.9% | 100.0% | 425.0 | 0.0 | 464.11 | 6039.9 | 0.0805 |
| `pune_humid_monsoon_end` | Category2_SemiSynthetic (dev) | `binary_separable_nominal` | No | 100.97 | 535.0 | 21.1% | 93.9% | 100.0% | 425.0 | 315.0 | 454.17 | 3939.8 | 0.0002 |
| `pune_humid_monsoon_end` | Category2_SemiSynthetic (dev) | `greedy_nearest_recipient` | No | 8887.23 | 425.0 | 74.6% | 74.6% | 79.4% | 425.0 | 0.0 | 380.83 | 4554.7 | 0.0003 |
| `pune_humid_monsoon_end` | Category2_SemiSynthetic (dev) | `greedy_expiry_priority` | No | 11239.78 | 535.0 | 93.9% | 93.9% | 100.0% | 425.0 | 0.0 | 454.17 | 5560.5 | 0.0003 |
| `pune_monsoon_forecast` | Category2_SemiSynthetic (eval) | `lp_fixed_urgency_nominal` | No | 11288.21 | 535.0 | 93.9% | 93.9% | 100.0% | 425.0 | 0.0 | 454.17 | 5242.9 | 0.0291 |
| `pune_monsoon_forecast` | Category2_SemiSynthetic (eval) | `lp_weather_full` | No | 11520.66 | 535.0 | 93.9% | 93.9% | 100.0% | 425.0 | 0.0 | 471.33 | 5242.9 | 0.0574 |
| `pune_monsoon_forecast` | Category2_SemiSynthetic (eval) | `binary_capacity_constrained_nominal` | No | 99.67 | 535.0 | 75.4% | 93.9% | 100.0% | 425.0 | 0.0 | 454.17 | 6039.9 | 0.0701 |
| `pune_monsoon_forecast` | Category2_SemiSynthetic (eval) | `binary_capacity_constrained_weather` | No | 101.69 | 535.0 | 75.4% | 93.9% | 100.0% | 425.0 | 0.0 | 471.33 | 6039.9 | 0.0410 |
| `pune_monsoon_forecast` | Category2_SemiSynthetic (eval) | `binary_separable_nominal` | No | 100.97 | 535.0 | 21.1% | 93.9% | 100.0% | 425.0 | 315.0 | 454.17 | 3939.8 | 0.0003 |
| `pune_monsoon_forecast` | Category2_SemiSynthetic (eval) | `greedy_nearest_recipient` | No | 8887.23 | 425.0 | 74.6% | 74.6% | 79.4% | 425.0 | 0.0 | 380.83 | 4554.7 | 0.0006 |
| `pune_monsoon_forecast` | Category2_SemiSynthetic (eval) | `greedy_expiry_priority` | No | 11239.78 | 535.0 | 93.9% | 93.9% | 100.0% | 425.0 | 0.0 | 454.17 | 5560.5 | 0.0006 |
| `pune_monsoon_oracle` | Category2_SemiSynthetic (eval) | `lp_fixed_urgency_nominal` | No | 11288.21 | 535.0 | 93.9% | 93.9% | 100.0% | 425.0 | 0.0 | 454.17 | 5242.9 | 0.0389 |
| `pune_monsoon_oracle` | Category2_SemiSynthetic (eval) | `lp_weather_full` | ORACLE* | 11316.68 | 535.0 | 93.9% | 93.9% | 100.0% | 425.0 | 0.0 | 466.29 | 5242.9 | 0.0291 |
| `pune_monsoon_oracle` | Category2_SemiSynthetic (eval) | `binary_capacity_constrained_nominal` | No | 99.67 | 535.0 | 75.4% | 93.9% | 100.0% | 425.0 | 0.0 | 454.17 | 6039.9 | 0.0582 |
| `pune_monsoon_oracle` | Category2_SemiSynthetic (eval) | `binary_capacity_constrained_weather` | ORACLE* | 100.06 | 535.0 | 75.4% | 93.9% | 100.0% | 425.0 | 0.0 | 466.29 | 6039.9 | 0.0836 |
| `pune_monsoon_oracle` | Category2_SemiSynthetic (eval) | `binary_separable_nominal` | No | 100.97 | 535.0 | 21.1% | 93.9% | 100.0% | 425.0 | 315.0 | 454.17 | 3939.8 | 0.0003 |
| `pune_monsoon_oracle` | Category2_SemiSynthetic (eval) | `greedy_nearest_recipient` | No | 8887.23 | 425.0 | 74.6% | 74.6% | 79.4% | 425.0 | 0.0 | 380.83 | 4554.7 | 0.0003 |
| `pune_monsoon_oracle` | Category2_SemiSynthetic (eval) | `greedy_expiry_priority` | No | 11239.78 | 535.0 | 93.9% | 93.9% | 100.0% | 425.0 | 0.0 | 454.17 | 5560.5 | 0.0003 |
| `synth_capacity_binding_small` | Category3_Synthetic (qubo_verification) | `lp_fixed_urgency_nominal` | No | 3194.55 | 160.0 | 100.0% | 100.0% | 80.0% | 160.0 | 0.0 | 145.00 | 408.6 | 0.1115 |
| `synth_capacity_binding_small` | Category3_Synthetic (qubo_verification) | `lp_weather_full_heatwave_forecast` | No | 3287.27 | 160.0 | 100.0% | 100.0% | 80.0% | 160.0 | 0.0 | 153.45 | 408.6 | 0.0627 |
| `synth_capacity_binding_small` | Category3_Synthetic (qubo_verification) | `binary_capacity_constrained_nominal` | No | 33.68 | 120.0 | 75.0% | 75.0% | 60.0% | 120.0 | 0.0 | 109.17 | 554.5 | 0.0627 |
| `synth_capacity_binding_small` | Category3_Synthetic (qubo_verification) | `binary_capacity_constrained_heatwave_forecast` | No | 34.94 | 120.0 | 75.0% | 75.0% | 60.0% | 120.0 | 0.0 | 115.27 | 554.5 | 0.1426 |
| `synth_capacity_binding_small` | Category3_Synthetic (qubo_verification) | `binary_separable_nominal` | No | 59.39 | 200.0 | 50.0% | 125.0% | 100.0% | 200.0 | 120.0 | 180.83 | 1014.2 | 0.0003 |
| `synth_capacity_binding_small` | Category3_Synthetic (qubo_verification) | `greedy_nearest_recipient` | No | 3194.55 | 160.0 | 100.0% | 100.0% | 80.0% | 160.0 | 0.0 | 145.00 | 408.6 | 0.0002 |
| `synth_capacity_binding_small` | Category3_Synthetic (qubo_verification) | `greedy_expiry_priority` | No | 3194.55 | 160.0 | 100.0% | 100.0% | 80.0% | 160.0 | 0.0 | 145.00 | 408.6 | 0.0004 |
| `synth_no_weather_effect` | Category3_Synthetic (dev) | `lp_fixed_urgency_nominal` | No | 3374.11 | 320.0 | 100.0% | 100.0% | 80.0% | 0.0 | 0.0 | 32.00 | 1858.9 | 0.1024 |
| `synth_no_weather_effect` | Category3_Synthetic (dev) | `lp_weather_full_heatwave_forecast` | No | 3374.11 | 320.0 | 100.0% | 100.0% | 80.0% | 0.0 | 0.0 | 32.00 | 1858.9 | 0.0459 |
| `synth_no_weather_effect` | Category3_Synthetic (dev) | `binary_capacity_constrained_nominal` | No | 41.33 | 400.0 | 100.0% | 125.0% | 100.0% | 0.0 | 0.0 | 40.00 | 3173.1 | 0.1680 |
| `synth_no_weather_effect` | Category3_Synthetic (dev) | `binary_capacity_constrained_heatwave_forecast` | No | 41.33 | 400.0 | 100.0% | 125.0% | 100.0% | 0.0 | 0.0 | 40.00 | 3173.1 | 0.0584 |
| `synth_no_weather_effect` | Category3_Synthetic (dev) | `binary_separable_nominal` | No | 43.58 | 400.0 | 50.0% | 125.0% | 100.0% | 0.0 | 180.0 | 40.00 | 1918.6 | 0.0004 |
| `synth_no_weather_effect` | Category3_Synthetic (dev) | `greedy_nearest_recipient` | No | 3212.52 | 320.0 | 100.0% | 100.0% | 80.0% | 0.0 | 0.0 | 32.00 | 3474.8 | 0.0009 |
| `synth_no_weather_effect` | Category3_Synthetic (dev) | `greedy_expiry_priority` | No | 3212.52 | 320.0 | 100.0% | 100.0% | 80.0% | 0.0 | 0.0 | 32.00 | 3474.8 | 0.0003 |
| `synth_scarcity_high` | Category3_Synthetic (eval) | `lp_fixed_urgency_nominal` | No | 3688.15 | 160.0 | 40.0% | 40.0% | 100.0% | 160.0 | 0.0 | 146.67 | 1118.5 | 0.0542 |
| `synth_scarcity_high` | Category3_Synthetic (eval) | `lp_weather_full_heatwave_forecast` | No | 3800.81 | 160.0 | 40.0% | 40.0% | 100.0% | 160.0 | 0.0 | 154.18 | 1118.5 | 0.0337 |
| `synth_scarcity_high` | Category3_Synthetic (eval) | `binary_capacity_constrained_nominal` | No | 68.24 | 160.0 | 35.0% | 40.0% | 100.0% | 160.0 | 0.0 | 146.67 | 1102.7 | 0.0520 |
| `synth_scarcity_high` | Category3_Synthetic (eval) | `binary_capacity_constrained_heatwave_forecast` | No | 71.06 | 160.0 | 35.0% | 40.0% | 100.0% | 160.0 | 0.0 | 154.18 | 1102.7 | 0.0461 |
| `synth_scarcity_high` | Category3_Synthetic (eval) | `binary_separable_nominal` | No | 68.32 | 160.0 | 25.0% | 40.0% | 100.0% | 160.0 | 40.0 | 146.67 | 1072.7 | 0.0002 |
| `synth_scarcity_high` | Category3_Synthetic (eval) | `greedy_nearest_recipient` | No | 3533.76 | 160.0 | 40.0% | 40.0% | 100.0% | 160.0 | 0.0 | 146.67 | 829.1 | 0.0004 |
| `synth_scarcity_high` | Category3_Synthetic (eval) | `greedy_expiry_priority` | No | 3683.57 | 160.0 | 40.0% | 40.0% | 100.0% | 160.0 | 0.0 | 146.67 | 1164.3 | 0.0001 |

_Table 1 row count: 105 rows. `Capped Dem%` = `sum_j min(demand_j, recv_j) / total_demand * 100`; `Raw Dem%` = `total_shipped_kg / total_demand * 100`; `Overload (kg)` = `sum_j max(0, recv_j - storage_capacity_j)`. Simulated allocations are solver outputs, not completed deliveries._

## Table 2: Weather Urgency & Transit Friction Ablation (Continuous LP)

| Instance | Baseline | Weather (spoil, trans) | ORACLE? | LP Obj | Shipped (kg) | Hi-Perish (kg) | All-Perish (kg) | UWDM PROXY | Dist (km·kg) | L1 Δ vs Fixed (kg) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `instance_4x4` | `lp_no_urgency` | (1.00, 1.00) | No | 4858.14 | 535.0 | 425.0 | 535.0 | 454.17 | 4918.6 | — |
| `instance_4x4` | `lp_fixed_urgency_nominal` | (1.00, 1.00) | No | 11288.21 | 535.0 | 425.0 | 535.0 | 454.17 | 5242.9 | 0.0 |
| `instance_4x4` | `lp_weather_urgency_only_heatwave_forecast` | (2.29, 1.00) | No | 11799.15 | 535.0 | 425.0 | 535.0 | 492.51 | 5242.9 | 0.0 |
| `instance_4x4` | `lp_weather_full_heatwave_forecast` | (2.29, 1.00) | No | 11799.15 | 535.0 | 425.0 | 535.0 | 492.51 | 5242.9 | 0.0 |
| `instance_4x4` | `lp_weather_urgency_only_monsoon_forecast` | (1.37, 1.00) | No | 11520.66 | 535.0 | 425.0 | 535.0 | 471.33 | 5242.9 | 0.0 |
| `instance_4x4` | `lp_weather_full_monsoon_forecast` | (1.37, 1.00) | No | 11520.66 | 535.0 | 425.0 | 535.0 | 471.33 | 5242.9 | 0.0 |
| `instance_4x4` | `lp_weather_urgency_only_monsoon_oracle` | (1.24, 1.00) | ORACLE* | 11452.99 | 535.0 | 425.0 | 535.0 | 466.29 | 5242.9 | 0.0 |
| `instance_4x4` | `lp_weather_full_monsoon_oracle` | (1.24, 1.26) | ORACLE* | 11316.68 | 535.0 | 425.0 | 535.0 | 466.29 | 5242.9 | 0.0 |
| `instance_bottleneck` | `lp_no_urgency` | (1.00, 1.00) | No | 993.10 | 100.0 | 0.0 | 0.0 | 10.00 | 69.0 | — |
| `instance_bottleneck` | `lp_fixed_urgency_nominal` | (1.00, 1.00) | No | 1043.10 | 100.0 | 0.0 | 0.0 | 10.00 | 69.0 | 0.0 |
| `instance_bottleneck` | `lp_weather_urgency_only_heatwave_forecast` | (2.29, 1.00) | No | 1112.29 | 100.0 | 100.0 | 100.0 | 83.62 | 3058.3 | 200.0 |
| `instance_bottleneck` | `lp_weather_full_heatwave_forecast` | (2.29, 1.00) | No | 1112.29 | 100.0 | 100.0 | 100.0 | 83.62 | 3058.3 | 200.0 |
| `instance_bottleneck` | `lp_weather_urgency_only_monsoon_forecast` | (1.37, 1.00) | No | 1057.31 | 100.0 | 100.0 | 100.0 | 72.63 | 3058.3 | 200.0 |
| `instance_bottleneck` | `lp_weather_full_monsoon_forecast` | (1.37, 1.00) | No | 1057.31 | 100.0 | 100.0 | 100.0 | 72.63 | 3058.3 | 200.0 |
| `instance_bottleneck` | `lp_weather_urgency_only_monsoon_oracle` | (1.24, 1.00) | ORACLE* | 1043.10 | 100.0 | 0.0 | 0.0 | 10.00 | 69.0 | 0.0 |
| `instance_bottleneck` | `lp_weather_full_monsoon_oracle` | (1.24, 1.26) | ORACLE* | 1041.31 | 100.0 | 0.0 | 0.0 | 10.00 | 69.0 | 0.0 |
| `delaware_10x10_july_heat_forecast` | `lp_no_urgency` | (1.00, 1.00) | No | 6428.01 | 700.0 | 525.0 | 700.0 | 493.54 | 5719.9 | — |
| `delaware_10x10_july_heat_forecast` | `lp_fixed_urgency_nominal` | (1.00, 1.00) | No | 13192.49 | 700.0 | 615.0 | 700.0 | 545.10 | 6819.9 | 0.0 |
| `delaware_10x10_july_heat_forecast` | `lp_weather_urgency_only` | (1.84, 1.00) | No | 13875.77 | 700.0 | 615.0 | 700.0 | 606.99 | 6285.3 | 280.0 |
| `delaware_10x10_july_heat_forecast` | `lp_weather_full` | (1.84, 1.00) | No | 13875.77 | 700.0 | 615.0 | 700.0 | 606.99 | 6285.3 | 280.0 |
| `pune_12x16_tight_heatwave_forecast` | `lp_no_urgency` | (1.00, 1.00) | No | 12629.39 | 1325.0 | 975.0 | 1325.0 | 934.64 | 6206.1 | — |
| `pune_12x16_tight_heatwave_forecast` | `lp_fixed_urgency_nominal` | (1.00, 1.00) | No | 26813.73 | 1325.0 | 1215.0 | 1325.0 | 1090.57 | 8013.8 | 0.0 |
| `pune_12x16_tight_heatwave_forecast` | `lp_weather_urgency_only` | (2.29, 1.00) | No | 28284.43 | 1325.0 | 1215.0 | 1325.0 | 1211.66 | 8006.9 | 80.0 |
| `pune_12x16_tight_heatwave_forecast` | `lp_weather_full` | (2.29, 1.00) | No | 28284.43 | 1325.0 | 1215.0 | 1325.0 | 1211.66 | 8006.9 | 80.0 |
| `pune_12x16_tight_monsoon_forecast` | `lp_no_urgency` | (1.00, 1.00) | No | 12629.39 | 1325.0 | 975.0 | 1325.0 | 934.64 | 6206.1 | — |
| `pune_12x16_tight_monsoon_forecast` | `lp_fixed_urgency_nominal` | (1.00, 1.00) | No | 26813.73 | 1325.0 | 1215.0 | 1325.0 | 1090.57 | 8013.8 | 0.0 |
| `pune_12x16_tight_monsoon_forecast` | `lp_weather_urgency_only` | (1.37, 1.00) | No | 27494.94 | 1325.0 | 1215.0 | 1325.0 | 1146.32 | 8013.8 | 0.0 |
| `pune_12x16_tight_monsoon_forecast` | `lp_weather_full` | (1.37, 1.00) | No | 27494.94 | 1325.0 | 1215.0 | 1325.0 | 1146.32 | 8013.8 | 0.0 |
| `pune_12x16_tight_monsoon_oracle` | `lp_no_urgency` | (1.00, 1.00) | No | 12629.39 | 1325.0 | 975.0 | 1325.0 | 934.64 | 6206.1 | — |
| `pune_12x16_tight_monsoon_oracle` | `lp_fixed_urgency_nominal` | (1.00, 1.00) | No | 26813.73 | 1325.0 | 1215.0 | 1325.0 | 1090.57 | 8013.8 | 0.0 |
| `pune_12x16_tight_monsoon_oracle` | `lp_weather_urgency_only` | (1.24, 1.00) | ORACLE* | 27298.11 | 1325.0 | 1215.0 | 1325.0 | 1130.16 | 8013.8 | 0.0 |
| `pune_12x16_tight_monsoon_oracle` | `lp_weather_full` | (1.24, 1.26) | ORACLE* | 27089.78 | 1325.0 | 1215.0 | 1325.0 | 1130.16 | 8006.9 | 80.0 |
| `pune_cool_neutral` | `lp_no_urgency` | (1.00, 1.00) | No | 4858.14 | 535.0 | 425.0 | 535.0 | 454.17 | 4918.6 | — |
| `pune_cool_neutral` | `lp_fixed_urgency_nominal` | (1.00, 1.00) | No | 11288.21 | 535.0 | 425.0 | 535.0 | 454.17 | 5242.9 | 0.0 |
| `pune_cool_neutral` | `lp_weather_urgency_only` | (1.01, 1.00) | No | 11296.45 | 535.0 | 425.0 | 535.0 | 454.77 | 5242.9 | 0.0 |
| `pune_cool_neutral` | `lp_weather_full` | (1.01, 1.00) | No | 11296.45 | 535.0 | 425.0 | 535.0 | 454.77 | 5242.9 | 0.0 |
| `pune_heatwave_forecast` | `lp_no_urgency` | (1.00, 1.00) | No | 4858.14 | 535.0 | 425.0 | 535.0 | 454.17 | 4918.6 | — |
| `pune_heatwave_forecast` | `lp_fixed_urgency_nominal` | (1.00, 1.00) | No | 11288.21 | 535.0 | 425.0 | 535.0 | 454.17 | 5242.9 | 0.0 |
| `pune_heatwave_forecast` | `lp_weather_urgency_only` | (2.29, 1.00) | No | 11799.15 | 535.0 | 425.0 | 535.0 | 492.51 | 5242.9 | 0.0 |
| `pune_heatwave_forecast` | `lp_weather_full` | (2.29, 1.00) | No | 11799.15 | 535.0 | 425.0 | 535.0 | 492.51 | 5242.9 | 0.0 |
| `pune_heatwave_oracle` | `lp_no_urgency` | (1.00, 1.00) | No | 4858.14 | 535.0 | 425.0 | 535.0 | 454.17 | 4918.6 | — |
| `pune_heatwave_oracle` | `lp_fixed_urgency_nominal` | (1.00, 1.00) | No | 11288.21 | 535.0 | 425.0 | 535.0 | 454.17 | 5242.9 | 0.0 |
| `pune_heatwave_oracle` | `lp_weather_urgency_only` | (2.33, 1.00) | ORACLE* | 11806.78 | 535.0 | 425.0 | 535.0 | 493.11 | 5242.9 | 0.0 |
| `pune_heatwave_oracle` | `lp_weather_full` | (2.33, 1.00) | ORACLE* | 11806.78 | 535.0 | 425.0 | 535.0 | 493.11 | 5242.9 | 0.0 |
| `pune_humid_monsoon_end` | `lp_no_urgency` | (1.00, 1.00) | No | 4858.14 | 535.0 | 425.0 | 535.0 | 454.17 | 4918.6 | — |
| `pune_humid_monsoon_end` | `lp_fixed_urgency_nominal` | (1.00, 1.00) | No | 11288.21 | 535.0 | 425.0 | 535.0 | 454.17 | 5242.9 | 0.0 |
| `pune_humid_monsoon_end` | `lp_weather_urgency_only` | (1.19, 1.00) | No | 11423.53 | 535.0 | 425.0 | 535.0 | 464.11 | 5242.9 | 0.0 |
| `pune_humid_monsoon_end` | `lp_weather_full` | (1.19, 1.01) | No | 11418.28 | 535.0 | 425.0 | 535.0 | 464.11 | 5242.9 | 0.0 |
| `pune_monsoon_forecast` | `lp_no_urgency` | (1.00, 1.00) | No | 4858.14 | 535.0 | 425.0 | 535.0 | 454.17 | 4918.6 | — |
| `pune_monsoon_forecast` | `lp_fixed_urgency_nominal` | (1.00, 1.00) | No | 11288.21 | 535.0 | 425.0 | 535.0 | 454.17 | 5242.9 | 0.0 |
| `pune_monsoon_forecast` | `lp_weather_urgency_only` | (1.37, 1.00) | No | 11520.66 | 535.0 | 425.0 | 535.0 | 471.33 | 5242.9 | 0.0 |
| `pune_monsoon_forecast` | `lp_weather_full` | (1.37, 1.00) | No | 11520.66 | 535.0 | 425.0 | 535.0 | 471.33 | 5242.9 | 0.0 |
| `pune_monsoon_oracle` | `lp_no_urgency` | (1.00, 1.00) | No | 4858.14 | 535.0 | 425.0 | 535.0 | 454.17 | 4918.6 | — |
| `pune_monsoon_oracle` | `lp_fixed_urgency_nominal` | (1.00, 1.00) | No | 11288.21 | 535.0 | 425.0 | 535.0 | 454.17 | 5242.9 | 0.0 |
| `pune_monsoon_oracle` | `lp_weather_urgency_only` | (1.24, 1.00) | ORACLE* | 11452.99 | 535.0 | 425.0 | 535.0 | 466.29 | 5242.9 | 0.0 |
| `pune_monsoon_oracle` | `lp_weather_full` | (1.24, 1.26) | ORACLE* | 11316.68 | 535.0 | 425.0 | 535.0 | 466.29 | 5242.9 | 0.0 |
| `synth_capacity_binding_small` | `lp_no_urgency` | (1.00, 1.00) | No | 1559.14 | 160.0 | 160.0 | 160.0 | 145.00 | 408.6 | — |
| `synth_capacity_binding_small` | `lp_fixed_urgency_nominal` | (1.00, 1.00) | No | 3194.55 | 160.0 | 160.0 | 160.0 | 145.00 | 408.6 | 0.0 |
| `synth_capacity_binding_small` | `lp_weather_urgency_only_heatwave_forecast` | (2.29, 1.00) | No | 3287.27 | 160.0 | 160.0 | 160.0 | 153.45 | 408.6 | 0.0 |
| `synth_capacity_binding_small` | `lp_weather_full_heatwave_forecast` | (2.29, 1.00) | No | 3287.27 | 160.0 | 160.0 | 160.0 | 153.45 | 408.6 | 0.0 |
| `synth_no_weather_effect` | `lp_no_urgency` | (1.00, 1.00) | No | 3014.11 | 320.0 | 0.0 | 0.0 | 32.00 | 1858.9 | — |
| `synth_no_weather_effect` | `lp_fixed_urgency_nominal` | (1.00, 1.00) | No | 3374.11 | 320.0 | 0.0 | 0.0 | 32.00 | 1858.9 | 0.0 |
| `synth_no_weather_effect` | `lp_weather_urgency_only_heatwave_forecast` | (2.29, 1.00) | No | 3374.11 | 320.0 | 0.0 | 0.0 | 32.00 | 1858.9 | 0.0 |
| `synth_no_weather_effect` | `lp_weather_full_heatwave_forecast` | (2.29, 1.00) | No | 3374.11 | 320.0 | 0.0 | 0.0 | 32.00 | 1858.9 | 0.0 |
| `synth_scarcity_high` | `lp_no_urgency` | (1.00, 1.00) | No | 1521.67 | 160.0 | 160.0 | 160.0 | 146.67 | 783.3 | — |
| `synth_scarcity_high` | `lp_fixed_urgency_nominal` | (1.00, 1.00) | No | 3688.15 | 160.0 | 160.0 | 160.0 | 146.67 | 1118.5 | 0.0 |
| `synth_scarcity_high` | `lp_weather_urgency_only_heatwave_forecast` | (2.29, 1.00) | No | 3800.81 | 160.0 | 160.0 | 160.0 | 154.18 | 1118.5 | 0.0 |
| `synth_scarcity_high` | `lp_weather_full_heatwave_forecast` | (2.29, 1.00) | No | 3800.81 | 160.0 | 160.0 | 160.0 | 154.18 | 1118.5 | 0.0 |

_Table 2 row count: 68 rows. `lp_weather_urgency_only*` holds `transit_delay_multiplier=1.00` fixed so only biological spoilage urgency varies relative to `lp_fixed_urgency_nominal`. `ORACLE*` rows use ERA5 reanalysis unavailable at decision time._

## Table 3: Paired Forecast-vs-Oracle Evaluation Under Realized ERA5 Weather

| Pair ID | Forecast (T, RH, P) -> (spoil, trans) | Realized ERA5* (T, RH, P) -> (spoil, trans) | Policy | ORACLE? | Realized LP Obj | Regret vs Oracle | Gain vs Fixed | Realized UWDM PROXY | Shipped (kg) | L1 Δ vs Fixed (kg) | L1 Δ vs Oracle (kg) | Pair Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `pune_12x16_tight_monsoon` | (28.0°C, 72.0%, 0.0mm) -> (1.37, 1.0) | (25.1°C, 86.0%, 14.5mm) -> (1.24, 1.26) | `no_urgency` | No | 25674.12 | 1415.65 | -1415.63 | 988.90 | 1325.0 | 1070.0 | 1110.0 | `FORECAST_NO_GAIN_OVER_FIXED_MISSED_ORACLE` |
| `pune_12x16_tight_monsoon` | (28.0°C, 72.0%, 0.0mm) -> (1.37, 1.0) | (25.1°C, 86.0%, 14.5mm) -> (1.24, 1.26) | `fixed_urgency` | No | 27089.76 | 0.02 | +0.00 | 1130.16 | 1325.0 | 0.0 | 80.0 | `FORECAST_NO_GAIN_OVER_FIXED_MISSED_ORACLE` |
| `pune_12x16_tight_monsoon` | (28.0°C, 72.0%, 0.0mm) -> (1.37, 1.0) | (25.1°C, 86.0%, 14.5mm) -> (1.24, 1.26) | `forecast_urgency_only` | No | 27089.76 | 0.02 | +0.00 | 1130.16 | 1325.0 | 0.0 | 80.0 | `FORECAST_NO_GAIN_OVER_FIXED_MISSED_ORACLE` |
| `pune_12x16_tight_monsoon` | (28.0°C, 72.0%, 0.0mm) -> (1.37, 1.0) | (25.1°C, 86.0%, 14.5mm) -> (1.24, 1.26) | `forecast_full` | No | 27089.76 | 0.02 | +0.00 | 1130.16 | 1325.0 | 0.0 | 80.0 | `FORECAST_NO_GAIN_OVER_FIXED_MISSED_ORACLE` |
| `pune_12x16_tight_monsoon` | (28.0°C, 72.0%, 0.0mm) -> (1.37, 1.0) | (25.1°C, 86.0%, 14.5mm) -> (1.24, 1.26) | `oracle_full` | ORACLE* | 27089.78 | 0.00 | +0.02 | 1130.16 | 1325.0 | 80.0 | 0.0 | `FORECAST_NO_GAIN_OVER_FIXED_MISSED_ORACLE` |
| `pune_heatwave` | (41.2°C, 13.0%, 0.0mm) -> (2.29, 1.0) | (41.8°C, 12.0%, 0.0mm) -> (2.33, 1.0) | `no_urgency` | No | 11676.13 | 130.65 | -130.65 | 493.11 | 535.0 | 100.0 | 100.0 | `NO_DIFFERENCE_IDENTICAL_ALLOCATION` |
| `pune_heatwave` | (41.2°C, 13.0%, 0.0mm) -> (2.29, 1.0) | (41.8°C, 12.0%, 0.0mm) -> (2.33, 1.0) | `fixed_urgency` | No | 11806.78 | 0.00 | +0.00 | 493.11 | 535.0 | 0.0 | 0.0 | `NO_DIFFERENCE_IDENTICAL_ALLOCATION` |
| `pune_heatwave` | (41.2°C, 13.0%, 0.0mm) -> (2.29, 1.0) | (41.8°C, 12.0%, 0.0mm) -> (2.33, 1.0) | `forecast_urgency_only` | No | 11806.78 | 0.00 | +0.00 | 493.11 | 535.0 | 0.0 | 0.0 | `NO_DIFFERENCE_IDENTICAL_ALLOCATION` |
| `pune_heatwave` | (41.2°C, 13.0%, 0.0mm) -> (2.29, 1.0) | (41.8°C, 12.0%, 0.0mm) -> (2.33, 1.0) | `forecast_full` | No | 11806.78 | 0.00 | +0.00 | 493.11 | 535.0 | 0.0 | 0.0 | `NO_DIFFERENCE_IDENTICAL_ALLOCATION` |
| `pune_heatwave` | (41.2°C, 13.0%, 0.0mm) -> (2.29, 1.0) | (41.8°C, 12.0%, 0.0mm) -> (2.33, 1.0) | `oracle_full` | ORACLE* | 11806.78 | 0.00 | +0.00 | 493.11 | 535.0 | 0.0 | 0.0 | `NO_DIFFERENCE_IDENTICAL_ALLOCATION` |
| `pune_monsoon` | (28.0°C, 72.0%, 0.0mm) -> (1.37, 1.0) | (25.1°C, 86.0%, 14.5mm) -> (1.24, 1.26) | `no_urgency` | No | 11202.66 | 114.02 | -114.02 | 466.29 | 535.0 | 100.0 | 100.0 | `NO_DIFFERENCE_IDENTICAL_ALLOCATION` |
| `pune_monsoon` | (28.0°C, 72.0%, 0.0mm) -> (1.37, 1.0) | (25.1°C, 86.0%, 14.5mm) -> (1.24, 1.26) | `fixed_urgency` | No | 11316.68 | 0.00 | +0.00 | 466.29 | 535.0 | 0.0 | 0.0 | `NO_DIFFERENCE_IDENTICAL_ALLOCATION` |
| `pune_monsoon` | (28.0°C, 72.0%, 0.0mm) -> (1.37, 1.0) | (25.1°C, 86.0%, 14.5mm) -> (1.24, 1.26) | `forecast_urgency_only` | No | 11316.68 | 0.00 | +0.00 | 466.29 | 535.0 | 0.0 | 0.0 | `NO_DIFFERENCE_IDENTICAL_ALLOCATION` |
| `pune_monsoon` | (28.0°C, 72.0%, 0.0mm) -> (1.37, 1.0) | (25.1°C, 86.0%, 14.5mm) -> (1.24, 1.26) | `forecast_full` | No | 11316.68 | 0.00 | +0.00 | 466.29 | 535.0 | 0.0 | 0.0 | `NO_DIFFERENCE_IDENTICAL_ALLOCATION` |
| `pune_monsoon` | (28.0°C, 72.0%, 0.0mm) -> (1.37, 1.0) | (25.1°C, 86.0%, 14.5mm) -> (1.24, 1.26) | `oracle_full` | ORACLE* | 11316.68 | 0.00 | +0.00 | 466.29 | 535.0 | 0.0 | 0.0 | `NO_DIFFERENCE_IDENTICAL_ALLOCATION` |

_Table 3 row count: 15 rows across 3 forecast/oracle pairs. Every candidate policy's allocation is evaluated under the identical realized ERA5 weather weights (`calculate_edge_weights(..., weather=realized_weather)`). `oracle_full` (`ORACLE*`) is unavailable at decision time._

## Table 4: 13-Qubit Capacity-QUBO Exact Enumeration, CBC Agreement & Genuine QAOA (`p=1, 2`)

- **Instance**: `synth_capacity_binding_small` (`3` sources × `3` NGOs, unit=`40.0 kg`, `P1=27.0`, `P2=27.0` > `max|w_ij|=21.287287`, `const_offset=162.0`, Ising `44` Paulis, Ising offset `478.4823`)
- **Matrix & Ising Verification (`2^13 = 8192` states)**: `max_diff_sym_vs_poly=2.27e-13`, `max_diff_ising_vs_poly=4.55e-13`, `all_8192_verified_to_1e9=True`, manual circuit fidelity vs `QAOAAnsatz` = `1.0`.
- **Exact Feasibility Space**: `11/8192` QUBO-feasible states (`0.1343%`), `10/512` assignment-feasible vectors, `ground_E=-33.680657` (`U=33.680657`), `worst_feasible_E=0.0`, `lowest_infeasible_E=-18.921489` (`gap=14.759167`).

| Method / Configuration | Qubits / States | QUBO Energy (GS / Mean) | Utility U (Sol / Best Feas) | Shipped (kg) | Overload (kg) | Top-1 / Sol Feas? | GS Prob (shots / sv) | Feas Prob (shots / sv) | AR (top1 / mean_all / best_feas) | RT (s) | Notes / Multi-Seed Range |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Exact Enumeration (13-qubit QUBO, 2^13=8192) | 13 / 8192 | -33.6807 | 33.6807 | 120.0 | 0.0 | Yes | 1.00000 / 1.000000 | 0.00134 / 0.001343 | 1.0000 / — / 1.0000 | 0.0168 | n_qubo_feasible=11/8192, n_x_feasible=10/512, feas_gap=14.759167 |
| CBC Binary Capacity-Constrained ILP | — | — | 33.6807 | 120.0 | 0.0 | Yes | — | — | 1.0000 / — / 1.0000 | 0.0627 | matches_enumeration_ground_state=True |
| Binary Separable Exact (No Capacity Constraint) | — | — | 59.3942 | 200.0 | 120.0 | No | — | — | — / — / — | 0.0003 | Crowds SYNTH_NGO_01 to 200 kg (cap=80 kg, +120 kg overload) |
| Insufficient-Penalty QUBO Diagnostic (P1=20.0, P2=0.5) | 13 / 8192 | -54.8942 | 59.3942 | 200.0 | 120.0 | No | — | — | — / — / — | — | P2=0.5 < max_abs_w_ij=21.29 yields infeasible ground state (+120 kg overload) |
| QAOA p=1 (seed=42, shots=10000) | 13 / 8192 | 384.5129 | 33.6807 | 120.0 | 0.0 | No | 0.00010 / 0.000085 | 0.00070 / 0.000460 | -15.2327 / -11.4164 / 1.0000 | 1.2622 | top1=0000111001111 (feas=False, E=513.05); best_feas_E=-33.68, best_feas_AR=1.0 |
| QAOA p=1 (seeds 42..46 mean / range) | 13 / 8192 | 407.8840 | 31.4941 | 120.0 | 0.0 | No | 0.00014 / 0.000109 | 0.00160 / 0.001478 | -13.8010 / -12.1103 / 0.9351 | 1.6596 | top1_feas_any=False; gs_prob_shots=[0.0..0.0006]; feas_prob_shots=[0.0003..0.0031]; AR_top1=[-23.9192..-2.5389]; AR_all=[-13.3869..-11.2444]; AR_best_feas=[0.8480..1.0000]; rt=[0.5710..3.3048]s |
| QAOA p=2 (seed=42, shots=10000) | 13 / 8192 | 350.1500 | 32.9887 | 120.0 | 0.0 | No | 0.00000 / 0.000109 | 0.00780 / 0.008515 | 0.0258 / -10.3962 / 0.9795 | 0.9599 | top1=1100001000100 (x_feas=True, qubo_feas=False, E=-0.87); best_feas_E=-32.99; feas_prob_shots=0.0078 (~5.8x uniform) |

_Table 4 row count: 7 rows. For QAOA rows, `QUBO Energy (GS / Mean)` and `Top-1 / Sol Feas?` reflect the full shot distribution / top-1 most frequent bitstring (unfiltered shallow QAOA concentrates probability on infeasible low-slack states), whereas `Utility U`, `Shipped (kg)`, and `Overload (kg)` reflect the best measured QUBO-feasible state. Honest shallow-depth QAOA behavior: `p=1 (seed=42)` ground-state probability = `0.0001` (`sv=8.5e-05`), `p=2 (seed=42)` ground-state probability = `0.0` (`sv=0.000109`, `feas_prob=0.0078` ~`5.8x` uniform `11/8192`)._
