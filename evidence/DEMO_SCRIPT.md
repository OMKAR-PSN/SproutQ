# SproutQ P0 — 90-Second Demo Script

**Branch:** `p0-offer-workflow` (working-tree diff on `main` at commit `0f68829`)  
**Prerequisites:** Backend running on port 8000 (`python -m uvicorn src.api:app --port 8000`), frontend on port 5173 (`pnpm run dev` in `frontend/`)

---

## Setup Commands

```powershell
# Terminal 1 — backend
Set-Location "C:\Users\Omkar\Desktop\Hack4Hummanity"
python -m uvicorn src.api:app --port 8000

# Terminal 2 — frontend
Set-Location "C:\Users\Omkar\Desktop\Hack4Hummanity\frontend"
pnpm run dev
```

---

## Demo Steps

| Time | Action | Expected Result |
|------|--------|----------------|
| **0:00** | Open `http://localhost:5173` and log in as Admin | App loads, Admin Portal visible |
| **0:10** | Go to **Supplier Portal** tab | Donation registration form shown |
| **0:20** | Fill in: Supplier "Grand Royal Palms", category "cooked_meals", quantity 80 kg, locality "Kothrud / Paud Road" and click **Register Donation** | Blue banner: "Donation Registered — Offer Pending NGO Acceptance" with NGO name and 30-min expiry |
| **0:35** | Note the **Donation ID** and **Offer expiry time** in the success banner | Donation status badge shows "⏳ Offer Pending" |
| **0:45** | Switch to **Admin Portal** tab → scroll to **Incoming Donation Offers** panel | Panel shows the pending offer: supplier name, quantity, offered_at, expires_at, Accept/Reject buttons |
| **1:00** | Select the NGO from the dropdown that matches the offered NGO; click **Accept** | Green confirmation: "Offer accepted. Reservation confirmed — not a completed delivery." Offer card changes to "✅ Accepted" |
| **1:10** | Go back to Supplier Portal; register a **second** 80 kg donation to same area | If NGO has < 80 kg remaining: red banner "No compatible NGO with sufficient remaining capacity found" (donation status = "Listed") |
| **1:20** | Go to Admin Portal → find the first accepted offer; note NGO still shows accepted (not double-deducted) | Capacity shows physical - 80 kg reserved; remaining = physical - 80 |
| **1:30** | To demonstrate reject + re-match: Register a fresh donation, then in Admin Portal click **Reject** on its offer | "Offer rejected. Capacity released and re-match triggered." Capacity restored. Second donor can now receive an offer. |

---

## Acceptance Test Commands (Automated)

```powershell
Set-Location "C:\Users\Omkar\Desktop\Hack4Hummanity"
python -m pytest tests\test_offer_workflow.py -v
```

Expected: **13 passed** in < 2 seconds.

---

## Notes for Demonstrators

- **Auth is demo-only**: Any user can accept or reject any offer in this prototype. Label is explicit in the Admin Portal offer panel.
- **Offer timeout = 30 min** (demo assumption). Adjust with `$env:SPROUTQ_OFFER_TIMEOUT_SECONDS = "300"` before starting the backend.
- **"Accepted" ≠ completed delivery.** The app never counts an acceptance as a physical handover.
- **No road ETA**: Distance is Haversine (straight-line km), not actual road routing. This is explicitly deferred.
- **SQLite DB** persists at `sproutq.db` in the project root. Delete it to reset all state.
