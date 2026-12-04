# SproutQ SANKET 2026 — Standalone Peer-Review Archive Manifest

**Generated (UTC):** `2026-11-11T03:32:06.874407+00:00`
**Target Archive:** `sanket_2026_review_package.zip`
**Total Contained ZIP Entries:** `169` (`167` tracked repository assets + duplicate placement of this manifest at ZIP root `SANKET_2026_MANIFEST.md` and `sanket_2026/SANKET_2026_MANIFEST.md`)
**Camera-Ready Manuscript:** `SproutQ_IEEE_Research_Paper.docx` intentionally preserved **unmodified** and **excluded** from this evidence archive.

---

## 1. Environments & Dependency Pinnings

| Environment | Python Version | Locked Package Lists Included | Role in Archive |
| --- | --- | --- | --- |
| **System Application & Classical** | Python `3.13.7` (win32) | `requirements.txt`, `sanket_2026/docs/requirements_system_py313.txt`, `research_revision/results/raw/environment.json` | PuLP `3.3.2` / CBC LP & binary baselines, FastAPI/ASGI handlers, validator, `pytest 9.0.1` (`21 passed, 1 skipped`) |
| **Isolated QAOA Simulator (`qaoa_env`)** | Python `3.11.6` | `research_revision/envs/requirements_qaoa.txt`, `sanket_2026/docs/requirements_qaoa_py311.txt`, `research_revision/results/raw/qaoa_environment.json` | Qiskit `0.45.3`, Qiskit Aer `0.13.3`, Qiskit Algorithms `0.2.2`, Qiskit Optimization `0.6.1`, NumPy `1.26.4`, SciPy `1.11.4`, PuLP `2.8.0` |

---

## 2. Reproduction & Verification Commands

```powershell
# A. Automated solver, validator & ASGI handler tests (Python 3.13; expect 21 passed, 1 skipped)
python -m pytest tests/ -v
python test_backend_sync.py

# B. Isolated Qiskit 0.45.3 / Aer 0.13.3 environment verification
research_revision\envs\qaoa_env\Scripts\python.exe research_revision/scripts/00_setup_check.py

# C. SANKET 2026 classical ablations (166 runs), 13q Capacity-QUBO + QAOA, & summary export
python sanket_2026/scripts/02_classical_baselines.py
research_revision\envs\qaoa_env\Scripts\python.exe sanket_2026/scripts/03_qubo_verification.py
python sanket_2026/scripts/04_export_summary_tables.py

# D. Public portal/weather re-fetch & stats scripts (requires internet; subject to portal terms)
python sanket_2026/scripts/01_discover_and_inspect_datasets.py
python sanket_2026/scripts/01c_inspect_candidates.py
python sanket_2026/scripts/01e_inspect_more_records.py

# E. Historical 15q research_revision reproduction (see research_revision/REPRODUCE.ps1)
research_revision\envs\qaoa_env\Scripts\python.exe research_revision/scripts/08_check_qubo_polynomial.py
```

---

## 3. Core Scenario, Assumption & Result Digest Disambiguation

Each file below lists its **Raw On-Disk SHA-256** (exact Windows bytes), **LF-Normalized SHA-256** (`\r\n` -> `\n`), and **Canonical-JSON SHA-256** (`json.dumps(obj, sort_keys=True)`):

