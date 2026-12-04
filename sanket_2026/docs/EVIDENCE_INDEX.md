# SproutQ SANKET 2026 — Review Archive Evidence Index

**Standalone Archive:** [`sanket_2026_review_package.zip`](file:///c:/Users/Omkar/Desktop/Hack4Hummanity/sanket_2026_review_package.zip)  
**Integrity Manifest:** [`SANKET_2026_MANIFEST.md`](file:///c:/Users/Omkar/Desktop/Hack4Hummanity/sanket_2026/SANKET_2026_MANIFEST.md) *(present at both archive root `SANKET_2026_MANIFEST.md` and `sanket_2026/SANKET_2026_MANIFEST.md`; self-hash intentionally omitted to prevent circularity)*  
**Archive Builder Script:** [`05_build_sanket_review_archive.py`](file:///c:/Users/Omkar/Desktop/Hack4Hummanity/sanket_2026/scripts/05_build_sanket_review_archive.py)  
**Preservation State:** Existing camera-ready manuscript ([`SproutQ_IEEE_Research_Paper.docx`](file:///c:/Users/Omkar/Desktop/Hack4Hummanity/SproutQ_IEEE_Research_Paper.docx)), historical artifacts (`research_revision/`, `data/`, `src/`, `SproutQ_review_package.zip`, `MANIFEST.md`, and legacy `tests/*.txt`), and completed experiment JSONs were **not modified or rerun** prior to packaging.

---

## 1. Mandatory Technical & Methodological Clarifications (`1–6`)

### 1) `11/8192` vs. `10/512` Feasible Subspace (`synth_capacity_binding_small`)
- `n_qubo_feasible_states = 11` (`11 / 8,192 = 0.1343%`) counts **encoding-valid 13-bit states `(x, s)`** satisfying both source exclusivity ($\sum_j x_{ij} \le 1$) and exact unit-`40 kg` capacity-slack balance ($\sum_i q_u[i] x_{ij} + S_j(s) = C_u[j]$).
- Marginalizing over the `4` slack qubits gives `n_x_feasible_assignments = 10` (`10 / 512 = 1.9531%`) unique allocation-feasible 9-bit `x`-vectors: `9` vectors place load `{0, 2}` units on `SYNTH_NGO_01` with `1` unique slack representation each, whereas `x = [1,0,0, 0,0,0, 0,0,0]` (`SYNTH_SRC_01 -> SYNTH_NGO_01`, `1` unit load) admits `2` degenerate equal-sum slack vectors `[0,1,1,1]` and `[1,0,1,1]` (`9×1 + 1×2 = 11`).

### 2) `gs_prob_shots` vs. Statevector Probability, Raw Counts & Zero-Sample Disclosure
- `ground_state_probability_shots` (`count / 10,000`) is an **empirical finite-sample shot frequency** over `10,000` shots (`AerSimulator(method='statevector')`), whereas `ground_state_probability_statevector` (`sv`) is the exact noiseless amplitude modulus squared $|\langle z_{\text{gs}} | \psi(\gamma^*, \beta^*) \rangle|^2$. (Note: `p1_seed42` and `p1_multiseed[0]` in `03_qubo_verification.json` are duplicate entries of the same `p=1, seed=42` execution.)

| QAOA Run (`10,000` shots each) | Evals (`conv?`) | GS Shots (`gs_prob_shots` / `sv`) | Binomial `P(0 GS shots)` = $(1-p_{\text{sv}})^{10000}$ | Feas Shots (`11/8192` `(x,s)`) | `x`-Feas Shots (`10/512` `x`-only) | Optimal-$x$ Shots (any `s`) | RT (s) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| `p=1, seed=42` | 68 (`True`) | `1/10,000` (`0.00010` / `0.000085`) | `42.74%` | `7/10,000` (`sv 0.000460`) | `240/10,000` (`sv 0.02123`) | `17/10,000` | 1.2622 |
| `p=1, seed=43` | 200 (`False`) | `6/10,000` (`0.00060` / `0.000274`) | `6.45%` | `31/10,000` (`sv 0.002301`) | `228/10,000` (`sv 0.02257`) | `43/10,000` | 2.5595 |
| `p=1, seed=44` | 46 (`True`) | **`0/10,000`** (`0.00000` / `0.000024`) | **`78.66%`** | `3/10,000` (`sv 0.000228`) | `237/10,000` (`sv 0.02279`) | `9/10,000` | 0.6007 |
| `p=1, seed=45` | 200 (`False`) | **`0/10,000`** (`0.00000` / `0.000025`) | **`77.88%`** | `18/10,000` (`sv 0.001852`) | `161/10,000` (`sv 0.01675`) | `8/10,000` | 3.3048 |
| `p=1, seed=46` | 44 (`True`) | **`0/10,000`** (`0.00000` / `0.000135`) | **`25.92%`** | `21/10,000` (`sv 0.002550`) | `262/10,000` (`sv 0.02619`) | `12/10,000` | 0.5710 |
| **`p=1` Sum / Mean (`42..46`)** | 111.6 avg | **`7/50,000`** (`0.00014` / `0.000109`) | — | `80/50,000` (`0.00160`) | `1,128/50,000` (`0.02256`) | `89/50,000` | 1.6596 |
| `p=2, seed=42` | 47 (`True`) | **`0/10,000`** (`0.00000` / `0.000109`) | **`33.62%`** | `78/10,000` (`sv 0.008515`) | `698/10,000` (`sv 0.06904`) | `12/10,000` | 0.9599 |

- **Never interpret zero observed shots (`0/10,000`) as zero underlying probability:** exact statevector probabilities (`2.4e-5` to `1.35e-4`) yield `25.92%–78.66%` probability of observing zero counts in `10,000` Bernoulli trials.

### 3) `13`-Qubit QUBO Specifications, CBC Equivalence & Saved Artifact Granularity (`13q` vs. `15q`)
- **Qubits & Unit:** `9` assignment qubits + `4` exact-range slack qubits (`(1, 1)` for `C_u=2`, `(1)` for `C_u=1`, `(1)` for `C_u=1`; `qubo_unit_kg = 40.0`) = `13` qubits (`2^13 = 8,192` states, `44` Ising Pauli terms).
- **Penalties & Sufficiency:** `P1 = P2 = 27.0 > max_abs_w_ij = 21.287287` guarantees unique feasible ground state (`1000000001010`, `E = -33.680657`, `U = 33.680657`, `120.0 kg`, `0.0 kg` overload, `feasibility_energy_gap = 14.759167`). Violating the bound (`P1 = 20.0, P2 = 0.5`) flips the optimum to an infeasible state (`E = -54.8942`, `200.0 kg`, `+120.0 kg` overload).
- **Optimizer Budget & CBC Verification:** COBYLA `maxiter = 200` (`44–200` evals); exhaustive matrix / polynomial / Ising checks agree within `4.55e-13`, circuit fidelity is `1.0`, and the QUBO optimum equals PuLP/CBC (`U = 33.6807`, `120.0 kg`, `0.0627 s`).
- **Saved Artifact Granularity (`13q` vs. Historical `15q`):** Historical `15q` artifacts ([`qaoa_pilot_20261105T060155Z.json`](file:///c:/Users/Omkar/Desktop/Hack4Hummanity/research_revision/results/raw/qaoa_pilot_20261105T060155Z.json), [`qaoa_20seeds_20261105T111128Z.json`](file:///c:/Users/Omkar/Desktop/Hack4Hummanity/research_revision/results/raw/qaoa_20seeds_20261105T111128Z.json), [`qaoa_distribution_postprocess_20261106T064738Z.json`](file:///c:/Users/Omkar/Desktop/Hack4Hummanity/research_revision/results/raw/qaoa_distribution_postprocess_20261106T064738Z.json)) serialize per-evaluation COBYLA traces and `float64` replayable parameters / `top_20` exact quasi-probabilities. By contrast, [`03_qubo_verification.json`](file:///c:/Users/Omkar/Desktop/Hack4Hummanity/sanket_2026/results/03_qubo_verification.json) serializes `6`-decimal initial and final `(gamma, beta)` vectors, `optimizer_evals`, `top1_most_probable_state`, `top5_states`, `best_measured_feasible_state`, and scalar statevector expectations — **per-step COBYLA traces, digits beyond `6` decimals, full `10,000`-shot histograms beyond `top5`, and all `8,192` amplitudes were not serialized**.

### 4) Structure Behind the `166` Classical Runs (`02_classical_baselines.json`)
- **`15` unique instances**, **`53` unique `(instance, weather_condition, is_oracle)` evaluation cases**, **`0` solver RNG seeds** (deterministic PuLP/CBC & greedy rules; `seed = 42` for Delaware scenario generation):
  - `10` weather-embedded Category-2 scenarios (`6` Pune `4×4` + `3` Pune `12×16` + `1` Delaware `10×10`) × `10` baselines = `100` runs (`30` cases).
  - `2` canonical scenarios (`instance_4x4`, `instance_bottleneck`) × `18` baselines = `36` runs (`14` cases).
  - `3` synthetic Category-3 scenarios (`synth_capacity_binding_small`, `synth_no_weather_effect`, `synth_scarcity_high`) × `10` baselines = `30` runs (`9` cases).

### 5) Objectives, Constraints & Timing Boundaries Across Methods
- **Identical Binary Objective:** Under matching `(S_m, \phi)` weather inputs, `binary_separable_exact`, `binary_capacity_constrained`, and `13q` Capacity-QUBO optimize the exact same linear reward $g_{ij}$ (incommensurable with per-kg LP `w_d * kg` scoring).
- **Different Constraint Sets:** `LP` / `greedy_*` enforce source supply, $\min(\text{demand\_kg}, \text{storage\_capacity\_kg})$, compatibility, `expiry_hours > 0`, and per-edge `vehicle_cap_kg = 150.0`. `binary_capacity_constrained` / `13q` QUBO enforce source exclusivity, compatibility, `expiry_hours > 0`, and `storage_capacity_kg` only (omitting `demand_kg` & `vehicle_cap_kg`). `binary_separable_exact` / `15q` QUBO omit storage limits as well.
- **Timing Boundaries:** `02_classical_baselines.json` wraps `time.perf_counter()` around `calculate_edge_weights` + model build + solve + `validate_allocation` (so CBC `0.0627 s` includes wrapper overhead). `03_qubo_verification.json` times post-construction state enumeration (`0.0168 s`) and post-Ising QAOA (`0.5710–3.3048 s`) and cross-references CBC `0.0627 s` from `02`.

### 6) Reviewer Request Status (`Req 1–Req 6`) & Explicit Qualifications
Full traceability (`Req 1–6` and `R1–R9`) is maintained in [`REVIEWER_RESPONSE_MATRIX.md`](file:///c:/Users/Omkar/Desktop/Hack4Hummanity/sanket_2026/docs/REVIEWER_RESPONSE_MATRIX.md#L13-L61):
- **Fully Addressed:** `Req 1` (continuous LP results & terminology), `Req 2` (weather vs. fixed-urgency ablations, *simulation/proxy scope*), `Req 4` (QAOA specs & extraction rules, *with `13q` granularity disclosure*), `Req 5` (repeated-run stats & errata reconciliation). Also `R2` (code/tables), `R3`, `R4`, `R6`, `R8`.
- **Partly Addressed:**
  - `Req 3` / `R5`: Classical CBC eliminates overloads across `15/15` instances and `13q` Capacity-QUBO matches CBC exactly, **but [`src/quantum_solver.py::build_qubo_capacity_constrained`](file:///c:/Users/Omkar/Desktop/Hack4Hummanity/src/quantum_solver.py#L222-L273) remains a `slack_qubits: 0` stub and full Pune capacities (~`47` qubits) exceed feasible QAOA simulation**.
  - `Req 6` / `R1` / `R7`: Real public coordinates (`drmh-cny3` Partner GPS, Pune centroids) and real Open-Meteo `previous_day1` forecasts + ERA5 oracle (*unavailable at decision time*) anchor documented semi-synthetic benchmarks (`166` runs); `UWDM PROXY` remains a heuristic proxy, not measured spoilage/CO2 savings.
- **Open / Deferred:**
  - **Category 1 operational food-redistribution validation** (no inspected public dataset provides batch weights, expiry, and cold-storage caps; no team logs available; see [`DATA_SOURCE_AUDIT.md`](file:///c:/Users/Omkar/Desktop/Hack4Hummanity/sanket_2026/docs/DATA_SOURCE_AUDIT.md)).
  - **Live HTTP / Frontend E2E verification in sandbox** (`test_real_http_requests_integration` in [`test_api_integration.py`](file:///c:/Users/Omkar/Desktop/Hack4Hummanity/tests/test_api_integration.py#L94-L106) explicitly skips when `VERIFY_LIVE_HTTP != 1`; in-process tests pass `21 passed, 1 skipped`).
  - **Camera-ready `.docx` edits** ([`SproutQ_IEEE_Research_Paper.docx`](file:///c:/Users/Omkar/Desktop/Hack4Hummanity/SproutQ_IEEE_Research_Paper.docx) left untouched by instruction).

---

## 2. Package Directory Index

| Group | Packaged Paths | Purpose & Contents |
| --- | --- | --- |
| **SANKET 2026 Reports & Mappings** | [`FINDINGS_REPORT.md`](file:///c:/Users/Omkar/Desktop/Hack4Hummanity/sanket_2026/docs/FINDINGS_REPORT.md), [`REVIEWER_RESPONSE_MATRIX.md`](file:///c:/Users/Omkar/Desktop/Hack4Hummanity/sanket_2026/docs/REVIEWER_RESPONSE_MATRIX.md), [`DATA_SOURCE_AUDIT.md`](file:///c:/Users/Omkar/Desktop/Hack4Hummanity/sanket_2026/docs/DATA_SOURCE_AUDIT.md), [`EVIDENCE_INDEX.md`](file:///c:/Users/Omkar/Desktop/Hack4Hummanity/sanket_2026/docs/EVIDENCE_INDEX.md), [`baseline_git_diff.patch`](file:///c:/Users/Omkar/Desktop/Hack4Hummanity/sanket_2026/docs/baseline_git_diff.patch), [`baseline_git_status.txt`](file:///c:/Users/Omkar/Desktop/Hack4Hummanity/sanket_2026/docs/baseline_git_status.txt), [`SANKET_2026_MANIFEST.md`](file:///c:/Users/Omkar/Desktop/Hack4Hummanity/sanket_2026/SANKET_2026_MANIFEST.md) | Empirical synthesis, reviewer traceability, public dataset gaps, git baseline state, and SHA-256 verification registry |
| **Historical Audit Reports** | [`REVIEWER_RESPONSE_EVIDENCE.md`](file:///c:/Users/Omkar/Desktop/Hack4Hummanity/REVIEWER_RESPONSE_EVIDENCE.md), [`QAOA_RESULTS_SUMMARY.md`](file:///c:/Users/Omkar/Desktop/Hack4Hummanity/QAOA_RESULTS_SUMMARY.md), [`SYSTEM_INVENTORY.md`](file:///c:/Users/Omkar/Desktop/Hack4Hummanity/SYSTEM_INVENTORY.md), [`PRIORITIZED_IMPROVEMENT_PLAN.md`](file:///c:/Users/Omkar/Desktop/Hack4Hummanity/PRIORITIZED_IMPROVEMENT_PLAN.md), [`sanket_2026_manuscript_dump.txt`](file:///c:/Users/Omkar/Desktop/Hack4Hummanity/sanket_2026_manuscript_dump.txt), [`research_revision/*.md`](file:///c:/Users/Omkar/Desktop/Hack4Hummanity/research_revision/QAOA_PROVENANCE.md) | Baseline paper text dump and historical QAOA provenance / polynomial / distribution audits (errata cross-referenced in `REVIEWER_RESPONSE_MATRIX.md`) |
| **Frozen Inputs, Assumptions & Manifests** | [`sanket_2026/data/scenarios/*.json`](file:///c:/Users/Omkar/Desktop/Hack4Hummanity/sanket_2026/data/scenarios/SCENARIOS_MANIFEST.json), [`pune_operational_assumptions.json`](file:///c:/Users/Omkar/Desktop/Hack4Hummanity/sanket_2026/data/assumptions/pune_operational_assumptions.json), `data/*.json` (`9` instances), `research_revision/data/original/*.json` (`2` legacy instances) | All `14` frozen scenario/assumption assets (`SCENARIOS_MANIFEST.json`) plus legacy repository instances |
| **Permitted Raw Data & Discovery Logs** | `sanket_2026/raw_data/discovery/*` (`20` files) and `32` permitted files in `sanket_2026/raw_data/candidates/` (`52` files total) | API search metadata, schema `*_meta.json`, inspection manifests, `PUBLIC_DOMAIN` Seattle `kkzf_ntnu`, `CC0-1.0` Dataverse metadata, `CC-BY-4.0` Zenodo docs/toy CSV, and `7` Open-Meteo forecast/archive JSONs (`CC BY 4.0`, non-commercial research tier; credit Open-Meteo / Copernicus / ECMWF) |
| **Experiment & Retrieval Scripts** | `sanket_2026/scripts/01*.py`, [`02_classical_baselines.py`](file:///c:/Users/Omkar/Desktop/Hack4Hummanity/sanket_2026/scripts/02_classical_baselines.py), [`03_qubo_verification.py`](file:///c:/Users/Omkar/Desktop/Hack4Hummanity/sanket_2026/scripts/03_qubo_verification.py), [`04_export_summary_tables.py`](file:///c:/Users/Omkar/Desktop/Hack4Hummanity/sanket_2026/scripts/04_export_summary_tables.py), [`05_build_sanket_review_archive.py`](file:///c:/Users/Omkar/Desktop/Hack4Hummanity/sanket_2026/scripts/05_build_sanket_review_archive.py), `research_revision/scripts/*.py`, [`REPRODUCE.ps1`](file:///c:/Users/Omkar/Desktop/Hack4Hummanity/research_revision/REPRODUCE.ps1) | Full discovery/weather retrieval, baseline evaluation, 13q/15q QAOA verification, table export, and deterministic archive builder |
| **Complete Experiment Results & Traces** | [`02_classical_baselines.json`](file:///c:/Users/Omkar/Desktop/Hack4Hummanity/sanket_2026/results/02_classical_baselines.json), [`03_qubo_verification.json`](file:///c:/Users/Omkar/Desktop/Hack4Hummanity/sanket_2026/results/03_qubo_verification.json), `sanket_2026/results/summary/*`, and all `19` files in `research_revision/results/raw/` | `166` classical runs, 13q QUBO verification + QAOA shots/counts, and all 15q 20-seed COBYLA optimizer traces, `float64` params, and `top_20` replayed exact distributions |
| **Core Source & Environments** | `src/*.py` (`7` modules: `api.py`, `classical_solver.py`, `compare.py`, `generate_data.py`, `quantum_solver.py`, `validator.py`, `weather_service.py`), [`requirements.txt`](file:///c:/Users/Omkar/Desktop/Hack4Hummanity/requirements.txt), [`requirements_system_py313.txt`](file:///c:/Users/Omkar/Desktop/Hack4Hummanity/sanket_2026/docs/requirements_system_py313.txt), [`requirements_qaoa_py311.txt`](file:///c:/Users/Omkar/Desktop/Hack4Hummanity/sanket_2026/docs/requirements_qaoa_py311.txt), `research_revision/envs/requirements_qaoa.txt`, `environment.json`, `qaoa_environment.json`, [`LICENSE`](file:///c:/Users/Omkar/Desktop/Hack4Hummanity/LICENSE) | Solver, weather, validator, and comparison source files plus pinned Python `3.13.7` / `3.11.6` (`qiskit==0.45.3`, `qiskit-aer==0.13.3`) dependencies |
| **Tests & Verbatim Outputs** | `tests/test_allocation_edge_cases.py`, `tests/test_api_integration.py`, `tests/test_backend_sync.py`, `test_backend_sync.py`, `sanket_2026/docs/test_outputs/*` (`Nov 11` live captures) + preserved legacy `tests/pytest_output.txt` & `tests/backend_sync_output.txt` (`Nov 9`) | Automated edge-case, API handler, and backend regression suites plus verbatim current (`21 passed, 1 skipped`) and historical test captures |

---

## 3. Excluded External Raw Dumps & Reproducible Download Instructions

None of the SANKET solvers (`02_classical_baselines.py`, `03_qubo_verification.py`, `04_export_summary_tables.py`) or `pytest` tests read `sanket_2026/raw_data/candidates/*_rows.json` at runtime; Delaware GPS locations used in Track B are already frozen inside [`delaware_10x10_july_heat_forecast.json`](file:///c:/Users/Omkar/Desktop/Hack4Hummanity/sanket_2026/data/scenarios/delaware_10x10_july_heat_forecast.json).

To avoid redistributing third-party Socrata row dumps that carry `licenseId=SEE_TERMS_OF_USE` (`mesa_p4v3_2bab_rows.json`) or `licenseId=None` in Socrata view metadata (`de_*_rows.json`, `nyc_*_rows.json`), those **`8` raw row files remain preserved in the local workspace** and are **omitted from `sanket_2026_review_package.zip`**, together with large/protected Zenodo binaries (`zenodo.23105385` `1.90 GB` zip, protected `zenodo.18354909` `.xlsx`). Re-fetch them from the original publishers (subject to each portal's Terms of Use) via [`01c_inspect_candidates.py`](file:///c:/Users/Omkar/Desktop/Hack4Hummanity/sanket_2026/scripts/01c_inspect_candidates.py) and [`01e_inspect_more_records.py`](file:///c:/Users/Omkar/Desktop/Hack4Hummanity/sanket_2026/scripts/01e_inspect_more_records.py), or directly:

| Excluded File (`sanket_2026/raw_data/candidates/`) | Metadata License Tag | Bytes | Verified SHA-256 | Official Source URL |
| --- | --- | --- | --- | --- |
| `de_drmh_cny3_rows.json` | `licenseId=None` *(DE FirstMap)* | 49,333 | `2e150e38e1e5df0dbfa0e7e93d4fb5f67ccb6f6f7a931f67760e94324b9979e2` | `https://data.delaware.gov/resource/drmh-cny3.json?$limit=2000` |
| `de_ykhe_m9et_rows.json` | `licenseId=None` *(DE FirstMap)* | 47,561 | `dc330aa22edcdf01852d527b66c01490c0f0c6cd84cc06f9d739085ea62afac3` | `https://data.delaware.gov/resource/ykhe-m9et.json?$limit=2000` |
| `de_wbsg_xczp_rows.json` | `licenseId=None` *(DE FirstMap)* | 13,996 | `5d8e218a0021ea33a6baface6266d3c429ded4bebe20fde9068c509c93b4d029` | `https://data.delaware.gov/resource/wbsg-xczp.json?$limit=1000` |
| `de_6jxt_rimh_rows.json` | `licenseId=None` *(DE FirstMap)* | 318,695 | `a2dee6e1cef8acd5b27f14006e45169af2951f97bb63207143b72150c980bd03` | `https://data.delaware.gov/resource/6jxt-rimh.json?$limit=1000` |
| `de_n977_zz2f_rows.json` | `licenseId=None` *(DE FirstMap)* | 341,204 | `ab5e295b4513940c278a711b5f7776a8ae79fc718028f36732b79604689ca1c2` | `https://data.delaware.gov/resource/n977-zz2f.json?$limit=1000` |
| `nyc_4kc9_zrs2_rows.json` | `licenseId=None` *(NYC Open Data)* | 201,583 | `c85f479b1acc3edfcb282a4997255cfb3a665096e7c421ebb6ea0569c88bdcc6` | `https://data.cityofnewyork.us/resource/4kc9-zrs2.json?$limit=2000` |
| `nyc_mpqk_skis_rows.json` | `licenseId=None` *(NYC Open Data)* | 18,664 | `faa12c3b4b3e004a9c4b8975cd7478d7ec3006b46786dd4c414e64c3b0d4a7ec` | `https://data.cityofnewyork.us/resource/mpqk-skis.json?$limit=2000` |
| `mesa_p4v3_2bab_rows.json` | `SEE_TERMS_OF_USE` | 15,545 | `ce7d76db9bead66e6880bbfa190f78b9da7483ec8a8fb382b4dd3976c9d7b8aa` | `https://citydata.mesaaz.gov/resource/p4v3-2bab.json?$limit=1000` |

* **Weather Retrieval Attribution:** Historical hourly weather in `sanket_2026/raw_data/candidates/openmeteo_*.json` originates from [Open-Meteo](https://open-meteo.com/en/terms) (**CC BY 4.0**; Copernicus / ECMWF; free API tier for non-commercial research/educational use) and can be re-queried via [`01c_inspect_candidates.py`](file:///c:/Users/Omkar/Desktop/Hack4Hummanity/sanket_2026/scripts/01c_inspect_candidates.py) and [`01e_inspect_more_records.py`](file:///c:/Users/Omkar/Desktop/Hack4Hummanity/sanket_2026/scripts/01e_inspect_more_records.py).

---

## 4. Key Reproduction Commands

Run from repository root (after installing dependencies from `requirements.txt` / `sanket_2026/docs/requirements_system_py313.txt` and `research_revision/envs/requirements_qaoa.txt` into a Python `3.11` venv for Qiskit `0.45.3`):

```powershell
# 1. System Python 3.13 verification (21 passed, 1 skipped because VERIFY_LIVE_HTTP != 1)
python -m pytest tests/ -v
python test_backend_sync.py

# 2. Isolated Python 3.11 Qiskit 0.45.3 environment check
research_revision\envs\qaoa_env\Scripts\python.exe research_revision/scripts/00_setup_check.py

# 3. Re-run SANKET 2026 classical baselines (166 runs), 13q QUBO verification, & table export
python sanket_2026/scripts/02_classical_baselines.py
research_revision\envs\qaoa_env\Scripts\python.exe sanket_2026/scripts/03_qubo_verification.py
python sanket_2026/scripts/04_export_summary_tables.py

# 4. Re-run historical 15q research_revision pipeline (optional; see research_revision/REPRODUCE.ps1)
research_revision\envs\qaoa_env\Scripts\python.exe research_revision/scripts/08_check_qubo_polynomial.py
```

