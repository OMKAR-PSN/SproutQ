# SANKET 2026 Presentation Screenshot Guide (Paper ID 174)

Because SANKET allows a **10-minute presentation**, keep live application visuals to **1–2 dedicated prototype/validation slides** (plus brief inline figures if needed). Five curated `3840×2160` screenshots are copied into `ppt_selected/`.

---

## Recommended Presentation Selections

### A. Working Prototype Hero — `11_ppt_hero_screenshot.png` (Slide 6)
- **Why suitable:** Shows the complete live SproutQ solver workspace in one frame: active Pune weather bar, formulation selector, Continuous LP metrics (`535 kg` shipped, `93.86%` demand, `0.188 s`), real OpenStreetMap Pune dispatch routes, and honest `QAOA unavailable` API status.
- **What audience should notice:** Real-time Pune spatial routing, sub-second PuLP/CBC execution, and transparent separation between classical LP and quantum QAOA.
- **Figure Caption:** *SproutQ prototype solving a 4×4 Pune surplus allocation scenario with OpenStreetMap route visualization and multi-formulation comparison.*
- **15–25 s Speaker Script:**
  > "This is our live SproutQ prototype running on Pune's network. On a 4×4 scenario, the Continuous LP solver allocates all 535 kg across 8 routes in under 0.2 seconds while respecting donor supply, NGO demand, and weather-adjusted urgency. Notice our solver comparison panel explicitly distinguishes divisible LP from whole-batch binary models and never fabricates live QAOA results."

### B. Methodology & Weather Sensitivity — `07_weather_effects_comparison.png` (Slide 5)
- **Why suitable:** Demonstrates the weather-aware thermal decay engine (`38.5°C Summer Heatwave` -> `2.09x` spoilage multiplier, `CRITICAL_HEAT_RISK`) alongside preset/custom sliders and provenance labeling.
- **What audience should notice:** Explicit provenance banner (`Simulation: Summer Heatwave`) and how temperature/humidity directly drive `spoilage_multiplier` and urgency priority.
- **Figure Caption:** *Simulated Summer Heatwave (38.5°C) configuration elevating thermal decay acceleration to 2.09× for perishable food prioritization.*
- **15–25 s Speaker Script:**
  > "Food perishability depends strongly on local meteorology. When we simulate a 38.5°C Pune heatwave, our Steadman-based impact model increases the thermal decay multiplier to 2.09×, shifting priority toward cooked meals and dairy while explicitly labeling simulated versus diurnal fallback weather."

### C. Experimental Validation (Storage Constraints) — `06_storage_constraint_comparison.png` (Slide 7)
- **Why suitable:** Highlights the `Optimization Comparison & Formulation Audit` table directly comparing `Continuous LP` (`11343.01`), `Capacity Binary` (`100.1415`), and `Baseline QUBO Exact` (`101.4442`), showing which models enforce shared recipient storage capacity.
- **What audience should notice:** Raw LP vs. binary objectives are incommensurable, and only `Continuous LP` and `Capacity Binary` enforce shared NGO storage constraints.
- **Figure Caption:** *Formulation audit comparing Continuous LP, Capacity-Constrained Binary, and unconstrained Baseline QUBO on the 4×4 Pune benchmark.*
- **15–25 s Speaker Script:**
  > "Here is the core methodological distinction in our paper: Continuous LP and Capacity-Constrained Binary enforce shared recipient storage limits, whereas the unconstrained Baseline QUBO can overload popular NGOs. Because their objective scales differ, we compare physical feasibility and shipped mass rather than raw objective numbers."

### D. Quantum Research Findings — `08_binary_qaoa_evaluation.png` (Slide 8)
- **Why suitable:** Presents the saved 15-qubit 20-seed QAOA empirical campaign transparently: `65.0%` support-extraction hit rate (`13/20` seeds) vs. `1.24 × 10⁻⁵` exact optimum state probability and `154.35 s` Qiskit simulation runtime vs. `0.0042 s` CBC LP.
- **What audience should notice:** Honest distinction between classical post-processing extraction (`65%`) and raw quantum sampling probability (`1.24 × 10⁻⁵`), with zero quantum advantage claimed.
- **Figure Caption:** *Empirical 15-qubit, 20-seed Qiskit statevector QAOA benchmark contrasting extraction hit rate (65.0%) with exact state probability (1.24 × 10⁻⁵).*
- **15–25 s Speaker Script:**
  > "On the quantum side, we ran genuine Qiskit statevector simulations rather than assuming ideal hardware. On 15 qubits, support-based candidate extraction recovers the optimum in 13 of 20 seeds, but the actual exact-state sampling probability is 1.24 × 10⁻⁵—showing that classical post-processing and slack-qubit dilution remain key NISQ bottlenecks."

### E. Supporting Network Overview — `01_dashboard_overview.png` (Optional / Slide 3)
- **Why suitable:** Clean overview of the 16 Pune NGO hubs on OpenStreetMap with persistent donor workflow metrics (`₹13,600` / `80 kg accepted, pending handover`).
- **Figure Caption:** *SproutQ NGO Network Hub mapping 16 Pune redistribution centers and persistent donor batch status.*
