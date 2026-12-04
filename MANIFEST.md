# SproutQ Independent Review Package: Manifest & Verification Record

**Generated:** 2026-11-09T10:28:28.263399+00:00
**Target Package:** `SproutQ_review_package.zip`
**Total Contained Files:** 59

---

## 1. Environment & Generating Tooling

| Component | Installed / Generating Version | Purpose / Role |
| :--- | :--- | :--- |
| **System Python** | Python 3.13.7 (win32) | Web service, FastAPI backend, PuLP LP solver, Pytest suite |
| **Research Environment** | Python 3.11.6 (`research_revision/envs/qaoa_env`) | Isolated Qiskit QAOA execution & statevector distribution evaluation |
| **Qiskit** | 0.45.3 | Quantum circuit construction & QAOA parameter evaluation |
| **qiskit-aer** | 0.13.3 | Classical Aer simulator backend |
| **qiskit-algorithms** | 0.2.2 | QAOA, COBYLA optimizer, MinimumEigenOptimizer primitives |
| **qiskit-optimization** | 0.6.1 | QuadraticProgram, QuadraticProgramToQubo conversion |
| **PuLP** | 2.8.0 (qaoa_env) / 3.3.2 (system) | Classical Linear Programming (Continuous LP) & Branch-and-Cut (CBC MILP) |
| **Coin-or CBC** | 2.10.x | Bound solver for exact capacity-constrained integer programs |
| **NumPy** | 1.26.4 | Exact brute-force verification and vector matrix operations |
| **Pytest** | 9.0.1 | Allocation edge case validation & API integration test suite |

---

## 2. Reproduction Commands

### A. Run Allocation Edge Case & Validator Regression Tests
```bash
python -m pytest tests/test_allocation_edge_cases.py -v
```

### B. Run API-Level Integration Tests (Handler Selection & Explicit Unverified Skip)
```bash
python -m pytest tests/test_api_integration.py -v
```

### C. Run Full Test Suite (19 Passed, 1 Skipped)
```bash
python -m pytest tests/ -v
```

### D. Run Backend Synchronous Solver & Flow Verification
```bash
python test_backend_sync.py
```

### E. Run Weather Urgency Ablation & Classical LP Scaling Benchmarks
```bash
python research_revision/scripts/06_reviewer_evaluations.py
```

### F. Run QUBO / Ising Polynomial Audit & Penalty Double-Counting Proof
```bash
research_revision/envs/qaoa_env/Scripts/python.exe research_revision/scripts/08_check_qubo_polynomial.py
```

### G. Run Deterministic Distribution Postprocessing
```bash
research_revision/envs/qaoa_env/Scripts/python.exe research_revision/scripts/05c_postprocess_distribution.py
```

---

## 3. Package File Registry & Cryptographic Hashes (SHA-256)

