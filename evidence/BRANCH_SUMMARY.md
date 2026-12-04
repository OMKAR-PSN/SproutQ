# SproutQ P0 — Branch Summary

## Branch Name
`p0-offer-workflow` (working-tree diff on `main` at base commit `0f68829`)

> **Note:** Git branch creation was blocked by a sandbox ACL Deny ACE on
> `.git\refs\heads` for the sandbox user SID. All changes are uncommitted
> working-tree modifications on `main`. To create the branch after granting
> access, run:
> ```powershell
> git checkout -b p0-offer-workflow
> git add src/db.py src/api.py frontend/src/ tests/test_offer_workflow.py evidence/
> git commit -m "feat(p0): SQLite offer/reservation workflow + correctness fixes"
> ```

---

## Changed Files

| File | Type | Purpose |
|------|------|---------|
| `src/db.py` | **New** | Full SQLite persistence module — donations, ngo_capacity, offers, rejected_ngos tables; atomic reservation via `UPDATE … WHERE remaining >= qty` |
| `src/api.py` | **Modified** | New endpoints: `POST /supplier/donate`, `GET /supplier/donations/{id}`, `POST /supplier/donations/{id}/cancel`, `GET /offers/{id}`, `POST /offers/{id}/accept`, `POST /offers/{id}/reject`, `GET /ngo/{ngo_id}/offers`, `GET /ngo/capacities`; correctness fixes to consumer stats, benchmarks, category filtering |
| `frontend/src/utils/api.js` | **Modified** | Added offer workflow API methods: `acceptOffer`, `rejectOffer`, `getNgoOffers`, `getNgoCapacities`, `getSupplierDonation`, `cancelDonation`, `getOffer` |
| `frontend/src/screens/AdminPortalScreen.jsx` | **Modified** | Added Incoming Offers panel with NGO selector, Accept/Reject buttons, status badges, demo-auth warning |
| `frontend/src/screens/SupplierPortalScreen.jsx` | **Modified** | Updated success banner to show offer status ("Offer Pending" / "No NGO available"), donation ID, NGO name, expiry time, disclaimer |
| `tests/test_offer_workflow.py` | **New** | 13 automated tests covering all acceptance criteria |

---

## Bug Fixes Applied

| Bug | Fix |
|-----|-----|
| `_is_expired()` used `time.mktime()` to parse UTC timestamps, interpreting them as local time (IST = UTC+5:30) → offers expired immediately | Fixed: use `calendar.timegm()` to correctly interpret UTC struct without local-time offset |
| Consumer stats had hardcoded `+2140 kg` and `42+` offsets | Removed; now returns actual session counts only |
| Benchmarks 8×8/16×16/25×15 marked `is_real_empirical: True` with no saved evidence | Fixed to `False`; `classical_obj/capacity_binary_obj: None`; note added |
| `match_nearest_ngos_for_supplier` returned incompatible NGOs (sorted, not filtered) | Fixed: mandatory category gate excludes incompatible NGOs entirely |

---

## Automated Test Results

```
13 passed in 0.78s
```

All acceptance criteria covered:

| Test | Status | Criterion |
|------|--------|-----------|
| `test_basic_offer_and_accept` | ✅ PASS | Offer created; accept does not double-deduct capacity |
| `test_basic_offer_and_reject` | ✅ PASS | Reject restores capacity exactly once |
| `test_concurrent_two_donors_one_ngo` | ✅ PASS | Exactly 1 of 2 concurrent 80 kg offers succeeds against 100 kg NGO; 20 kg remains |
| `test_restart_persistence` | ✅ PASS | Offer and capacity persist across DB reopen (simulated restart) |
| `test_reject_idempotent` | ✅ PASS | Double-reject leaves capacity at 100 (no double-release) |
| `test_accept_no_double_deduction` | ✅ PASS | Double-accept leaves reserved_kg = 80 |
| `test_timeout_expiry` | ✅ PASS | Backdated offer expires; donation relisted; capacity restored |
| `test_late_acceptance_raises` | ✅ PASS | Accept of expired offer raises ValueError("expired") |
| `test_second_donor_after_reject` | ✅ PASS | Donor B gets offer after Donor A rejected |
| `test_capacity_read` | ✅ PASS | get_ngo_capacity returns correct physical/reserved/remaining |
| `test_rejected_ngo_blocked` | ✅ PASS | Rejected NGO appears in rejected_ngos table |
| `test_pending_offers_for_ngo` | ✅ PASS | NGO query returns pending offers; none returned after accept |
| `test_accept_idempotent` | ✅ PASS | Second accept returns same record, no error |

---

## Known Limitations (Explicitly Deferred)

- **Auth is demo-only**: Any user can accept/reject any offer. No real session-to-NGO binding.
- **No road ETA**: Haversine distance only; road routing is deferred.
- **No pickup receipts**: Physical handover confirmation is not implemented.
- **No SMS/WhatsApp notification**: NGOs are not notified out-of-band.
- **No re-match on timeout expiry**: `expire_stale_offers()` relists the donation but does not immediately trigger a new offer (called on next API request).
- **Git branch**: Cannot be created from sandbox (ACL Deny on `.git\refs\heads`). Changes are uncommitted on `main`.

---

## Do Not Modify

- `SproutQ_IEEE_Research_Paper.docx`, `MANIFEST.md`, `SproutQ_review_package.zip`, `sanket_2026_review_package.zip`
- `research_revision/`, `sanket_2026/` — frozen research inputs and results
- `src/classical_solver.py`, `src/quantum_solver.py`, `src/validator.py` — solver behavior unchanged
- `data/` — scenario inputs unchanged
