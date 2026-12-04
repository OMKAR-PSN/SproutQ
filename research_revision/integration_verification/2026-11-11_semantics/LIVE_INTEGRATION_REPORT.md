# Integration continuation — 2026-11-11 semantics

Partial completion. Previous evidence and manuscripts preserved.

## Changes
API: independent decoded binary utility, original maximizing penalized objective and solver-reported objective are separate fields. No absolute-value transformation. Independent validator checks decoded indicators; infeasible results do not expose a valid objective. Missing dependency, invalid instance/no pairs, unsuccessful solver, RuntimeError and unexpected execution error produce distinct statuses. Comparison reuses the same verified quantum handler. Unknown classical model query returns 422; unknown handler model raises ValueError. CORS wildcard removed and credentials disabled (application uses demo roles, not cookie authentication). Client supports VITE_API_BASE_URL with localhost:8000 default, formats validation errors, and rejects failed solver responses. Weather fallback renamed synthetic_diurnal_fallback with explicit non-observation label; solve panel shows provenance label.

## Executed checks
- tests/test_live_semantics.py plus tests/test_api_integration.py: 15 passed, 1 skipped, 68 warnings. The skipped test is the gated network test; it is not counted passed. New tests use mocked quantum outputs/errors, direct classical handlers and validator boundaries; not browser tests.
- Cases: negative decoded utility (preserved), solver failure versus missing dependency, unexpected execution error, unknown model, fractional/out-of-range indicators, partial batches, insufficient atomic storage, zero supply, expired and incompatible sources.
- Frontend production build completed; see build.txt. Build is not browser verification.
- Dedicated real HTTP runner: see http.json and server.log for actual results. Includes both permitted/disallowed CORS preflights, three classical models, invalid model, quantum unavailable, comparison. Initial recorder attempt failed on urllib Request.method; corrected to get_method and reran. Server is always terminated in finally.
- Python 3.11.6 research executable runs and imports Qiskit 0.45.3. Importing FastAPI failed with ModuleNotFoundError. Live QAOA smoke not executed; no dependencies were installed or research environment modified.

## Services
This continuation launches only its temporary uvicorn server on 127.0.0.1:8011 and terminates it. Earlier port 8000/5173 processes were not stopped or restarted; their current ownership/state was not verified. Avoid treating responses from those older servers as evidence for these API edits.

## Remaining verification
No browser run or screenshots in this continuation. Final UI changes require re-observation against the updated API. No deterministic stale/missing-weather tests yet; source/timestamp propagation needs full review. Backend-loss/repeated-submit and complete invalid input matrix remain unverified. Failure handling for comparison child statuses still needs UI inspection. Actual Qiskit decoding convention was inspected in code but not executed in this continuation; solver returns MinimumEigenOptimizer result for a maximizing QUBO, and utility now comes from independent edge rewards rather than fval sign. Capacity QUBO remains unsupported in application. No frozen scientific files changed.

## Readiness
| Feature | Verdict | Reason |
|---|---|---|
| Classical local demonstration | not ready | HTTP/handler smoke passed; required browser and failure matrix unfinished |
| Comparison demonstration | not ready | Final browser verification and child failure states unfinished |
| QAOA demonstration | unavailable | Serving environment lacks Qiskit; research environment lacks FastAPI |

## Reproduce
From repository root:

    python -m pytest tests/test_live_semantics.py tests/test_api_integration.py -q
    python research_revision/integration_verification/2026-11-11_semantics/http_check.py
    npm --prefix frontend run build

To point Vite at a dedicated API, set VITE_API_BASE_URL before starting Vite. Actual browser verification must use the corresponding allowed origin (localhost/127.0.0.1:5173).

No production readiness, field validation, sustained responsiveness or cancellation claim is supported.