| Artifact Path | Raw On-Disk SHA-256 | LF-Normalized SHA-256 | Canonical-JSON SHA-256 | Bytes |
| --- | --- | --- | --- | ---: |
| `sanket_2026/data/scenarios/delaware_10x10_july_heat_forecast.json` | `d14049a2e8d805593d7c7c8fcd0b3e56ad039242e5cc7ef4627e45db766c2197` | `f6bdd53ab262815abaefc377008a2448cde207624a4eef59ef3cefb3fd2d184e` | `629d893467883167200f8eae863d02a8a1b3bf648b8f2ec687e516c8e29676cc` | 10,981 |
| `sanket_2026/data/scenarios/pune_12x16_tight_heatwave_forecast.json` | `ad4b99652957ab198b891e43c810ff9cf22984b375fef73cd903cdd54851dc53` | `8c1ec726067ebe643d6ce710b2aed4bdc40066c4d10fcfadffccb2a58baf4b4e` | `504b3b0c3d07305c7194f232aaf628256b8d1dee4410db511fd8b2b7e938bce0` | 13,975 |
| `sanket_2026/data/scenarios/pune_12x16_tight_monsoon_forecast.json` | `f7a18cadbef664fd0743504a0bf1859fb917da380905ef3229b7e187637d7217` | `098d4317c1d354d17a357be0358594bf4c4987ef2e59f1f90f224b87b1cd28dd` | `2ffb40ccb58f46cbb1b817772f669a389ecd680c5409493872f7d9b65a50a829` | 13,966 |
| `sanket_2026/data/scenarios/pune_12x16_tight_monsoon_oracle.json` | `e62460581fec3b95c54b9a08f63454fd06b40c637026079436b1eb5d335da218` | `07dd9bac6ba1d720d63f38ddfca7d36a3e1f50a68e662288ee5f9b6c45da625b` | `cac9e31f120bf9c3d5683bf04148110e619d771ed4b11ac452933b32f0f0c5d0` | 14,025 |
| `sanket_2026/data/scenarios/pune_cool_neutral.json` | `8e17a30163e842e000dc4ac6e5222b37a837283653e5d09443fa63bb41d64159` | `890ecc2892749da07550ff84a77e60e2d6a8ffa0b3f68325fb1f93a8bca54a98` | `dd6211e1ff94af673de5f9387c3c90af53dc0af96f024089f229473faa465375` | 4,979 |
| `sanket_2026/data/scenarios/pune_heatwave_forecast.json` | `e0a4a213e27977c885b4a7f4efd6ed3eb3aa2d3dcc22440529b4061fc8118a8d` | `ddfb28d21316b207dee7504fbdc1332ff95168521d8414fe2903569a23709e30` | `2e37349cd1e89a50f12a2ad2621e75501beefa0b1b50311aa1639fc420c7af4b` | 5,012 |
| `sanket_2026/data/scenarios/pune_heatwave_oracle.json` | `1e3bbeeaa6005c60078f57c3d1160930f4fa8047f104a9ace00e550983db0f90` | `70ceae73dbf3b7eae9bf4abc040fd1092e4c471081af4bd0778b615f47f07a02` | `2cb2f75557d7748789088cb2f275764516c882aec56fee06ed1dbd6807bb7f06` | 5,107 |
| `sanket_2026/data/scenarios/pune_humid_monsoon_end.json` | `478218c1d3c684b85fccf531a083d92d74d6e5aef74f59dcaf5f23c56f315a51` | `08d94bdc6c0696412d829cc285b87f5df680bbb28965711633a466f2a54c51f9` | `941b927a0a6f3a2e40a9c3917f995e759f31de0fc12aa92089e3de5336a29448` | 4,987 |
| `sanket_2026/data/scenarios/pune_monsoon_forecast.json` | `a4cea7f375d926aeb49dc52c94970eaf50d21db75e984f87e544aff1ce419d9a` | `e952c09b49a3c161e8ca785c7cc87c8d4f485884f0ea5175ed75eff61cb8bae8` | `22456db0d95eae72f60e8e5c0b776bf122f048aed708d465068579f9758dab55` | 5,026 |
| `sanket_2026/data/scenarios/pune_monsoon_oracle.json` | `b610aa8091cfeaac55bfd3dc1daf991f2a519938f74bbf804d55148098f9d38c` | `20ae4f6df1dcd7364dcbd7d06c2b4eb1efeb0160f62581ac05a7040c37b04c90` | `739e56b4b6e0a3c61e43baa1258f1fd36c8b5a30a79408c47236a02cff4f3d63` | 5,113 |
| `sanket_2026/data/scenarios/synth_capacity_binding_small.json` | `35d3d4d025429235fb8761811806469a9e379a7625d1604feb947d7e23baf615` | `35d3d4d025429235fb8761811806469a9e379a7625d1604feb947d7e23baf615` | `6fad825bb7ac0bf80ac574fbb22c2584bf79f64a0b05fcb97b99a57e6189d95f` | 3,124 |
| `sanket_2026/data/scenarios/synth_no_weather_effect.json` | `4f4429034c801f19f3ea355ee7fa0b333801a0d3b614cc894401678b5b241d78` | `4f4429034c801f19f3ea355ee7fa0b333801a0d3b614cc894401678b5b241d78` | `49edf9bebba8e51847fe9a3e03a72c2347d084559bec9806038cf2fae77445a5` | 3,490 |
| `sanket_2026/data/scenarios/synth_scarcity_high.json` | `2c9850b1a9810e793354458163589863328cecbd1eb5c8d1fc6475d9098c5cc1` | `2c9850b1a9810e793354458163589863328cecbd1eb5c8d1fc6475d9098c5cc1` | `740662f16fb575547b69c7cd0b611a0e5a7a282c523c9dc2f8e376fa2c8974ba` | 3,503 |
| `sanket_2026/data/assumptions/pune_operational_assumptions.json` | `f5214532ac298500955a7baa77b459fbf48986591abe3bbf832df8040125ee96` | `f5214532ac298500955a7baa77b459fbf48986591abe3bbf832df8040125ee96` | `ff8b4c3fcb25a51f720599f2e040b7356436d83c7af29f3439c73a71109fbd42` | 9,670 |
| `sanket_2026/data/scenarios/SCENARIOS_MANIFEST.json` | `e0cc05a07d69f3993cbcbe5c791b3648a6666f0b27b663283e226a5c5ffb1a87` | `c53fc18de03e2fc8ba1c7d503bbd7aab771feff5764f5e6c1ec8b84707fc7923` | `c50caf942a0d22cda099f66386a912bc9eeabf57b3bca7974ff43ad8575e7eff` | 2,852 |
| `sanket_2026/results/02_classical_baselines.json` | `74c63d26c0462766a1d19456f584df5defad0d34a58903ef6d99f57fd5ad3db7` | `6a42cded452bb493c1daf62e6684893c713ae0b80df95cd85ade3be2321bb614` | `46bd2a2f4d0eff1f0bce5501aae9d4a6ea248e242f594ec71ff836ad9d2c1184` | 215,668 |
| `sanket_2026/results/03_qubo_verification.json` | `0c8bc93f45632a28f2ff427d80c5c73fb8e6adbab9363e817963a599cea2765b` | `03ae79446df1e97105b7cc31467ebf9644e65ee9ecd758461f3ff770581e02c4` | `054028502d60c251f5e7741d5ac20d6c835def43fb1b4e516a8eaa9ae2ba3693` | 115,663 |
| `data/instance_4x4.json` | `fa1fa153061c72b819cc0f518f37a2dd9921b2fc74b95b0cc45c63c793b56edb` | `e9fa94b3a0647586bb6b12995973125856f9b24a0bfde57b2c1cde7bf488c811` | `7d2033516a46c91c8310e4fd29fc79bad4d14192754be157598b1b32b199b25f` | 3,678 |
| `data/instance_bottleneck.json` | `2c6e3662db0c4b1d1646c0b12c938b0324c9c9329c4d42b99debd598610c4017` | `2c6e3662db0c4b1d1646c0b12c938b0324c9c9329c4d42b99debd598610c4017` | `9e2046c65ae68378f2013de06e6089cd498440dd3a678f0b896202538b20d800` | 1,044 |
| `research_revision/data/original/instance_4x4.json` | `2ac1d47b6510a8e6300386120c9496d6e4337625dd3d5c6c4bf02232574b7bfc` | `88ec464b8f195999bfc6257538b3d8e54a74f3a0154c80d8315aeb34fac57a4e` | `3e27fbf1a650b5f6b4f07c514e095664f78fea6ec03646396c51d1792e682e76` | 3,678 |

---

## 4. Complete Package File Registry (`SHA-256` Verification)

> *(Note: Both copies of `SANKET_2026_MANIFEST.md` omit their own self-hash intentionally to avoid circularity.)*

