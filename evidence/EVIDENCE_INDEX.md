# SproutQ P0 — Evidence Index

Generated: 2026-11-27

## Test Evidence

| File | Description |
|------|-------------|
| `evidence/test_offer_workflow_output.txt` | Full pytest output — 13 passed, 0 failed |
| `evidence/_test_dbs/` | Isolated SQLite DBs used by each test (auto-cleaned) |

## Test Results Summary

```
13 passed in 0.78s
platform win32 — Python 3.13.7, pytest-9.0.1
```

| Test | Status |
|------|--------|
| test_basic_offer_and_accept | ✅ PASS |
| test_basic_offer_and_reject | ✅ PASS |
| test_concurrent_two_donors_one_ngo | ✅ PASS |
| test_restart_persistence | ✅ PASS |
| test_reject_idempotent | ✅ PASS |
| test_accept_no_double_deduction | ✅ PASS |
| test_timeout_expiry | ✅ PASS |
| test_late_acceptance_raises | ✅ PASS |
| test_second_donor_after_reject | ✅ PASS |
| test_capacity_read | ✅ PASS |
| test_rejected_ngo_blocked | ✅ PASS |
| test_pending_offers_for_ngo | ✅ PASS |
| test_accept_idempotent | ✅ PASS |

## Reproduction Command

```powershell
Set-Location "C:\Users\Omkar\Desktop\Hack4Hummanity"
python -m pytest tests\test_offer_workflow.py -v
```

## End-to-End Verification (Python, no server)

```
Created donation: DON-AE4E2D28
Offer status: pending expires: 2026-11-27T05:30:32Z
After offer — remaining: 20.0 reserved: 80.0
After accept — offer status: accepted
After accept — reserved: 80.0 remaining: 20.0
Donation status: accepted
E2E OK
```

## Bug Fix Evidence

### `_is_expired()` UTC/local-time offset bug

**Root cause:** `time.mktime()` interprets a UTC struct_time as local time (IST = UTC+5:30).
On an IST machine, an offer with `expires_at = "2026-11-27T05:25:27Z"` (which is actual UTC now)
would be treated as if it expired 5h30m ago, causing all accepts to fail immediately.

**Fix:** Replaced `time.mktime(t)` with `calendar.timegm(t)` in `src/db.py::_is_expired`.
Added `import calendar` to the module.

**Evidence:** 4 tests failed before fix, all 13 pass after.

## Browser Demo

See `evidence/screenshots/` for visual verification screenshots.
See `evidence/DEMO_SCRIPT.md` for the 90-second walkthrough.

## Changed Files Summary

```
src/db.py                                      (NEW)
src/api.py                                     (MODIFIED)
frontend/src/utils/api.js                      (MODIFIED)
frontend/src/screens/AdminPortalScreen.jsx     (MODIFIED)
frontend/src/screens/SupplierPortalScreen.jsx  (MODIFIED)
tests/test_offer_workflow.py                   (NEW)
evidence/BRANCH_SUMMARY.md                     (NEW)
evidence/DEMO_SCRIPT.md                        (NEW)
evidence/EVIDENCE_INDEX.md                     (this file)
```

## Preserved Files (unchanged)

- `SproutQ_IEEE_Research_Paper.docx`
- `MANIFEST.md`
- `SproutQ_review_package.zip`
- `sanket_2026_review_package.zip`
- `research_revision/` — all historical QAOA results
- `sanket_2026/` — frozen scenario inputs, evidence
- `src/classical_solver.py`
- `src/quantum_solver.py`
- `src/validator.py`
- `data/`
