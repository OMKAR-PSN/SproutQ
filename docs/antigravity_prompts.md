# Antigravity Prompts

These are structured to be pasted **in order** into Antigravity (or Cursor/
Windsurf/Claude Code — any agentic coding tool). Each prompt assumes the
previous one is done. Paste the whole prompt block including the context
notes — they matter for the agent to not reinvent already-working code.

Before you start: zip up or point Antigravity at the `build/` folder from
this conversation (`src/`, `data/`, `requirements.txt`) so it has the real
working solvers as ground truth, not something it has to guess at.

---

## Prompt 1 — Backend API

```
I have a working Python optimization pipeline for a food redistribution
problem (Hack4Humanity hackathon project). The core solvers already work
and are verified — do NOT rewrite classical_solver.py or quantum_solver.py,
only wrap them.

Context: src/generate_data.py generates synthetic instances (food sources,
NGOs, vehicles). src/classical_solver.py solves a continuous ILP allocation
with PuLP. src/quantum_solver.py solves a binary QUBO version with QAOA via
Qiskit (pinned to qiskit==0.45.3 — do not upgrade qiskit, it breaks the
Sampler primitive interface these libraries use). src/compare.py runs all
three (classical, exact brute-force, QAOA) and returns a comparison dict.

Build a FastAPI service (src/api.py) with these endpoints:

1. POST /instance/generate
   Body: { n_sources: int, n_ngos: int, seed?: int }
   Calls generate_data.generate(), returns the instance JSON (sources, ngos,
   vehicles) plus a generated instance_id so the frontend can reference it
   without re-uploading the whole payload each time.

2. GET /instance/{instance_id}
   Returns a previously generated instance.

3. POST /solve/classical
   Body: { instance_id: str }
   Runs classical_solver.solve() on the stored instance. Returns assignments,
   objective_value, runtime_sec, demand_satisfaction_pct, supply_utilization_pct.

4. POST /solve/quantum
   Body: { instance_id: str, reps?: int (default 2) }
   IMPORTANT: only allow this on instances small enough for QAOA — reject
   with a clear error message (HTTP 400) if n_sources * n_ngos with category
   filtering would produce more than ~20 qubits, and tell the caller to use
   a smaller instance. Runs build_qubo + solve_qaoa, returns assignments,
   objective_value, runtime_sec, n_qubits.

5. POST /solve/compare
   Body: { instance_id: str }
   Runs classical, exact-binary brute force, AND QAOA on the same instance,
   returns all three results plus the optimality_gap_pct like compare.py
   does. Same qubit-size guard as endpoint 4.

Requirements:
- In-memory storage for generated instances (a dict keyed by instance_id /
  uuid) is fine — no database needed for a hackathon demo.
- Add CORS middleware allowing the frontend's origin (assume localhost:5173
  and localhost:3000 for dev).
- Wrap solver calls in try/except and return clean HTTP error responses
  (400/500 with a message), not raw stack traces — this will be demoed live
  and an unhandled exception mid-demo is the worst failure mode.
- Since QAOA takes a few seconds, make /solve/quantum and /solve/compare
  properly async so the server doesn't block other requests during a call
  (run the blocking Qiskit call in a thread pool executor).
- Add a /health endpoint.
- Include a requirements addition if you need anything beyond what's in
  requirements.txt (fastapi, uvicorn are already listed).

Test it actually runs: generate a 4x4 instance, hit /solve/compare, confirm
you get back real numbers (not mocked) matching what src/compare.py produces
when run directly.
```

---

## Prompt 2 — Frontend scaffold