| Archive Path | Size (Bytes) | Raw SHA-256 Checksum | Role / Description |
| --- | ---: | --- | --- |
| `SANKET_2026_MANIFEST.md` | — | `[Self-hash omitted to prevent circularity]` | Archive root copy of verification manifest |
| `sanket_2026/SANKET_2026_MANIFEST.md` | — | `[Self-hash omitted to prevent circularity]` | Package Verification Manifest (in-repo canonical copy) |
| `LICENSE` | 1,089 | `22cfa3f21e9ea929740887343b771a17dfe5e810ec64696fb1d27c313ce844cc` | Top-level documentation, license, dependencies, or baseline dump |
| `README.md` | 17,730 | `78a79be0609b0655382b7a379bfdc4b8af44a3c7f623117112cafdae2b9ed81e` | Top-level documentation, license, dependencies, or baseline dump |
| `requirements.txt` | 472 | `bbd4dbb4e56b9646eba45b40c6f0724ee3d2e8ad792a90814766e240c138c6a9` | Top-level documentation, license, dependencies, or baseline dump |
| `REVIEWER_RESPONSE_EVIDENCE.md` | 26,046 | `0bc4ae6ef34ea8033e0e41044a50e8fe5515856203f78209ce15e8a662d178e7` | Top-level documentation, license, dependencies, or baseline dump |
| `QAOA_RESULTS_SUMMARY.md` | 14,615 | `91ba86adfd7c761d799e32e80ee575f008d20bf850957577711eaaad8c433d9e` | Top-level documentation, license, dependencies, or baseline dump |
| `SYSTEM_INVENTORY.md` | 24,258 | `2443b2d252cf176a96fbf7b8d63cebd6921100925c99f90bfd3d4cc9c0ded8d9` | Top-level documentation, license, dependencies, or baseline dump |
| `PRIORITIZED_IMPROVEMENT_PLAN.md` | 10,304 | `97d24586328811b6842bd99e28924e04f9ab57119bcbf8a403e0dcdfaf17fa96` | Top-level documentation, license, dependencies, or baseline dump |
| `sanket_2026_manuscript_dump.txt` | 42,140 | `9abe8559dd6ec47c794054479d929e9c3f6219cbae60d6ccf2ed4b1942cfbbc2` | Top-level documentation, license, dependencies, or baseline dump |
| `test_backend_sync.py` | 3,310 | `a298baa4ec5535f3753fa9354b921da82903e145c4d9e70c75695ac271e17a3c` | Automated edge-case, API integration, or backend sync test |
| `src/api.py` | 52,498 | `06c8389d429be27a929fb53c5b260e2e600ab6053c7b3f50c221a3abc9841dd7` | Core SproutQ solver / weather / validator / API source |
| `src/classical_solver.py` | 18,613 | `429ed6b967a545b9d7a6c5c251d20169a25a943669de7f403ad2ce89028ae3c6` | Core SproutQ solver / weather / validator / API source |
| `src/compare.py` | 3,808 | `66bfcd9f9546cd7d08d4c4eb3c23120058648d4f163db6195e7681e0b3ad1c31` | Core SproutQ solver / weather / validator / API source |
| `src/generate_data.py` | 30,428 | `b116b76afe8da96ef1e6a9a1d80305b352dc2eae57a84c1ecbb92ef725751639` | Core SproutQ solver / weather / validator / API source |
| `src/quantum_solver.py` | 15,204 | `d34a95f6c32ee682ceeec076517284b84c41cbcb36c185e83a015aaaa2203e28` | Core SproutQ solver / weather / validator / API source |
| `src/validator.py` | 19,104 | `b1699e9c17d91c21eb62f888296d784ca80deafa4e2c82389b37ca455804d382` | Core SproutQ solver / weather / validator / API source |
| `src/weather_service.py` | 30,361 | `380bfcfbc5494c568afaae808ab618ce1755f352ca62a82d2ae85e2860f6e85f` | Core SproutQ solver / weather / validator / API source |
| `data/instance_100x50.json` | 57,173 | `003c1ea80adcb69a3e6fedbf701347cce33819a3cc6638152e7b923ce3ca8444` | Repository benchmark / stress instance JSON |
| `data/instance_16x16.json` | 13,773 | `e318dfcc21055533c666c0ee8f4d98eb7bbc34d9e89b66d6356f668375021e13` | Repository benchmark / stress instance JSON |
| `data/instance_25x15.json` | 16,130 | `638208f087892c36aadd659f1e21482a2f8a0f180a759481439b96bb69dd9874` | Repository benchmark / stress instance JSON |
| `data/instance_4x4.json` | 3,678 | `fa1fa153061c72b819cc0f518f37a2dd9921b2fc74b95b0cc45c63c793b56edb` | Repository benchmark / stress instance JSON |
| `data/instance_50x30.json` | 31,523 | `fb9f1e0077317777913ed67e97802b5d79b38407225ae156578798481bc4f96d` | Repository benchmark / stress instance JSON |
| `data/instance_6x4.json` | 4,289 | `d55ac96894fc0ce4b19d1ef06514e2ce51e510a844b05bbbeede10f0da42184e` | Repository benchmark / stress instance JSON |
| `data/instance_8x6.json` | 5,940 | `9585f440513c0f8165c8a9c8b3cc390ff64beee2c924bcaf86dd21a2464da98a` | Repository benchmark / stress instance JSON |
| `data/instance_8x8.json` | 6,961 | `bfca1cf7ff97dd31a70b8795013975c76773f42e43e77757c847f0de10dccfba` | Repository benchmark / stress instance JSON |
| `data/instance_bottleneck.json` | 1,044 | `2c6e3662db0c4b1d1646c0b12c938b0324c9c9329c4d42b99debd598610c4017` | Repository benchmark / stress instance JSON |
| `tests/backend_sync_output.txt` | 2,302 | `da3a032a93c96f1459f312d28f2c5258d88ffeb512eb409dcdb199ac9aa373e1` | Preserved historical test log snapshot (Nov 9) |
| `tests/pytest_output.txt` | 6,852 | `889be0a802ed180c69c66c44d013f1a781b312faf3d2c5e4ce06525f67eeee4b` | Preserved historical test log snapshot (Nov 9) |
| `tests/test_allocation_edge_cases.py` | 22,736 | `136eefddeb2d267d75d95a0ddb5f0610c28d7e5da2ec3be080645a3fe47a34a8` | Automated edge-case, API integration, or backend sync test |
| `tests/test_api_integration.py` | 4,364 | `012197d49948ed033dacc72baccd9762c02efa8b435ee99fc21aa0f235ae0b3d` | Automated edge-case, API integration, or backend sync test |
| `tests/test_backend_sync.py` | 3,310 | `a298baa4ec5535f3753fa9354b921da82903e145c4d9e70c75695ac271e17a3c` | Automated edge-case, API integration, or backend sync test |
| `research_revision/DISTRIBUTION_AUDIT.md` | 24,136 | `7f57b3fc996b7c685aa35dd4ab6901199014963736b67c9befc664b318f34335` | Historical audit report, REPRODUCE.ps1, or env spec |
| `research_revision/EXPERIMENT_PLAN.md` | 1,331 | `bd1ec486345feaeac3d81c04db51a637328bff829e913720f480a4b77e904657` | Historical audit report, REPRODUCE.ps1, or env spec |
| `research_revision/EXTRACTION_AND_STATISTICS_AUDIT.md` | 24,531 | `3c4d28f609e88e0fbc0e57fb26e26dd180a996c7feddd7892691747759830944` | Historical audit report, REPRODUCE.ps1, or env spec |
| `research_revision/QAOA_PROVENANCE.md` | 26,448 | `210862a741f21863714f2cbd12ba5fcd15f36438d9bdd6fbf08bc04a5e87403a` | Historical audit report, REPRODUCE.ps1, or env spec |
| `research_revision/README.md` | 709 | `ecf1f3e6ac40cc34e9177bb808fb2f2048c39e15ebb281c982953865870d8120` | Historical audit report, REPRODUCE.ps1, or env spec |
| `research_revision/REPOSITORY_AUDIT.md` | 3,649 | `94c4ca798ed67b367fc1b2654634fbd0b040fe1cf6b82d32126094313048886f` | Historical audit report, REPRODUCE.ps1, or env spec |
| `research_revision/REPRODUCE.ps1` | 3,313 | `0be554a6aed2f37abecc7b03696c5636e66f706ede0708fe33add554be94c2bd` | Historical audit report, REPRODUCE.ps1, or env spec |
| `research_revision/envs/requirements_qaoa.txt` | 361 | `8413b4da515318772b5b480f52d1d99bf422ec6882eb4a90b916f2dca90b88ef` | Historical audit report, REPRODUCE.ps1, or env spec |
| `research_revision/data/original/instance_25x15.json` | 11,247 | `07c6f12df6c4e0ffd1faad8d2194f58b9fb4bf3efdd97576e25a78170e4928dd` | Preserved historical original input instance |
| `research_revision/data/original/instance_4x4.json` | 3,678 | `2ac1d47b6510a8e6300386120c9496d6e4337625dd3d5c6c4bf02232574b7bfc` | Preserved historical original input instance |
| `research_revision/scripts/00_setup_check.py` | 3,003 | `8cc1155c55ef6df22742f434325c251f4e441209b41b7e9024d55a2ac29c88ed` | Historical research_revision experiment script |
| `research_revision/scripts/01_validate_instance.py` | 10,240 | `bdd5a09e6258a93f3f5ad0260a30dc2f212d04ff65fc0776e03647b1873b1286` | Historical research_revision experiment script |
| `research_revision/scripts/02_qaoa_pilot.py` | 14,152 | `be9a15296124482eefd0c45206c9e8d3e2be2b6645c6ffcd57f34721af3ecaf1` | Historical research_revision experiment script |
| `research_revision/scripts/03_qaoa_20seeds.py` | 14,925 | `5addd12ff69fa8107690ab4402830878ab4dfcf79f003554620864fe09a0e8e6` | Historical research_revision experiment script |
| `research_revision/scripts/04_validate_lp.py` | 8,770 | `672c1905ba93a9c3dc08ee92ab75b3da5eef0d2ceb786b3171063bf350da9d46` | Historical research_revision experiment script |
| `research_revision/scripts/05a_stats_from_raw.py` | 3,450 | `2718922dfd80d1530a046870e4792494ef7f05f0ad8e8c9db22e3da8068f9b1e` | Historical research_revision experiment script |
| `research_revision/scripts/05b_qubo_ising_offset.py` | 7,409 | `284bbd9dd7d6d5452c188f893ddb02a8740a61a60013aae3c8931893711bda68` | Historical research_revision experiment script |
| `research_revision/scripts/05c_postprocess_distribution.py` | 27,071 | `59d181dbf9e156dc56d939f7496661a2a0ae568bb77d9591a5783020a873be3f` | Historical research_revision experiment script |
| `research_revision/scripts/05d_fill_distribution_audit.py` | 17,579 | `d6e024829e2d37bb0c60fd9ee5287b890213f0f3071c75658c7c2137db09032f` | Historical research_revision experiment script |
| `research_revision/scripts/06_reviewer_evaluations.py` | 22,696 | `af496dc107f65559459c8cfb060d3b71dcff84740a32db62b61e3e97f821755e` | Historical research_revision experiment script |
| `research_revision/scripts/07_qaoa_bounded_investigation.py` | 12,124 | `d9883509a0e1a7526b0b57b75e8373f299f614ee60f35bd73915829681cec801` | Historical research_revision experiment script |
| `research_revision/scripts/08_check_qubo_polynomial.py` | 10,144 | `e3e25ee2d9dd990a4003774e673f39ee47507c8028892cd0d7847957a8f400d3` | Historical research_revision experiment script |
| `research_revision/scripts/build_review_package.py` | 13,917 | `8999f334820de4ad6b6370fefcb2f2ec383ba0719e6cc7ad08cf6dbfa5382e33` | Historical research_revision experiment script |
| `research_revision/scripts/preliminary.py` | 1,527 | `eca9b1fe56fe63cfc31f84fa3991907719ef5502f88c1b29499772a4478e4f54` | Historical research_revision experiment script |
| `research_revision/results/raw/05d_audit_stats.json` | 9,273 | `2c15ed2c3b61b1f82aaca9dedfa629b818c14155e8425a230956e5a902652e23` | Historical 15q QAOA / LP raw output, trace, or distribution |
| `research_revision/results/raw/environment.json` | 634 | `6e233fa29fafaf3b26a2949e63a9a99a747b065861d9527f4805840e6dc1adf8` | Historical 15q QAOA / LP raw output, trace, or distribution |
| `research_revision/results/raw/instance_25x15_lp.json` | 2,886 | `fb168edf47463b9313129afd03b04a26816218058b0d1e68efcfacb2b8bc4306` | Historical 15q QAOA / LP raw output, trace, or distribution |
| `research_revision/results/raw/instance_4x4_lp.json` | 1,228 | `8f916515f1bcdd4b9de64c6274052560b61b94acedabec53c769a1fdf9dcf997` | Historical 15q QAOA / LP raw output, trace, or distribution |
| `research_revision/results/raw/instance_4x4_validated.json` | 5,160 | `d2b9e9a31ba830ea531a9d10bfcabc5040440e4fe90259312d4a08136d3b4118` | Historical 15q QAOA / LP raw output, trace, or distribution |
| `research_revision/results/raw/lp_preliminary.csv` | 490 | `19a7d065967a4d92054a0f576931008cf58ad8b61630e7449e02644bc4f1eaf8` | Historical 15q QAOA / LP raw output, trace, or distribution |
| `research_revision/results/raw/lp_validated_20261105T053853Z.json` | 3,161 | `7246f5cfc57f9afe83b995eb25c10e94b211defa2e1a623d29d1b065e4b9abc4` | Historical 15q QAOA / LP raw output, trace, or distribution |
| `research_revision/results/raw/penalty_polynomial_audit.json` | 9,498 | `46f2778a5530db99f4fd3ac442dbd3838b3f90c87c087cc6bb12100a5d7e90d8` | Historical 15q QAOA / LP raw output, trace, or distribution |
| `research_revision/results/raw/qaoa_20seeds_20261105T111128Z.csv` | 1,550 | `cc609fc9447eb9989a25714f895f56b8175c352101ab96dd2e5a2e8895bf2c3b` | Historical 15q QAOA / LP raw output, trace, or distribution |
| `research_revision/results/raw/qaoa_20seeds_20261105T111128Z.json` | 119,042 | `cde1f3036a6010f47b208093e1aea3df3a7e1ea19c79f0769c9b7c8b36bb25cc` | Historical 15q QAOA / LP raw output, trace, or distribution |
| `research_revision/results/raw/qaoa_20seeds_statistics.json` | 8,264 | `b157608e6d3470eaa8ef682b82165b00eb28041a5ab0c2e356bff92b4238f507` | Historical 15q QAOA / LP raw output, trace, or distribution |
| `research_revision/results/raw/qaoa_distribution_comparison_20261106T064738Z.csv` | 6,197 | `a7d171f26046c3601d7e5f475c893ccf46ee41e9dd6373243bcc1116d1a866ef` | Historical 15q QAOA / LP raw output, trace, or distribution |
| `research_revision/results/raw/qaoa_distribution_postprocess_20261106T064738Z.json` | 248,464 | `a9fe4f959cc8e3536f5b54d707af934eac058faca9d6581595dad52ab054ccd3` | Historical 15q QAOA / LP raw output, trace, or distribution |
| `research_revision/results/raw/qaoa_environment.json` | 1,386 | `55a222d0fad5cca17b302fc81ac005c157fe4f98d26a33d125d0eaa00eac8b2f` | Historical 15q QAOA / LP raw output, trace, or distribution |
| `research_revision/results/raw/qaoa_investigation.json` | 6,891 | `fb74e9224b321ea2f77532ea09f8378da79086786037b793ace7b4f0d92d18d2` | Historical 15q QAOA / LP raw output, trace, or distribution |
| `research_revision/results/raw/qaoa_pilot_20261105T060155Z.json` | 16,696 | `9f080b67974bf8a2644e8ea43e38f726f4d5345c2670e01e52cabe5aec31fafb` | Historical 15q QAOA / LP raw output, trace, or distribution |
| `research_revision/results/raw/qaoa_pilot_distribution_postprocess_20261106T062109Z.json` | 10,019 | `ddfb563fcf66990995a9708da66116c4e267cf4d58e98d3423c14a09e58f4337` | Historical 15q QAOA / LP raw output, trace, or distribution |
| `research_revision/results/raw/qubo_ising_offset.json` | 1,331 | `276bcb92cb09570c9fff956b0a05119146a11b7e30b76015e388cca9310d34c1` | Historical 15q QAOA / LP raw output, trace, or distribution |
| `research_revision/results/raw/reviewer_evaluations.json` | 35,458 | `922b985c7fc91e7f249bc8c821607311c4fcb7516611bab6152569d5e04d3005` | Historical 15q QAOA / LP raw output, trace, or distribution |
| `sanket_2026/data/assumptions/pune_operational_assumptions.json` | 9,670 | `f5214532ac298500955a7baa77b459fbf48986591abe3bbf832df8040125ee96` | Frozen scenario input, assumption, or manifest |
| `sanket_2026/data/scenarios/delaware_10x10_july_heat_forecast.json` | 10,981 | `d14049a2e8d805593d7c7c8fcd0b3e56ad039242e5cc7ef4627e45db766c2197` | Frozen scenario input, assumption, or manifest |
| `sanket_2026/data/scenarios/pune_12x16_tight_heatwave_forecast.json` | 13,975 | `ad4b99652957ab198b891e43c810ff9cf22984b375fef73cd903cdd54851dc53` | Frozen scenario input, assumption, or manifest |
| `sanket_2026/data/scenarios/pune_12x16_tight_monsoon_forecast.json` | 13,966 | `f7a18cadbef664fd0743504a0bf1859fb917da380905ef3229b7e187637d7217` | Frozen scenario input, assumption, or manifest |
| `sanket_2026/data/scenarios/pune_12x16_tight_monsoon_oracle.json` | 14,025 | `e62460581fec3b95c54b9a08f63454fd06b40c637026079436b1eb5d335da218` | Frozen scenario input, assumption, or manifest |
| `sanket_2026/data/scenarios/pune_cool_neutral.json` | 4,979 | `8e17a30163e842e000dc4ac6e5222b37a837283653e5d09443fa63bb41d64159` | Frozen scenario input, assumption, or manifest |
| `sanket_2026/data/scenarios/pune_heatwave_forecast.json` | 5,012 | `e0a4a213e27977c885b4a7f4efd6ed3eb3aa2d3dcc22440529b4061fc8118a8d` | Frozen scenario input, assumption, or manifest |
| `sanket_2026/data/scenarios/pune_heatwave_oracle.json` | 5,107 | `1e3bbeeaa6005c60078f57c3d1160930f4fa8047f104a9ace00e550983db0f90` | Frozen scenario input, assumption, or manifest |
| `sanket_2026/data/scenarios/pune_humid_monsoon_end.json` | 4,987 | `478218c1d3c684b85fccf531a083d92d74d6e5aef74f59dcaf5f23c56f315a51` | Frozen scenario input, assumption, or manifest |
| `sanket_2026/data/scenarios/pune_monsoon_forecast.json` | 5,026 | `a4cea7f375d926aeb49dc52c94970eaf50d21db75e984f87e544aff1ce419d9a` | Frozen scenario input, assumption, or manifest |
| `sanket_2026/data/scenarios/pune_monsoon_oracle.json` | 5,113 | `b610aa8091cfeaac55bfd3dc1daf991f2a519938f74bbf804d55148098f9d38c` | Frozen scenario input, assumption, or manifest |
| `sanket_2026/data/scenarios/SCENARIOS_MANIFEST.json` | 2,852 | `e0cc05a07d69f3993cbcbe5c791b3648a6666f0b27b663283e226a5c5ffb1a87` | Frozen scenario input, assumption, or manifest |
| `sanket_2026/data/scenarios/synth_capacity_binding_small.json` | 3,124 | `35d3d4d025429235fb8761811806469a9e379a7625d1604feb947d7e23baf615` | Frozen scenario input, assumption, or manifest |
| `sanket_2026/data/scenarios/synth_no_weather_effect.json` | 3,490 | `4f4429034c801f19f3ea355ee7fa0b333801a0d3b614cc894401678b5b241d78` | Frozen scenario input, assumption, or manifest |
| `sanket_2026/data/scenarios/synth_scarcity_high.json` | 3,503 | `2c9850b1a9810e793354458163589863328cecbd1eb5c8d1fc6475d9098c5cc1` | Frozen scenario input, assumption, or manifest |
| `sanket_2026/docs/baseline_git_diff.patch` | 233,314 | `ef143aecd1e7b25479737a630da2350e42653aaac97b56d51abe4caae52a3b11` | SANKET 2026 report, audit, or git baseline |
| `sanket_2026/docs/baseline_git_status.txt` | 1,498 | `3763a8a836405ae47f90384e8c98e1457efe53037048d5c2768fa315b94b03cb` | SANKET 2026 report, audit, or git baseline |
| `sanket_2026/docs/DATA_SOURCE_AUDIT.md` | 25,712 | `8f6db59995b1f3854e73aa3339ffec14ea87d89290df2f9dc540e3bc6a0e7166` | SANKET 2026 report, audit, or git baseline |
| `sanket_2026/docs/EVIDENCE_INDEX.md` | 20,699 | `eb6eb90312231a122f19be1a9eb983d19acde3266a23e2903e4240d22f78a5aa` | SANKET 2026 report, audit, or git baseline |
| `sanket_2026/docs/FINDINGS_REPORT.md` | 52,112 | `ea7fdf86650782ec53f3aa0d3ff7e82c9dfe92590165856ee46ab9796c7b68f9` | SANKET 2026 report, audit, or git baseline |
| `sanket_2026/docs/requirements_qaoa_py311.txt` | 702 | `036a857b2d26b7cedbe292ea96f771acfdceb899e4858f21023a9d81132108e5` | SANKET 2026 report, audit, or git baseline |
| `sanket_2026/docs/requirements_system_py313.txt` | 9,498 | `9430362cea2bcceea37f25d7c78f95902365194b46ca09cb85d1fab60bed2e9f` | SANKET 2026 report, audit, or git baseline |
| `sanket_2026/docs/REVIEWER_RESPONSE_MATRIX.md` | 37,808 | `b1c0f3ff8d4e08912448a50d70ce2276ef870d88747bd7c2c99eca9c10183ec5` | SANKET 2026 report, audit, or git baseline |
| `sanket_2026/docs/test_outputs/backend_sync_output.txt` | 1,205 | `41def8048832b94524d0161c626deff5518ee181bfaa6ab068864affa1de190f` | Current verbatim test / check output (Nov 11) |
| `sanket_2026/docs/test_outputs/pytest_output.txt` | 3,639 | `420f36bc0b1801299bad6c09203bbeb95e183ca0285541d9a8355035c76e913a` | Current verbatim test / check output (Nov 11) |
| `sanket_2026/docs/test_outputs/qaoa_env_setup_check.txt` | 1,002 | `65f7c36019af44c021263dbc38e44f042069ac2fe3122bef4281e547c37d7e64` | Current verbatim test / check output (Nov 11) |
| `sanket_2026/docs/test_outputs/verify_corrections_output.txt` | 2,422 | `6e2117a9e2f5313f1b9e95845a6be61f3b93f739f306b156f4d3201264903bad` | Current verbatim test / check output (Nov 11) |
| `sanket_2026/raw_data/candidates/datacite_ghl06p.json` | 3,981 | `1e63898ed3b46e565965826beb7375ff9406f5696f55b7a3451182b912c52ebd` | Public portal metadata, catalog query, or inspection manifest |
| `sanket_2026/raw_data/candidates/dataverse_laurpz.json` | 5,128 | `82bbaf20e8dc466dc49d272b71b68f59aec2b1fc4243f4032d5d2607fe8a8ac0` | Scholarly open repository record / schema (CC0 / CC-BY-4.0) |
| `sanket_2026/raw_data/candidates/dataverse_qv7h9d.json` | 10,376 | `c825726396581ee979d9f28bba8952594a6e599653877fad88f9030279208555` | Scholarly open repository record / schema (CC0 / CC-BY-4.0) |
| `sanket_2026/raw_data/candidates/de_6jxt_rimh_meta.json` | 12,892 | `b4c4817622dc65e4f5594823ebfa2205f1419d368ccb1b15f766b3537ddadb63` | Public portal metadata, catalog query, or inspection manifest |
| `sanket_2026/raw_data/candidates/de_drmh_cny3_meta.json` | 20,414 | `a4c7ea387c6b7c1736431d40fa265bbb7f45aa4d2b4b3954c01c9aeb0fdf7f52` | Public portal metadata, catalog query, or inspection manifest |
| `sanket_2026/raw_data/candidates/de_food_catalog.json` | 127,926 | `250f21b116af7e7d38f8967f884f5a51448e10602c0f072008a6e1d114714724` | Public portal metadata, catalog query, or inspection manifest |
| `sanket_2026/raw_data/candidates/de_n977_zz2f_meta.json` | 25,370 | `41f3ea6e5944bbc2f7686050aff76ad4181ff623a7e67c225b7cf86ed1875e79` | Public portal metadata, catalog query, or inspection manifest |
| `sanket_2026/raw_data/candidates/de_wbsg_xczp_meta.json` | 23,522 | `3be74dc3acca1a9c9dea8b9ed4f73f0b0d1fd4a82c624aacb92523a36e80f339` | Public portal metadata, catalog query, or inspection manifest |
| `sanket_2026/raw_data/candidates/de_ykhe_m9et_meta.json` | 18,880 | `88b5194e4e2f48298411a8cca2e71e2d11864ff7ad4b55955c880f44f0012726` | Public portal metadata, catalog query, or inspection manifest |
| `sanket_2026/raw_data/candidates/inspection_manifest.json` | 10,629 | `320833ea4c2efd59e58f627ea061ad4d7a746b86155b21ac63d5956b600095d6` | Public portal metadata, catalog query, or inspection manifest |
| `sanket_2026/raw_data/candidates/inspection_manifest_part2.json` | 6,157 | `d4e91303b0084fdf916f7eeb9f2c16fe98033697c0065d5a675b4958deaf3605` | Public portal metadata, catalog query, or inspection manifest |
| `sanket_2026/raw_data/candidates/mendeley_mr9kbjkjk8.json` | 37,161 | `176603b62c73d868d49e23c175f728d33bf99bd9ef426a76749e2a5f8af6858e` | Public portal metadata, catalog query, or inspection manifest |
| `sanket_2026/raw_data/candidates/mesa_p4v3_2bab_meta.json` | 23,569 | `d80ea9cb71d093ac44503a999dbd2499390359c5cebcea2d9b75060bfe1689d6` | Public portal metadata, catalog query, or inspection manifest |
| `sanket_2026/raw_data/candidates/nyc_mpqk_skis_meta.json` | 10,589 | `ffb5b6cf65ab982d4108aae54a75e72dc9f8babb1aaa3bb4594cf14ba3662bef` | Public portal metadata, catalog query, or inspection manifest |
| `sanket_2026/raw_data/candidates/openmeteo_delaware_archive_2025.json` | 332,711 | `b9246f09066acf02995ab52ec1d6b74db2f19ff9cb0997be77c748ccc4cf80dd` | Open-Meteo weather JSON (CC BY 4.0 non-commercial) |
| `sanket_2026/raw_data/candidates/openmeteo_delaware_prevruns_2025.json` | 34,090 | `d807a19cfd7691f37545144fb2ce4973d17a7efcdf053abcc70b65cb47839137` | Open-Meteo weather JSON (CC BY 4.0 non-commercial) |
| `sanket_2026/raw_data/candidates/openmeteo_prev_runs_pune_test.json` | 7,012 | `af8c5d09de4bbff7caff9dc48f8541b20c5296c9318e61e0253ee9f507b0bd19` | Open-Meteo weather JSON (CC BY 4.0 non-commercial) |
| `sanket_2026/raw_data/candidates/openmeteo_pune_2025_apr_sep_daily_hourly.json` | 196,364 | `9998595e9199481c5137ae33e703db53a792fea736093249f7fb376963f9bd6e` | Open-Meteo weather JSON (CC BY 4.0 non-commercial) |
| `sanket_2026/raw_data/candidates/openmeteo_pune_archive_2025_2026.json` | 366,319 | `b09370d026a41c24c727b2aee11335cf446260052ef1a0cb60b16838604f0aea` | Open-Meteo weather JSON (CC BY 4.0 non-commercial) |
| `sanket_2026/raw_data/candidates/openmeteo_pune_prevruns_seasons.json` | 693,714 | `a10e58b778c996daaf8bc85ef9f6097db563c484faa9b3da5838a629cf5e8ccd` | Open-Meteo weather JSON (CC BY 4.0 non-commercial) |
| `sanket_2026/raw_data/candidates/openmeteo_seattle_prevruns_2025.json` | 33,436 | `4193aff7c7bb34e7f23d096436c62b2d9dad16664ebf834af1018681f63d87ce` | Open-Meteo weather JSON (CC BY 4.0 non-commercial) |
| `sanket_2026/raw_data/candidates/seattle_kkzf_ntnu_meta.json` | 20,857 | `e1836f4f6aa11eab1c39706e63750a89d01f146dae20f177ea1b9e5f5aaa4b37` | Seattle Food Bank JSON / meta (PUBLIC_DOMAIN) |
| `sanket_2026/raw_data/candidates/seattle_kkzf_ntnu_rows.json` | 121,765 | `dab4c32b9b2ff4f0b57559e003fd5791760c2b1ae1a32c46d3c4a862d950b468` | Seattle Food Bank JSON / meta (PUBLIC_DOMAIN) |
| `sanket_2026/raw_data/candidates/socrata_foodbank_pounds.json` | 54,683 | `0e0750d45637eae0d49ef52dbbe6ee24cc1b3c7c6e8585fb73ad5c2a1062ba3c` | Public portal metadata, catalog query, or inspection manifest |
| `sanket_2026/raw_data/candidates/zenodo_14950594_Food_Donations.csv` | 1,156 | `7fe8e530174a46798d7a2887f009687ddbfffdb71945ed45de64c959ec33647a` | Scholarly open repository record / schema (CC0 / CC-BY-4.0) |
| `sanket_2026/raw_data/candidates/zenodo_14950594_record.json` | 5,923 | `d5df38b9ee72b4bd2825c2ec1defda1050b1a18009f3045b9e806b36de0ea674` | Scholarly open repository record / schema (CC0 / CC-BY-4.0) |
| `sanket_2026/raw_data/candidates/zenodo_14950594_Rider_Deliveries.csv` | 687 | `91bf1022c8b9aff323de07c50a53952549760cdffccaeaeae48b0fee1c4a2441` | Scholarly open repository record / schema (CC0 / CC-BY-4.0) |
| `sanket_2026/raw_data/candidates/zenodo_18354909_record.json` | 4,515 | `b993833a28a36e9b387c1b42f21b42dce41926dbbb2dfdc5da87d8345692dca3` | Scholarly open repository record / schema (CC0 / CC-BY-4.0) |
| `sanket_2026/raw_data/candidates/zenodo_23105385_data_dictionary.csv` | 42,998 | `f826f54ee7d6baa548c1844d33fafb1adab8995d5d9f17ae00f755926ac25262` | Scholarly open repository record / schema (CC0 / CC-BY-4.0) |
| `sanket_2026/raw_data/candidates/zenodo_23105385_README.md` | 3,742 | `5a78c79c04f5d681da1d71a7b251fd3cd93d49cd3814a71b6de565cedf1587e4` | Scholarly open repository record / schema (CC0 / CC-BY-4.0) |
| `sanket_2026/raw_data/candidates/zenodo_23105385_record.json` | 27,117 | `db49893fa31df8c8b326ef3887a04cc2d7d814a9738458f4733e73c1bb38e5ce` | Scholarly open repository record / schema (CC0 / CC-BY-4.0) |
| `sanket_2026/raw_data/candidates/zenodo_23660393_record.json` | 11,382 | `1b6fc6b191387bb5d45dbf4e1417842ef917de42a34f1ebc0ba168da5f09f1fb` | Scholarly open repository record / schema (CC0 / CC-BY-4.0) |
| `sanket_2026/raw_data/discovery/datacite_food_datasets.json` | 143,742 | `e7e467b8044e8ef563d5ce8983620a5e144af748b74b7fff68e878a52ac1d440` | Public portal metadata, catalog query, or inspection manifest |
| `sanket_2026/raw_data/discovery/datacite_food_datasets_error.json` | 406 | `c6d889c9ddc9dc1d28555e208945f87833a1a8517839b0ca1f756a207abd2b84` | Public portal metadata, catalog query, or inspection manifest |
| `sanket_2026/raw_data/discovery/discovery_summary.json` | 750 | `22de0a26f307f25e3e4cd94139c4ae98bcebd7537afd24fcaa528d22e78640a6` | Public portal metadata, catalog query, or inspection manifest |
| `sanket_2026/raw_data/discovery/github_grubhub_mdrplib.json` | 6,652 | `37280a103c48398642da8e986dd889112b129ab086e770e648cadce8bed78157` | Public portal metadata, catalog query, or inspection manifest |
| `sanket_2026/raw_data/discovery/github_grubhub_mdrplib_error.json` | 219 | `6212286fa09069f6bd861ab65407555013715ac43b36572ddea9d704a7b1341e` | Public portal metadata, catalog query, or inspection manifest |
| `sanket_2026/raw_data/discovery/github_unival_foodbank_error.json` | 159 | `52f8415e52c873ece8eefcf84ec1d3a16109aaaab603127c4c4ff66c3d7cf3ac` | Public portal metadata, catalog query, or inspection manifest |
| `sanket_2026/raw_data/discovery/harvard_dataverse_food.json` | 56,009 | `069bcad9a1194caed4439b4fa9c6b18711ccb3eb465cc64fde7bffc74c5e75fa` | Scholarly open repository record / schema (CC0 / CC-BY-4.0) |
| `sanket_2026/raw_data/discovery/harvard_dataverse_food_error.json` | 323 | `042b3012e6ed5c1d7eded7f762c0651228fb219bc8285d2366b743905d0cfadf` | Scholarly open repository record / schema (CC0 / CC-BY-4.0) |
| `sanket_2026/raw_data/discovery/mendeley_pdz4cys2r7_v1.json` | 51,854 | `91a105fc98279fbb1b5fb23d7c7174e16aff78d5acf9a5d3f0accda9b783c0fb` | Public portal metadata, catalog query, or inspection manifest |
| `sanket_2026/raw_data/discovery/mendeley_pdz4cys2r7_v1_error.json` | 234 | `e8782f75aee15b351f0eca30a9340a8a1e8c6b7977360fe4657c9ba3ae1976ee` | Public portal metadata, catalog query, or inspection manifest |
| `sanket_2026/raw_data/discovery/nyc_4kc9_zrs2_meta.json` | 24,922 | `4beb4cb6e7811e70d3b058e5a0056972ed5d113a3d42d3cb0d8d02c0accf3574` | Public portal metadata, catalog query, or inspection manifest |
| `sanket_2026/raw_data/discovery/nyc_4kc9_zrs2_meta_error.json` | 229 | `2cbb1fc9ad87b8c0178dc63fa2f12334f5b96f2ea135b549c20b0cfb4b204adf` | Public portal metadata, catalog query, or inspection manifest |
| `sanket_2026/raw_data/discovery/nyc_wxyq_u5nd_meta_error.json` | 139 | `1b6a41e3fd85a84b3711da84e0f23cf2726ecb68c2aa0f01680d5b0f7b96f85c` | Public portal metadata, catalog query, or inspection manifest |
| `sanket_2026/raw_data/discovery/open_meteo_pune_sample.json` | 15,861 | `d9e41b5724e3d09af8a4124837cd74f1e8adeec6749d3db2641b05c2d104cf12` | Public portal metadata, catalog query, or inspection manifest |
| `sanket_2026/raw_data/discovery/open_meteo_pune_sample_error.json` | 414 | `cf7434165ecd1c582660d4d1da3538bb37fb8492742691f4dfde89131cab6c73` | Public portal metadata, catalog query, or inspection manifest |
| `sanket_2026/raw_data/discovery/socrata_catalog_food.json` | 205,074 | `bf0f5b8cb8416a643506a1d163c94eaf33dbf7446e43d5d16b1270794e48141f` | Public portal metadata, catalog query, or inspection manifest |
| `sanket_2026/raw_data/discovery/socrata_catalog_food_error.json` | 323 | `20ed1c40cd9ee8a992ddec8d5db1c8b58ab5c370e3c15041ff58c7360cae13d1` | Public portal metadata, catalog query, or inspection manifest |
| `sanket_2026/raw_data/discovery/zenodo_food_datasets.json` | 185,296 | `ab48b18ad70f7258083be89e283430f454b0d5c89bbec12eee66782d53f96f94` | Scholarly open repository record / schema (CC0 / CC-BY-4.0) |
| `sanket_2026/raw_data/discovery/zenodo_food_datasets_error.json` | 381 | `81d1f90a33a9a89eb96a84c33d7c29f545b40f4387737af44ab8bf33b8d59b24` | Scholarly open repository record / schema (CC0 / CC-BY-4.0) |
| `sanket_2026/results/02_classical_baselines.json` | 215,668 | `74c63d26c0462766a1d19456f584df5defad0d34a58903ef6d99f57fd5ad3db7` | SANKET 2026 classical / QUBO output or table |
| `sanket_2026/results/03_qubo_verification.json` | 115,663 | `0c8bc93f45632a28f2ff427d80c5c73fb8e6adbab9363e817963a599cea2765b` | SANKET 2026 classical / QUBO output or table |
| `sanket_2026/results/summary/04_classical_baselines_summary.csv` | 31,460 | `4118ef89658951f4e2447abde31bceddcdd9f9aea51bc03df8d49a216aac3e40` | SANKET 2026 classical / QUBO output or table |
| `sanket_2026/results/summary/04_qubo_verification_summary.csv` | 2,028 | `136f43bda645718c787214b5849aa66c0466c9c99cd4dc5b9188e7abb3a6b347` | SANKET 2026 classical / QUBO output or table |
| `sanket_2026/results/summary/04_results_tables.md` | 39,221 | `ed399cfb8320b2cb020d9e10f0a78e620304f75c1e77fe6f01bc329c48f1ac59` | SANKET 2026 classical / QUBO output or table |
| `sanket_2026/scripts/01_discover_and_inspect_datasets.py` | 5,791 | `007e2599bd98864728f5a0be27e6a9ac4de3fde50b48e80df99b75ee2a74c7fc` | SANKET 2026 discovery, experiment, or packaging script |
| `sanket_2026/scripts/01b_summarize_discovery.py` | 2,152 | `0df0dbbac23370fa7f3062f174632ddab8284427c3b025470e07fbaa69a586a3` | SANKET 2026 discovery, experiment, or packaging script |
| `sanket_2026/scripts/01c_inspect_candidates.py` | 7,045 | `2387be626bea436e635c88febb6af7c31619dd1b5c986af0791f6e195f4167c8` | SANKET 2026 discovery, experiment, or packaging script |
| `sanket_2026/scripts/01d_analyze_candidates.py` | 4,854 | `05baa6df6db893ce71c300da20f96e79a5126b232a300bc0af99afbe87cd3a04` | SANKET 2026 discovery, experiment, or packaging script |
| `sanket_2026/scripts/01e_inspect_more_records.py` | 5,296 | `e9238ba6f37d6028ac2122a54d526ff63734d88e7e22f502824754ceb54c9c82` | SANKET 2026 discovery, experiment, or packaging script |
| `sanket_2026/scripts/01f_inspect_part2_summary.py` | 5,665 | `d9ccc97314e5d0049e2e4d10c029bdb94f69c8a9b27d26248ec5f65a00fcba14` | SANKET 2026 discovery, experiment, or packaging script |
| `sanket_2026/scripts/01g_audit_stats.py` | 7,571 | `038006ba9ef49a81fca82761e8fc2af443a7f7adccbe40f1eb95b6ac2944bcfd` | SANKET 2026 discovery, experiment, or packaging script |
| `sanket_2026/scripts/02_classical_baselines.py` | 44,006 | `0900b5f36077c4a5c24bee0675eef3dee3f1a543fb4fdfa733d4c9b7ba033b29` | SANKET 2026 discovery, experiment, or packaging script |
| `sanket_2026/scripts/03_qubo_verification.py` | 51,815 | `c647f09a4937bfcb0741db52a013fc1514e9d8f613eac06f8bde0513ef22eb42` | SANKET 2026 discovery, experiment, or packaging script |
| `sanket_2026/scripts/04_export_summary_tables.py` | 36,091 | `9f89915ed0cbaee081e604342c84a174ca86920b32e16b7f3d3af7d8d1f38bbf` | SANKET 2026 discovery, experiment, or packaging script |
| `sanket_2026/scripts/05_build_sanket_review_archive.py` | 20,764 | `91e717a8156b917acb5fa1253feae4e8f7faf8edead9448c6730073add136e4b` | SANKET 2026 discovery, experiment, or packaging script |

