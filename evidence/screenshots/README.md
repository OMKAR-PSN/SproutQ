# Browser Screenshots — Manual Capture Required

Screenshots could not be captured automatically because Chrome's remote debugging
DevToolsActivePort file is not accessible from the sandbox context.

## How to capture manually

1. Start the backend:
   ```powershell
   Set-Location "C:\Users\Omkar\Desktop\Hack4Hummanity"
   python -m uvicorn src.api:app --port 8000
   ```

2. Start the frontend (in a separate terminal):
   ```powershell
   Set-Location "C:\Users\Omkar\Desktop\Hack4Hummanity\frontend"
   npx vite preview --port 5173
   ```

3. Open http://localhost:5173 in your browser.

4. Follow the DEMO_SCRIPT.md steps and capture:
   - `01_landing.png` — login page
   - `02_logged_in.png` — after login as Admin
   - `03_supplier_form.png` — Supplier Portal form
   - `04_donation_registered.png` — blue "Offer Pending" banner after submitting donation
   - `05_incoming_offers.png` — Admin Portal → Incoming Offers panel with pending offer
   - `06_offer_accepted.png` — after clicking Accept, green confirmation
   - `07_second_donation.png` — second donor attempt

Use Win+Shift+S (Snipping Tool) or F12 → Screenshot in browser DevTools.
Save to this directory: `evidence/screenshots/`

## Verification Status

Browser screenshots: ⏳ Pending manual capture  
Automated tests: ✅ 13/13 passed (see `../test_offer_workflow_output.txt`)