```
Building a demo frontend for a Hack4Humanity project: quantum-assisted
optimization for matching surplus food donations to NGOs. Backend is a
FastAPI service (see Prompt 1) with these endpoints: POST /instance/generate,
GET /instance/{id}, POST /solve/classical, POST /solve/quantum,
POST /solve/compare.

Build a React + Vite + Tailwind frontend with this flow:

SCREEN 1 — Setup
- A simple control panel: sliders/inputs for n_sources and n_ngos (small
  ranges — sources 3-6, ngos 3-6, since QAOA is qubit-limited), a
  "Generate Instance" button.
- Once generated, show the instance on a map: food sources as one marker
  style (color by food category), NGOs as another marker style (size by
  demand_kg). Use Leaflet or Mapbox GL (Leaflet is simpler, no API key
  needed with OpenStreetMap tiles) — coordinates are already lat/lon in the
  instance data.

SCREEN 2 — Solve + Compare
- "Run Classical Solver" button — calls /solve/classical, shows a loading
  spinner, then draws the resulting allocation as lines/arcs on the map
  from source to NGO, plus a metrics sidebar (objective value, runtime,
  demand satisfaction %, supply utilization %).
- "Run Quantum (QAOA) Solver" button — calls /solve/quantum. IMPORTANT:
  show an informative loading state, not just a spinner — something like
  "Building QUBO... Running QAOA circuit (N qubits)... Sampling optimal
  assignment" with a few seconds of realistic pacing, since the real call
  does take a few seconds and a bare spinner reads as broken. Draw the
  quantum solution's allocation on the map too (different line color/style
  from classical so both can be visually compared).
- A comparison table/panel showing both results side by side: objective
  value, runtime, number of shipments/assignments — and if /solve/compare
  was used, the optimality gap vs the brute-force ground truth.

SCREEN 3 — Benchmark view
- A chart (recharts is fine) showing runtime and objective value across a
  few different instance sizes — this will be fed static/precomputed data
  from the team's benchmark runs (ask me for the JSON once available,
  stub with placeholder data for now clearly marked as placeholder).

Design direction: humanitarian/food-focused, not generic SaaS blue. Warm,
optimistic palette (think warm oranges/greens rather than cold tech blues)
— this is about feeding people, the UI should not feel like a fintech
dashboard. Keep it clean and readable from a distance since this will be
projected during a hackathon demo — larger font sizes than you'd default
to, high contrast, no tiny secondary text that won't read from the back of
a room.

Do not use localStorage or sessionStorage anywhere — keep all state in
React state/context since this may run in constrained environments.
```

---

## Prompt 3 — Polish pass (run this after 1 and 2 are working)

```
The food redistribution demo (FastAPI backend + React frontend) is
functionally working. Now polish for a live hackathon demo:

1. Add a clear visual distinction in the map between "food source" and
   "NGO" markers even to someone seeing this for the first time — icons,
   not just color (e.g. a small food/box icon vs a building/heart icon).

2. Add an explanatory tooltip or small info panel near the quantum solve
   button explaining in one or two sentences why this runs on a small
   instance (qubit limits) — preempt the obvious judge question directly
   in the UI rather than only in the verbal pitch.

3. Add a "reset / generate new instance" flow that's one click, since
   you'll likely re-run the demo multiple times during judging.

4. Handle the loading/error states gracefully: if the backend is slow or
   down, show a clear message, not a frozen UI.

5. Add a simple animated transition when allocation lines are drawn on the
   map (staggered fade-in per line) — small detail but makes the "solving"
   moment feel more alive during a live demo.

Do not change the core solve logic or API contracts — this is a UI/UX
polish pass only.
```

---

## Tips for using these with Antigravity

- Paste one prompt per session/task, let it finish and verify before moving
  to the next — don't paste all three at once, the dependencies between
  them (working API before frontend wiring) matter.
- If Antigravity tries to modify `classical_solver.py` or `quantum_solver.py`,
  stop it — those are verified working and shouldn't need changes for the
  API-wrapping work. Point it back at wrapping, not rewriting.
- If the QAOA endpoint is slow enough to be awkward live, consider
  precomputing a couple of "canned" instance results as a fallback the demo
  can fall back to if live solving hiccups mid-presentation — this is a
  legitimate hackathon demo-safety tactic, not cheating, as long as you're
  also able to show it running live.
