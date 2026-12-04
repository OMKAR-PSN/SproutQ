# Repository audit

Status: preliminary audit and two LP smoke runs; full evaluation is not complete.

Baseline commit: 0f6882986168b30e89129c7cce00c3fbcd539f07. Pre-existing edits affect frontend/src/App.jsx and src/quantum_solver.py; an untracked research DOCX also exists. No AGENTS.md was found in the initial repository search.

Entry points: src/api.py (FastAPI), src/compare.py (comparison CLI), src/classical_solver.py, src/quantum_solver.py, src/generate_data.py and src/weather_service.py. README claims of general QAOA optimality and polynomial scalability are unsupported by the inspected evidence.

## Continuous allocation
PuLP variables omit an integer category and are continuous. This is an LP. Per-kg coefficient is 10 + 5*u_i*priority_j - 0.1*distance_ij*transit_friction. Eligibility is category membership. Supply and recipient min(demand,storage) are shared limits; each transfer is bounded by min(supply,storage,150 kg). Vehicle entries in the instance are not used by the default solve call. Output rounds allocations to 0.01 kg and suppresses allocations <=0.01 kg: full-precision instrumentation is required before independent feasibility certification.

## Weather
Both solvers use u_i=max(0.1,1-expiry_i/(48*max(0.5,1+(spoilage_multiplier-1)*sensitivity_i))). Sensitivities are 1,0.85,0.5,0.45,0.1 for cooked meals,dairy,produce,bakery,canned goods. Rain/transit multiplier modifies distance costs independently. Eligibility does not change with weather. The service contains thermal/humidity models and API access; no API was called for this audit.

## Original binary model
Reward is 10*quantity_i/100 + 5*u_i*priority_j - 0.1*distance_ij*transit_friction. There are no shared receiving limits or atomic transfer-capacity filters. P=3*M*m, M=max absolute eligible reward and m=total NGO count. Each unordered conflicting pair is counted once (a<b), with coefficient -P in the maximizing objective. The source-wise best positive eligible reward is an exact linear-time baseline. P=0 when all rewards vanish permits infeasible ties, although a feasible all-zero optimum exists.

CRITICAL: local quantum_solver.py contains a fallback that invokes exhaustive enumeration, randomly perturbs the objective, and adds fictitious elapsed time. Its stub also discards quadratic coefficients. These fallback outputs are not valid QAOA evidence. This research directory does not invoke that solver. The installed dependency inventory is in results/raw/environment.json; pinned requirements are not proof of installed versions. compare.py also takes the absolute value of a negative result, which can hide sign/feasibility errors.

## Data and evidence
Two existing JSON files were copied byte-for-byte to data/original; hashes are recorded with runs. The 4x4 file has 15 compatible pairs. Generator mixes hardcoded Pune-labelled records with random synthetic values; no independently verified operational measurements were established. Treat these as illustrative, undocumented-origin data, not field validation. README numerical claims are historical text, not raw traces. The submitted DOCX has not yet been reviewed.

## Resources and measurements
Environment, CPU logical count and packages are recorded in environment.json. Windows CIM CPU/RAM queries were denied; RAM remains unverified. Two actual CBC LP smoke runs completed with Optimal status. These are preliminary rounded application outputs, not the requested fully validated benchmark. End-to-end timing wraps the application solve call and excludes input loading. Application runtime covers prob.solve only and is rounded. No QAOA measurements have been generated.