---

## 5. Excluded Third-Party Raw Files & Reproducible Fetch Record

The `8` Socrata row dumps below carry `licenseId=None` or `licenseId=SEE_TERMS_OF_USE` in source metadata. They are **preserved unmodified on the author's local filesystem** but **omitted from redistribution** inside `sanket_2026_review_package.zip`. None of them are read by `02_classical_baselines.py`, `03_qubo_verification.py`, `04_export_summary_tables.py`, or `tests/` (the `10` unique Delaware agency coordinates used in `delaware_10x10_july_heat_forecast.json` are already frozen inside that scenario JSON). Large/password-protected Zenodo objects (`10.5281/zenodo.23105385` `1.90 GB` parquet zip; protected `10.5281/zenodo.18354909` `.xlsx`) are likewise excluded, with their API record metadata retained in `sanket_2026/raw_data/candidates/`.

| Excluded Workspace Path | Metadata License Tag | Bytes | Local Verified SHA-256 | Official Source URL |
| --- | --- | ---: | --- | --- |
| `sanket_2026/raw_data/candidates/de_6jxt_rimh_rows.json` | licenseId=None (Delaware FirstMap / data.delaware.gov) | 318,695 | `a2dee6e1cef8acd5b27f14006e45169af2951f97bb63207143b72150c980bd03` | https://data.delaware.gov/resource/6jxt-rimh.json?$limit=1000 |
| `sanket_2026/raw_data/candidates/de_drmh_cny3_rows.json` | licenseId=None (Delaware FirstMap / data.delaware.gov) | 49,333 | `2e150e38e1e5df0dbfa0e7e93d4fb5f67ccb6f6f7a931f67760e94324b9979e2` | https://data.delaware.gov/resource/drmh-cny3.json?$limit=2000 |
| `sanket_2026/raw_data/candidates/de_n977_zz2f_rows.json` | licenseId=None (Delaware FirstMap / data.delaware.gov) | 341,204 | `ab5e295b4513940c278a711b5f7776a8ae79fc718028f36732b79604689ca1c2` | https://data.delaware.gov/resource/n977-zz2f.json?$limit=1000 |
| `sanket_2026/raw_data/candidates/de_wbsg_xczp_rows.json` | licenseId=None (Delaware FirstMap / data.delaware.gov) | 13,996 | `5d8e218a0021ea33a6baface6266d3c429ded4bebe20fde9068c509c93b4d029` | https://data.delaware.gov/resource/wbsg-xczp.json?$limit=1000 |
| `sanket_2026/raw_data/candidates/de_ykhe_m9et_rows.json` | licenseId=None (Delaware FirstMap / data.delaware.gov) | 47,561 | `dc330aa22edcdf01852d527b66c01490c0f0c6cd84cc06f9d739085ea62afac3` | https://data.delaware.gov/resource/ykhe-m9et.json?$limit=2000 |
| `sanket_2026/raw_data/candidates/mesa_p4v3_2bab_rows.json` | SEE_TERMS_OF_USE (City of Mesa Open Data) | 15,545 | `ce7d76db9bead66e6880bbfa190f78b9da7483ec8a8fb382b4dd3976c9d7b8aa` | https://citydata.mesaaz.gov/resource/p4v3-2bab.json?$limit=1000 |
| `sanket_2026/raw_data/candidates/nyc_4kc9_zrs2_rows.json` | licenseId=None (NYC Open Data Terms of Use) | 201,583 | `c85f479b1acc3edfcb282a4997255cfb3a665096e7c421ebb6ea0569c88bdcc6` | https://data.cityofnewyork.us/resource/4kc9-zrs2.json?$limit=2000 |
| `sanket_2026/raw_data/candidates/nyc_mpqk_skis_rows.json` | licenseId=None (NYC Open Data Terms of Use) | 18,664 | `faa12c3b4b3e004a9c4b8975cd7478d7ec3006b46786dd4c414e64c3b0d4a7ec` | https://data.cityofnewyork.us/resource/mpqk-skis.json?$limit=2000 |

