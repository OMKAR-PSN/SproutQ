# Project Plan: Quantum-Assisted Food Distribution
## Hack4Humanity — 2-3 day build, 2-3 person team

## Status as of kickoff

The core optimization pipeline is **already built and verified working**
(see `src/`). This changes your plan: you're not starting from zero on the
hardest part (the quantum solver). Your remaining work is scaling it up,
wrapping it in an API, building a demo-able UI, and preparing the pitch.

---

## Role split (2-3 people)

If you're **3 people**, split roughly like this:
- **Person A — Optimization/Quantum lead**: owns `src/`, extends the solvers,
  runs benchmarks, generates the comparison charts.
- **Person B — Backend/API lead**: wraps the solvers in a FastAPI service,
  handles data flow, deploys it (even just locally for demo is fine).
- **Person C — Frontend/UX + Pitch lead**: builds the demo UI, owns the
  narrative/slides, coordinates what the judges actually see.

If you're **2 people**, merge B+C, and A helps with API wrapping once the
solver work is stable (roughly Day 2 afternoon onward).

---

## Day 1 — Foundation (solver depth + API skeleton + design)

**Optimization/Quantum lead**
- [ ] Review the existing `src/` code, run `compare.py`, understand the two
      formulations (see README "why two problem formulations exist")
- [ ] Extend `generate_data.py`: add realistic constraints — dietary
      restrictions, driver availability windows, multi-day expiry buckets
- [ ] Add a **routing** component: given the chosen assignments, solve a
      simple VRP (vehicle routing problem) for delivery order — OR-Tools is
      good here (classical only, don't try to QAOA the routing too — scope
      creep risk)
- [ ] Run QAOA at a couple of different `reps` (QAOA depth) and instance
      sizes (try 3×3, 4×4, 5×4) — log runtime and optimality gap for each,
      this becomes your benchmark chart
- [ ] Try a second quantum approach if time allows: D-Wave Ocean SDK
      simulated annealing sampler as an alternative to QAOA, for a stronger
      "we explored multiple quantum-inspired approaches" story (optional,
      stretch goal — do not let this block anything else)

**Backend lead**
- [ ] Set up FastAPI service skeleton with endpoints (see
      `docs/antigravity_prompts.md` prompt #1)
- [ ] Wire up `generate_data`, `classical_solver`, `quantum_solver`,
      `compare` as callable service functions (not CLI scripts)
- [ ] Add a `/health` and `/solve` endpoint; get one full round-trip working
      (POST instance params → get back assignments + metrics JSON)

**Frontend/UX lead**
- [ ] Sketch the demo flow (see "Demo Flow" section below) — this drives
      every screen you build, don't skip this
- [ ] Set up frontend scaffold (see `docs/antigravity_prompts.md` prompt #2)
- [ ] Design the map/allocation visualization component (mock data is fine
      for now — don't block on backend)

**End of Day 1 checkpoint:** you should have (a) benchmark numbers across
2-3 instance sizes, (b) a working API that returns real solver output,
(c) a UI scaffold that can render mock data. If any of these are badly
behind, cut scope now, not on Day 3.

---

## Day 2 — Integration + polish

**Optimization/Quantum lead**
- [ ] Generate the final comparison charts (Matplotlib/Plotly): objective
      value vs. instance size, runtime vs. qubit count, optimality gap —
      these are your money charts for the pitch
- [ ] Write up the constraint model clearly (supply/demand/transport/expiry)
      as a short doc — feeds directly into the pitch deck
- [ ] Sanity-check edge cases: what happens with infeasible instances (more
      demand than supply, no category matches)? Make sure it fails gracefully
      not with a stack trace during the live demo

**Backend lead**
- [ ] Connect frontend to real API (kill the mock data)
- [ ] Add endpoints for: generating a new random instance, running all three
      solvers, fetching routing output
- [ ] Basic error handling + loading states for anything that takes >1s
      (QAOA calls will take a few seconds — UI needs to reflect that, not
      hang silently)

**Frontend/UX lead**
- [ ] Build out the three main views (see Demo Flow below)
- [ ] Add the classical-vs-quantum comparison view — this is the screen
      judges will screenshot, make it clean
- [ ] Map visualization with real source/NGO locations + delivery routes

**End of Day 2 checkpoint:** full demo should run end-to-end without you
touching the terminal. If it's not there, Day 3 morning is fix-only, no
new features.

---

## Day 3 — Demo hardening + pitch (if you have a 3rd day; otherwise compress
into Day 2 evening)

- [ ] Full dry run of the demo, timed
- [ ] Fix whatever breaks in the dry run (something will)
- [ ] Finalize slides: problem → why quantum fits this problem → architecture
      → live demo → benchmark results → humanitarian impact → what's next
- [ ] Prepare for the "why not just use classical" question — you should be
      able to answer honestly: at this qubit scale QAOA doesn't beat
      classical on speed, the point is (a) correct QUBO formulation of a
      real combinatorial problem, (b) a path to advantage as hardware
      scales, (c) hybrid architecture where quantum handles the
      combinatorial core and classical handles everything else
- [ ] Backup plan: record a video of the live demo working, in case live
      demo has issues during judging

---

## Demo flow (design everything backward from this)

1. **Problem framing** (30s): show a map with surplus food sources (red)
   and NGOs with unmet demand (blue), scattered around a city
2. **"Optimize" button** — triggers both solvers
3. **Classical result** appears first (fast): allocation shown as lines on
   the map, plus a metrics panel (demand satisfaction %, cost, waste
   reduced)
4. **Quantum result** appears (few seconds later, show a loading state that
   explains what's happening — "running QAOA circuit, 10 qubits, simulated")
   — show the same map/metrics for the quantum-derived solution on the
   small instance
5. **Comparison panel**: objective value, runtime, optimality gap — the
   chart that shows QAOA matched the optimal solution
6. **Scale story**: switch to the 25×15 instance, show classical solving it
   instantly, with a note explaining current qubit limits are why quantum
   runs on the smaller instance — this preempts the "why is quantum only on
   toy data" question before a judge asks it

---

## Scope-cut priority (if you're running out of time, cut in this order)

1. D-Wave/Ocean SDK alternative approach (stretch goal, cut first)
2. Vehicle routing (VRP) layer — fall back to straight-line distance only
3. Multiple instance sizes for QAOA benchmarking — fall back to just one
   clean 4×4 or 5×4 result
4. Polished map visualization — fall back to a table + simple bar chart
5. Do NOT cut: the classical-vs-QAOA comparison and correctness of the
   QUBO. That's the actual technical contribution — everything else is
   presentation.

---

## Presentation notes (for whoever pitches)

- Lead with the humanitarian framing, not the quantum framing — judges care
  about impact first
- Be upfront that this uses simulated QAOA, not real QPU hardware, and why
  that's the right choice at this scale (see README) — hedging or being
  vague about this reads worse than just stating it plainly
- Have the actual `compare.py` output/charts ready as evidence, not just
  claims