*(Note: MANIFEST.md's self-hash is intentionally omitted from this table to avoid circular reference).* 

| Package Path | File Size (Bytes) | SHA-256 Checksum | Description / Role |
| :--- | :--- | :--- | :--- |
| `MANIFEST.md` | [Package Manifest] | [Self-hash omitted to avoid circularity] | Independent verification manifest |
| `SYSTEM_INVENTORY.md` | 24,258 | `2443b2d252cf176a96fbf7b8d63cebd6921100925c99f90bfd3d4cc9c0ded8d9` | Verified review asset |
| `REVIEWER_RESPONSE_EVIDENCE.md` | 26,046 | `0bc4ae6ef34ea8033e0e41044a50e8fe5515856203f78209ce15e8a662d178e7` | Verified review asset |
| `QAOA_RESULTS_SUMMARY.md` | 14,615 | `91ba86adfd7c761d799e32e80ee575f008d20bf850957577711eaaad8c433d9e` | Verified review asset |
| `PRIORITIZED_IMPROVEMENT_PLAN.md` | 10,304 | `97d24586328811b6842bd99e28924e04f9ab57119bcbf8a403e0dcdfaf17fa96` | Verified review asset |
| `README.md` | 17,730 | `78a79be0609b0655382b7a379bfdc4b8af44a3c7f623117112cafdae2b9ed81e` | Verified review asset |
| `research_revision/DISTRIBUTION_AUDIT.md` | 24,136 | `7f57b3fc996b7c685aa35dd4ab6901199014963736b67c9befc664b318f34335` | Verified review asset |
| `research_revision/EXTRACTION_AND_STATISTICS_AUDIT.md` | 24,531 | `3c4d28f609e88e0fbc0e57fb26e26dd180a996c7feddd7892691747759830944` | Verified review asset |
| `research_revision/QAOA_PROVENANCE.md` | 26,448 | `210862a741f21863714f2cbd12ba5fcd15f36438d9bdd6fbf08bc04a5e87403a` | Verified review asset |
| `src/classical_solver.py` | 18,613 | `429ed6b967a545b9d7a6c5c251d20169a25a943669de7f403ad2ce89028ae3c6` | Verified review asset |
| `src/quantum_solver.py` | 15,094 | `92ce142f41d36ea703a9b6ff88616a12820dffac634e86f5cf3e5a10fea2e56c` | Verified review asset |
| `src/validator.py` | 17,621 | `b1ab71b2ec711ecfb92c9adc729b5b08011a0410312e6f50f5108c7a97da59ba` | Verified review asset |
| `src/weather_service.py` | 30,361 | `380bfcfbc5494c568afaae808ab618ce1755f352ca62a82d2ae85e2860f6e85f` | Verified review asset |
| `src/generate_data.py` | 30,428 | `b116b76afe8da96ef1e6a9a1d80305b352dc2eae57a84c1ecbb92ef725751639` | Verified review asset |
| `src/compare.py` | 3,808 | `66bfcd9f9546cd7d08d4c4eb3c23120058648d4f163db6195e7681e0b3ad1c31` | Verified review asset |
| `src/api.py` | 52,498 | `06c8389d429be27a929fb53c5b260e2e600ab6053c7b3f50c221a3abc9841dd7` | Verified review asset |
| `frontend/package.json` | 688 | `51e4eb2b454847805c4b0ee443c64f0e790cd12968432f682f6b9aa3b1a57ae4` | Verified review asset |
| `frontend/src/App.jsx` | 13,657 | `a09a68602253e0d43891284c86b7782361e859e5542ca23c4154039f19dc1e29` | Verified review asset |
| `frontend/src/utils/api.js` | 5,410 | `fb1cc2143ad65d636c2e7d2dfa148c5b538dbe0b7875077df706dac52120930b` | Verified review asset |
| `frontend/src/screens/SolveScreen.jsx` | 21,625 | `a9cf278de79884debb84b500f8ca052477352cab3e2431ea0ebd9df642e33be8` | Verified review asset |
| `frontend/src/screens/BenchmarkScreen.jsx` | 4,840 | `a434788dd0fdff42e94c0cbd993b28122a25893434163e52a6bc9606b76e252a` | Verified review asset |
| `frontend/src/context/AppContext.jsx` | 8,932 | `beeda25ed1332c1ab760d5c67f71c81febf29efd31c3f9cafcaa37fbc95fed2d` | Verified review asset |
| `research_revision/scripts/05c_postprocess_distribution.py` | 27,071 | `59d181dbf9e156dc56d939f7496661a2a0ae568bb77d9591a5783020a873be3f` | Verified review asset |
| `research_revision/scripts/06_reviewer_evaluations.py` | 22,696 | `af496dc107f65559459c8cfb060d3b71dcff84740a32db62b61e3e97f821755e` | Verified review asset |
| `research_revision/scripts/07_qaoa_bounded_investigation.py` | 12,124 | `d9883509a0e1a7526b0b57b75e8373f299f614ee60f35bd73915829681cec801` | Verified review asset |
| `research_revision/scripts/08_check_qubo_polynomial.py` | 10,144 | `e3e25ee2d9dd990a4003774e673f39ee47507c8028892cd0d7847957a8f400d3` | Verified review asset |
| `research_revision/scripts/00_setup_check.py` | 3,003 | `8cc1155c55ef6df22742f434325c251f4e441209b41b7e9024d55a2ac29c88ed` | Verified review asset |
| `research_revision/scripts/01_validate_instance.py` | 10,240 | `bdd5a09e6258a93f3f5ad0260a30dc2f212d04ff65fc0776e03647b1873b1286` | Verified review asset |
| `research_revision/scripts/02_qaoa_pilot.py` | 14,152 | `be9a15296124482eefd0c45206c9e8d3e2be2b6645c6ffcd57f34721af3ecaf1` | Verified review asset |
| `research_revision/scripts/03_qaoa_20seeds.py` | 14,925 | `5addd12ff69fa8107690ab4402830878ab4dfcf79f003554620864fe09a0e8e6` | Verified review asset |
| `research_revision/results/raw/reviewer_evaluations.json` | 35,458 | `922b985c7fc91e7f249bc8c821607311c4fcb7516611bab6152569d5e04d3005` | Verified review asset |
| `research_revision/results/raw/qaoa_investigation.json` | 6,891 | `fb74e9224b321ea2f77532ea09f8378da79086786037b793ace7b4f0d92d18d2` | Verified review asset |
| `research_revision/results/raw/penalty_polynomial_audit.json` | 9,498 | `46f2778a5530db99f4fd3ac442dbd3838b3f90c87c087cc6bb12100a5d7e90d8` | Verified review asset |
| `research_revision/results/raw/05d_audit_stats.json` | 9,273 | `2c15ed2c3b61b1f82aaca9dedfa629b818c14155e8425a230956e5a902652e23` | Verified review asset |
| `research_revision/results/raw/qaoa_20seeds_20261105T111128Z.json` | 119,042 | `cde1f3036a6010f47b208093e1aea3df3a7e1ea19c79f0769c9b7c8b36bb25cc` | Verified review asset |
| `research_revision/results/raw/qaoa_20seeds_20261105T111128Z.csv` | 1,550 | `cc609fc9447eb9989a25714f895f56b8175c352101ab96dd2e5a2e8895bf2c3b` | Verified review asset |
| `research_revision/results/raw/qaoa_20seeds_statistics.json` | 8,264 | `b157608e6d3470eaa8ef682b82165b00eb28041a5ab0c2e356bff92b4238f507` | Verified review asset |
| `research_revision/results/raw/qaoa_distribution_comparison_20261106T064738Z.csv` | 6,197 | `a7d171f26046c3601d7e5f475c893ccf46ee41e9dd6373243bcc1116d1a866ef` | Verified review asset |
| `research_revision/results/raw/qaoa_distribution_postprocess_20261106T064738Z.json` | 248,464 | `a9fe4f959cc8e3536f5b54d707af934eac058faca9d6581595dad52ab054ccd3` | Verified review asset |
| `research_revision/results/raw/qaoa_pilot_20261105T060155Z.json` | 16,696 | `9f080b67974bf8a2644e8ea43e38f726f4d5345c2670e01e52cabe5aec31fafb` | Verified review asset |
| `research_revision/results/raw/qaoa_pilot_distribution_postprocess_20261106T062109Z.json` | 10,019 | `ddfb563fcf66990995a9708da66116c4e267cf4d58e98d3423c14a09e58f4337` | Verified review asset |
| `research_revision/results/raw/qubo_ising_offset.json` | 1,331 | `276bcb92cb09570c9fff956b0a05119146a11b7e30b76015e388cca9310d34c1` | Verified review asset |
| `data/instance_4x4.json` | 3,678 | `fa1fa153061c72b819cc0f518f37a2dd9921b2fc74b95b0cc45c63c793b56edb` | Verified review asset |
| `data/instance_bottleneck.json` | 1,044 | `2c6e3662db0c4b1d1646c0b12c938b0324c9c9329c4d42b99debd598610c4017` | Verified review asset |
| `data/instance_6x4.json` | 4,289 | `d55ac96894fc0ce4b19d1ef06514e2ce51e510a844b05bbbeede10f0da42184e` | Verified review asset |
| `data/instance_8x6.json` | 5,940 | `9585f440513c0f8165c8a9c8b3cc390ff64beee2c924bcaf86dd21a2464da98a` | Verified review asset |
| `data/instance_8x8.json` | 6,961 | `bfca1cf7ff97dd31a70b8795013975c76773f42e43e77757c847f0de10dccfba` | Verified review asset |
| `data/instance_16x16.json` | 13,773 | `e318dfcc21055533c666c0ee8f4d98eb7bbc34d9e89b66d6356f668375021e13` | Verified review asset |
| `data/instance_25x15.json` | 16,130 | `638208f087892c36aadd659f1e21482a2f8a0f180a759481439b96bb69dd9874` | Verified review asset |
| `data/instance_50x30.json` | 31,523 | `fb9f1e0077317777913ed67e97802b5d79b38407225ae156578798481bc4f96d` | Verified review asset |
| `data/instance_100x50.json` | 57,173 | `003c1ea80adcb69a3e6fedbf701347cce33819a3cc6638152e7b923ce3ca8444` | Verified review asset |
| `research_revision/data/original/instance_4x4.json` | 3,678 | `2ac1d47b6510a8e6300386120c9496d6e4337625dd3d5c6c4bf02232574b7bfc` | Verified review asset |
| `research_revision/data/original/instance_25x15.json` | 11,247 | `07c6f12df6c4e0ffd1faad8d2194f58b9fb4bf3efdd97576e25a78170e4928dd` | Verified review asset |
| `tests/test_allocation_edge_cases.py` | 21,225 | `d3ae47d64c9f6239305ba38dd725f809817ecd648818d04bb955b7f2ea6f66c9` | Verified review asset |
| `tests/test_api_integration.py` | 4,364 | `012197d49948ed033dacc72baccd9762c02efa8b435ee99fc21aa0f235ae0b3d` | Verified review asset |
| `tests/test_backend_sync.py` | 3,310 | `a298baa4ec5535f3753fa9354b921da82903e145c4d9e70c75695ac271e17a3c` | Verified review asset |
| `test_backend_sync.py` | 3,310 | `a298baa4ec5535f3753fa9354b921da82903e145c4d9e70c75695ac271e17a3c` | Verified review asset |
| `tests/pytest_output.txt` | 6,852 | `889be0a802ed180c69c66c44d013f1a781b312faf3d2c5e4ce06525f67eeee4b` | Verified review asset |
| `tests/backend_sync_output.txt` | 2,302 | `da3a032a93c96f1459f312d28f2c5258d88ffeb512eb409dcdb199ac9aa373e1` | Verified review asset |

---

## 4. Input Provenance, Hash Disambiguation & Vehicle Capacities

To eliminate ambiguity across operating systems, git configurations, and serializations, this table distinguishes:
1. **Raw On-Disk SHA-256:** Byte-for-byte hash on the local filesystem (includes CRLF newlines on Windows).
2. **LF-Normalized SHA-256:** Hash with newlines normalized to UNIX standard (`\n`), matching Git object/Linux environments.
3. **Canonical-JSON SHA-256:** Hash of the minified, key-sorted JSON structure (invariant to formatting and whitespace).

| Input File | Raw On-Disk SHA-256 (CRLF) | LF-Normalized SHA-256 (UNIX) | Canonical JSON SHA-256 | Vehicle Capacities | Total Supply / Demand | Experiments Depending on This Input |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `data/instance_4x4.json` (frozen) | `fa1fa153061c72b819cc0f518f37a2dd9921b2fc74b95b0cc45c63c793b56edb` | `e9fa94b3a0647586bb6b12995973125856f9b24a0bfde57b2c1cde7bf488c811` | `7d2033516a46c91c8310e4fd29fc79bad4d14192754be157598b1b32b199b25f` | [100, 250] kg | Supply: 535.0 kg<br>Demand: 570.0 kg | Core application solver, API endpoints, LP Scaling 4x4 benchmark, Weather Ablation Case A (unconstrained). |
| `research_revision/data/original/instance_4x4.json` | `2ac1d47b6510a8e6300386120c9496d6e4337625dd3d5c6c4bf02232574b7bfc` | `88ec464b8f195999bfc6257538b3d8e54a74f3a0154c80d8315aeb34fac57a4e` | `3e27fbf1a650b5f6b4f07c514e095664f78fea6ec03646396c51d1792e682e76` | [100, 150] kg | Supply: 535.0 kg<br>Demand: 570.0 kg | Historical QAOA 20-seed campaign and distribution postprocessing (05c, 07). *Note: Vehicle capacities do not enter the binary QUBO/QAOA model.* |
| `data/instance_bottleneck.json` | `2c6e3662db0c4b1d1646c0b12c938b0324c9c9329c4d42b99debd598610c4017` | `2c6e3662db0c4b1d1646c0b12c938b0324c9c9329c4d42b99debd598610c4017` | `9e2046c65ae68378f2013de06e6089cd498440dd3a678f0b896202538b20d800` | [150.0] kg | Supply: 200.0 kg<br>Demand: 100.0 kg<br>Capacity: 100.0 kg | Weather Urgency Ablation Case B (capacity bottleneck: perishable cooked meals vs shelf-stable canned goods). |
| `data/instance_25x15.json` | `638208f087892c36aadd659f1e21482a2f8a0f180a759481439b96bb69dd9874` | `ea77534477a3435cd7723bbb87ca57cfdf41e2d4859acc0a4bd75985ccbf8d33` | `cefefe7771fe1666646d30866543baaaee3d6a68b929dbbbd7141bc73f158a79` | [100, 250, 100, 100, 150, 100, 100, 250] kg | Supply: 3,015.8 kg<br>Demand: 1,820.0 kg | Classical LP scaling benchmark (ships 1,820.0 kg, 100% demand satisfaction). |
| `research_revision/data/original/instance_25x15.json` | `07c6f12df6c4e0ffd1faad8d2194f58b9fb4bf3efdd97576e25a78170e4928dd` | `07c6f12df6c4e0ffd1faad8d2194f58b9fb4bf3efdd97576e25a78170e4928dd` | `6f7f6a0b45de0113b262aaa48e5dd422bf67e3a00c76f590f2cace20b090d2d5` | [250, 250, 150, 150, 100, 250, 250, 250] kg | Supply: 3,135.9 kg<br>Demand: 1,188.8 kg | Historical preliminary LP record (ships 1,045.9 kg, 88.0% demand satisfaction). |

---

## 5. Disclosures, Provenance Clarifications & Limitations

1. **QAOA Distribution Reconstruction Reruns Optimization:** The distribution postprocessing script (`05c_postprocess_distribution.py`) **reruns the optimization** from deterministic seeds (`algorithm_globals.random_seed = seed`) using recorded parameters. It is **not** a direct evaluation of saved original final angles, because full floating-point precision angles were not logged in the historical 20-run log files. Reconstructed statevectors and distribution statistics reflect re-executed optimizations under identical configuration.
2. **Quantum Execution is Classical Simulation:** All QAOA results were obtained via classical statevector simulation (`qiskit.primitives.Sampler` on CPU), not on physical quantum processing units (QPUs).
3. **Capacity-Constrained Binary Model was Solved Classically:** The capacity-constrained binary allocation model was evaluated **strictly via classical branch-and-cut MILP** (`classical_solver.solve_binary_capacity_constrained`), not on QAOA. Encoding recipient capacity constraints into QUBO requires ~32 slack qubits, which exceeds classical statevector simulation capabilities (>20 qubits).
4. **Weather Prioritization is a Planning Heuristic:** The thermal urgency multiplier ($S_m = 2.0125$) is an optimization heuristic in the linear objective; it illustrates algorithmic re-prioritization under thermal decay in the constructed capacity bottleneck scenario and does **not** represent measured laboratory food-waste reduction. On the unconstrained 4×4 instance, network capacity accommodates all source supplies across viable edges without inter-recipient competition, so all available food is dispatched identically under both policies; this is an instance-specific geometric property and not a general principle.
5. **HTTP Solver/Frontend Integration Remains Explicitly Unverified:** In the Windows sandbox environment, loopback socket binding (`socket.socketpair()`) is restricted. While backend solver logic, routing handlers, and validation have been verified in-process, end-to-end HTTP solver/frontend integration remains explicitly unverified.

