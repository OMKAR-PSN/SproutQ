# SproutQ local integration verification

Date: 2026-11-11. Scope: local solver demonstration only.

## Verdicts
| Feature | Verdict | Scope |
|---|---|---|
| Classical local demonstration | ready | LP, storage-capacity atomic binary, separable baseline; external map tiles currently show API-key-required placeholders |
| Comparison with quantum unavailable | ready | Successful classical children remain visible; unavailable quantum objective/gap remain blank |
| Live QAOA demonstration | ready | Bounded one-qubit baseline smoke in separate integration environment; larger instances not certified |

## Browser evidence actually executed
Chrome headless via Playwright, real Vite 127.0.0.1:5174 and fresh uvicorn 127.0.0.1:8012. VITE_API_BASE_URL points to 8012. Three classical choices submitted through UI; displayed two-decimal utility checked against actual response. Screenshots and all captured localhost response bodies are in browser_network.json and recheck/browser_network.json. Other displayed values can be cross-checked in screenshots; not all have automated assertions.

- continuous.png, binary_capacity.png, binary_baseline.png: real classical flows.
- comparison.png: real comparison, quantum child unavailable in system Python; successful LP and capacity results preserved. Historical campaign values do not populate live metric cards.
- capacity_check.json: independently checked whole batches, source exclusivity, recipient storage. Capacity constraints reduce binary optimum versus separable optimum, establishing consequential capacity competition. Demand and vehicle constraints are intentionally absent in atomic binary models.
- backend_loss.png/recovery.png and recheck equivalents: stopped only test backend, solve shows error, restarted and regenerated then solved successfully.
- recheck/repeated_submission.json: intercepted two-second request delay; forced double-click generated exactly one classical HTTP request. This is controlled browser timing, not an API concurrency benchmark.
- recheck/qaoa_browser.png: small genuine simulator result displayed, utility assertion matches actual API response. Request interception only set small instance size and optimizer budget; no quantum response was mocked.
- weather_recheck/connected.png: final configurable health badge re-observed connected.
- weather_recheck/stale_weather.png: synthetic recorded test response with observed_at=1000, age_seconds=4000, stale=true; timestamp/age/stale visible.
- weather_recheck/missing_weather.png: both weather endpoints aborted deterministically; retained/default scenario explicitly marked unavailable, not a current observation.

Console files are saved separately for each run. Expected failures include deliberately interrupted backend/weather and external map resources. Map tile provider returns API-key-required placeholders. This remains a presentation limitation, not a solver success claim. No credentials were read or written.

## QAOA smoke
Created research_revision/integration_env from Python 3.11; original research environment untouched. install.log records exact installed versions: Qiskit 0.45.3, algorithms 0.2.2, optimization 0.6.1, NumPy 1.26.4, FastAPI 0.162.4, uvicorn 0.54.0. Sampler statevector path; no Aer dependency needed for this path. Runs used one eligible pair, reps=1 and maxiter=5. Initial angles remain library defaults (not recorded); smoke proves execution/decoding only, not reproducible scientific performance. Original smoke and rerun results retained separately. The recheck also submitted one bounded UI run; these are smoke repeats, not a campaign.

qaoa_smoke.json records SUCCESS, utility 31.109193251244946, one 180 kg assignment, no baseline feasibility violations. Raw solver-reported objective is -31.109193251244946; independent utility and original maximizing penalized objective are positive. This verifies why absolute-value treatment must not determine utility. Recipient demand is 120 kg, so demand satisfaction is 150%: demand is not a baseline constraint. No capacity-aware QAOA is integrated or claimed.

## Fixes and tests
- src/api.py: allowed dedicated frontend origin 5174; bounded maxiter request field (5–100) passed through QAOA handler.
- src/weather_service.py: observation timestamp, age and stale flag for real weather; synthetic fallback has null observation timestamp and age.
- AppContext.jsx: explicit demo default/unavailable retained weather provenance.
- SolveScreen.jsx: source, timestamp, age and stale display.
- App.jsx: fixed hardcoded health endpoint to use VITE_API_BASE_URL; final connected badge checked in browser.
- tests/test_integration_weather.py: deterministic missing-credential and stale-response tests.
- Final targeted regressions: 13 passed; frontend build passed with chunk-size advisory. These are distinct from browser checks.

Earlier real HTTP evidence for invalid model 422, missing instance 404, invalid generation 422 and CORS preflight remains in the semantics folder; no exhaustive backend audit repeated. No arbitrary-allocation endpoint was added. Existing validator boundary regressions reused.

## Reproduction
From repository root:

    research_revision/integration_env/Scripts/python.exe research_revision/integration_verification/2026-11-11_final/browser_check.py
    research_revision/integration_env/Scripts/python.exe research_revision/integration_verification/2026-11-11_final/browser_recheck.py
    research_revision/integration_env/Scripts/python.exe research_revision/integration_verification/2026-11-11_final/weather_browser.py
    python -m pytest tests/test_integration_weather.py tests/test_live_semantics.py -q
    npm --prefix frontend run build

Runner starts uvicorn using system Python for classical/unavailable comparison, then separate integration Python for genuine QAOA. Vite command: npm run dev -- --host 127.0.0.1 --port 5174 --strictPort. Scripts use installed Chrome. Each runner saves logs and stops its own child process trees in finally; no older port 8000/5173 processes were stopped. Data JSON bytes present before each run are restored afterwards; new generated 1x1 JSON may remain. Scientific experiment outputs and manuscript untouched. Re-running scripts overwrites their integration evidence files; copy scripts/output directory before additional runs if preserving this run.

## Remaining limits
Only local tested fixtures. No deployment, NGO operational validation, quantum advantage, sustained responsiveness or cancellation claim. Header polling can temporarily show offline during deliberate backend swaps. Existing demo labels claiming verified NGOs remain outside this task. Historical benchmarks have not been independently revalidated here. Browser tests do not certify all invalid input fields; prior HTTP/validator evidence covers representative invalid boundaries. QAOA UI request budget was constrained by the test harness; normal UI retains default budget. Map tiles need a separately configured provider/key for a polished geographic demonstration.
