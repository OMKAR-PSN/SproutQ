# Live integration verification — 2026-11-11

Status: partial verification; not yet certified ready for a complete local demonstration.

## Actual live HTTP
Actual uvicorn src.api:app server on 127.0.0.1:8000, system Python 3.13; Vite on 127.0.0.1:5173. Sandbox initially blocked sockets with WinError 10013; elevated execution succeeded. See backend/frontend stdout and stderr logs and http_evidence.json. Health, generated 4x4 seed 42 instance, continuous LP, capacity binary, baseline binary, quantum-unavailable and comparison endpoints returned 200. Missing instance returned 404; zero source count returned 422. Frontend document returned 200. Concurrent LP and health requests both completed; this short request does not establish sustained responsiveness or cancellation. Response headers record the tested Origin; explicit preflight remains untested.

## Browser observations
In-app browser actually opened frontend, clicked Seva Sahayog demo login, generated 4x4 scenario, opened Quantum Solver, ran continuous LP and QAOA. LP displayed 535 kg, utility 11552.62 and runtime 0.0561 s with active weather multiplier 1.44. These differ from fixed-weather HTTP tests by design. QAOA displayed unavailable with no live objective. Browser exposed additional hardcoded 535 kg and validator claims in comparison table; removed them. Final table changes compiled but were not re-observed in browser. No screenshots were saved. Capacity/baseline selections, comparison click, console/network inspection and failure/repeated-submit browser checks remain unverified.

## Handler tests
With VERIFY_LIVE_HTTP=1, tests/test_api_integration.py: 5 passed, 64 dependency deprecation warnings. Four tests call handlers; one now makes a real urllib request to running localhost. Before correction this gate misleadingly used TestClient. See test_output.txt. This is not a comprehensive browser or failure suite.

## Mocked external service tests
No new mocked weather-failure tests executed. No credentials were read or printed. Browser automatically loaded the application's weather data; its freshness/provenance was not independently established.

## Fixes
SolveScreen: correct nested comparison gap; clear previous results for requested solves; guard overlapping solve handlers; remove historical quantum metrics from live cards; correct binary utility label and model caveats.
ComparisonTable: prevent capacity/baseline result populating LP column; remove hardcoded shipped mass, capacity-overload assertion and validation success; show values/warnings only when supplied.
MetricsSidebar: correct LP/binary label and suppress unavailable quantum runtime.
tests/test_api_integration.py: real HTTP health check gated by VERIFY_LIVE_HTTP.
Application backend and scientific outputs/manuscript were not changed in this verification.

## Action → endpoint → solver
- Generate: POST /instance/generate → generator/in-memory store.
- Classical dropdown continuous: POST /solve/classical?model=continuous → classical_solver.solve (PuLP/CBC LP).
- Capacity binary: same endpoint model=binary_capacity → solve_binary_capacity_constrained (CBC binary).
- Research baseline: model=binary_baseline → solve_binary_separable_exact.
- QAOA: POST /solve/quantum → build_qubo/solve_qaoa; unavailable in running system Python.
- Full comparison: POST /solve/compare → LP, capacity binary, baseline exact and QAOA.
- Benchmarks: GET /benchmarks → historical evidence, not current run.

API client hardcodes http://localhost:8000. CORS includes localhost/127.0.0.1 ports 5173 and 3000 plus wildcard. React 19/Vite 8 use application-state navigation, not URL routes. Capacity binary enforces storage and source exclusivity; recipient demand and per-transfer vehicle caps are absent. Baseline lacks recipient limits. Capacity-aware application QAOA is not wired to this UI; research scripts were not substituted.

## Outstanding checks and limitations
No full failure matrix executed: empty eligibility, zero supply fixture, expired food, nonfinite inputs, invalid indicators/partial batches, injected solver failure, deterministic stale/missing weather, backend loss and repeated submission still need integration coverage. Existing validator code checks several of these, but reading it is not testing. Qiskit environment directory exists (pyvenv.cfg identifies Python 3.11.6); executable/dependency compatibility and bounded live QAOA smoke remain unchecked. API still maps all quantum exceptions to missing-Qiskit and takes absolute objective values; these need focused correction and regressions before QAOA demonstration. Unknown classical model strings silently default to LP. No claim of full E2E readiness is supported.

## Reproduction (PowerShell, repository root)
    python -m uvicorn src.api:app --host 127.0.0.1 --port 8000
    npm --prefix frontend run dev -- --host 127.0.0.1 --port 5173 --strictPort
    python research_revision/integration_verification/2026-11-11_live/live_check.py
    $env:VERIFY_LIVE_HTTP='1'
    python -m pytest tests/test_api_integration.py -q
    npm --prefix frontend run build

Services were started as hidden background processes; logs are in this folder.

## Manual browser checklist
Open http://127.0.0.1:5173, demo login, Scenario Setup, seed 42, generate. In DevTools preserve network log. Select each classical formulation, solve, compare displayed mass/utility/runtime/status against response and inspect validator warnings. Capacity must bind; confirm atomic assignments, source exclusivity and aggregate storage independently. Run unavailable QAOA and verify no historical metric appears as live output. Run comparison and ensure LP/binary columns remain separate. Interrupt backend and retry: previous result must clear and error must appear. Double-click solve during a slow request: only one request should launch. Test weather failures using deterministic fixtures. Capture successful/error screenshots and console/network logs. These remaining checks are not claimed passed.

Paper limitations: localhost smoke testing only; no deployment, throughput, cancellation, field-delivery or food-safety validation. Continuous and binary utilities differ; atomic capacity model omits demand and vehicle constraints. No new quantum performance evidence was collected.