**Open-Meteo Weather Attribution (`openmeteo_*.json`, included in `sanket_2026/raw_data/candidates/`):** Weather forecasts (`previous_day1`) and ERA5 reanalysis arrays are retrieved from [Open-Meteo](https://open-meteo.com/en/terms) under **CC BY 4.0** (Copernicus / ECMWF attribution required; non-commercial API tier used solely for academic research).

---

## 6. Key Disclosures & Qualification Summary

1. **Semi-Synthetic Data Boundaries:** Category 2 benchmarks (Pune `4×4`/`12×16`, Delaware `10×10`) pair authentic geographic coordinates and Open-Meteo `previous_day1` NWP forecasts + ERA5 reanalysis (**unavailable at decision time, used strictly as post-event oracle reference**) with documented synthetic operational quantities (`pune_operational_assumptions.json` v1.1; Delaware `q1_dist_wt`–`q4_dist_wt` omitted). Category 1 operational validation remains **Open**.
2. **`13`-Qubit QUBO Exactness vs. `13q`/`15q` Granularity:** `11/8,192` counts encoding-valid `(x, s)` states vs `10/512` marginalized `x`-states; `gs_prob_shots` reports empirical `count / 10,000` frequencies (`0/10,000` never implies zero underlying probability). Unlike historical `15q` `research_revision` JSONs (per-step COBYLA traces, full `float64` replayable params, `top_20` exact quasi-distributions), `03_qubo_verification.json` stores `6`-decimal angles and `top5_states`.
3. **Code & Runtime Qualifications:** `src/quantum_solver.py::build_qubo_capacity_constrained` (lines 222–273) remains an incomplete stub (`slack_qubits: 0`), while verified capacity encoding resides in `sanket_2026/scripts/03_qubo_verification.py`. Live HTTP socket tests stay skipped (`VERIFY_LIVE_HTTP != 1`), leaving live HTTP/frontend E2E unverified in sandbox. **Zero quantum advantage or speedup is claimed.**
