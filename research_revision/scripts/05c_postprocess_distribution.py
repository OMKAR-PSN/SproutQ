"""
05c_postprocess_distribution.py  (v3 - faithful reproduction of original scripts)
===================================================================================
NEW POSTPROCESSING EVALUATION — not part of the original campaign.

This script reconstructs the QAOA final-state quasi-probability distribution
for the pilot run and all 20 seed runs by deterministically replaying each
optimization with identical setup to the original scripts (02_qaoa_pilot.py and
03_qaoa_20seeds.py).

CRITICAL DIFFERENCE from earlier attempt:
Both original scripts:
  - Build the QP with penalty terms EMBEDDED in the quadratic objective (no constraints).
  - Call QuadraticProgramToQubo() with NO penalty argument (auto-compute on unconstrained QP).
  - Call eigen_optimizer.solve(qubo) on the already-converted QUBO (not the original QP).
This script replicates that exact construction.

This is a NEW evaluation because the original runs did not save quasi-probability distributions.
Determinism is guaranteed by the statevector sampler (no shot noise) and identical inputs.

Outputs (all NEW files, originals preserved):
  research_revision/results/raw/qaoa_distribution_postprocess_<ts>.json
  research_revision/results/raw/qaoa_distribution_comparison_<ts>.csv
  research_revision/results/raw/qaoa_pilot_distribution_postprocess_<ts>.json

Run from repository root:
  research_revision\\envs\\qaoa_env\\Scripts\\python.exe research_revision/scripts/05c_postprocess_distribution.py
"""

import csv
import datetime
import json
import statistics
import sys
import time
from math import radians, sin, cos, atan2, sqrt
from pathlib import Path

import numpy as np

# Hard-fail on missing imports — no fallbacks
try:
    from qiskit.primitives import Sampler
    from qiskit_algorithms import QAOA
    from qiskit_algorithms.optimizers import COBYLA
    from qiskit_algorithms.utils import algorithm_globals
    from qiskit_optimization import QuadraticProgram
    from qiskit_optimization.algorithms import MinimumEigenOptimizer
    from qiskit_optimization.converters import QuadraticProgramToQubo
    import qiskit
    import qiskit_algorithms
    import qiskit_optimization
except ImportError as e:
    sys.exit(f"FATAL: required import failed: {e}\nActivate the qaoa_env venv first.")

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_DIR   = REPO_ROOT / "research_revision" / "results" / "raw"
OUT_DIR.mkdir(parents=True, exist_ok=True)

# ---------------------------------------------------------------------------
# QAOA configuration (must match originals)
# ---------------------------------------------------------------------------
REPS    = 2
MAXITER = 100
W_DEMAND  = 10.0
W_URGENCY = 5.0
W_COST    = 1.0
CAT_SENS = {
    "cooked_meals": 1.00, "dairy": 0.85, "produce": 0.50,
    "bakery": 0.45, "canned_goods": 0.10,
}
EXACT_OPT = 100.97459492877417
HIT_TOL   = 1e-4

# _MIN_PROBABILITY cutoff: default arg to _eigenvector_to_solutions, verified from source
MIN_PROB_CUTOFF = 1e-6

# ---------------------------------------------------------------------------
# Load instance (original instance file, same as the scripts used)
# ---------------------------------------------------------------------------
INSTANCE_PATH = REPO_ROOT / "data" / "instance_4x4.json"
with open(INSTANCE_PATH) as f:
    instance = json.load(f)

sources = instance["sources"]
ngos    = instance["ngos"]

# ---------------------------------------------------------------------------
# Build QP and QUBO — EXACTLY as in 02_qaoa_pilot.py / 03_qaoa_20seeds.py
# ---------------------------------------------------------------------------
def haversine_km(lat1, lon1, lat2, lon2):
    R = 6371.0
    dlat, dlon = radians(lat2-lat1), radians(lon2-lon1)
    a = sin(dlat/2)**2 + cos(radians(lat1))*cos(radians(lat2))*sin(dlon/2)**2
    return 2*R*atan2(sqrt(a), sqrt(1-a))

urgency  = {s["id"]: max(0.1, 1.0 - s["expiry_hours"] / 48.0) for s in sources}
priority = {n["id"]: n["priority"] for n in ngos}
qty      = {s["id"]: s["quantity_kg"] for s in sources}
dist_km  = {(s["id"], n["id"]): haversine_km(s["lat"], s["lon"], n["lat"], n["lon"])
            for s in sources for n in ngos}

var_names = {}
for s in sources:
    for n in ngos:
        if s["category"] in n["accepted_categories"]:
            var_names[(s["id"], n["id"])] = f"x_{s['id']}_{n['id']}"

n_vars   = len(var_names)
var_list = list(var_names.values())   # preserves insertion order

linear = {}
for (sid, nid), name in var_names.items():
    reward = W_DEMAND * qty[sid] / 100.0 + W_URGENCY * urgency[sid] * priority[nid]
    cost   = W_COST * dist_km[(sid, nid)] * 0.1
    linear[name] = reward - cost

M       = max(abs(v) for v in linear.values())
penalty = 3 * M * len(ngos)

quadratic = {}
for s in sources:
    edges = [var_names[(s["id"], n["id"])] for n in ngos if (s["id"], n["id"]) in var_names]
    for a in range(len(edges)):
        for b in range(a+1, len(edges)):
            key = (edges[a], edges[b])
            quadratic[key] = quadratic.get(key, 0) - penalty

qp = QuadraticProgram("food_redistribution_binary")
for name in var_names.values():
    qp.binary_var(name)
qp.maximize(linear=linear, quadratic=quadratic)

converter = QuadraticProgramToQubo()
qubo      = converter.convert(qp)

var_order = [v.name for v in qp.variables]  # canonical variable ordering
N_VARS    = qp.get_num_binary_vars()

print(f"Instance loaded: {len(sources)} sources, {len(ngos)} NGOs")
print(f"Eligible pairs / qubits: {n_vars}")
print(f"penalty = {penalty:.6f} (3 * {M:.6f} * {len(ngos)})")
print(f"QP sense: {qp.objective.sense.name}")
print(f"QUBO: {qubo.get_num_binary_vars()} variables, sense={qubo.objective.sense.name}")
print()

# ---------------------------------------------------------------------------
# Source-exclusivity feasibility (original problem constraints, not LP)
# ---------------------------------------------------------------------------
src_groups = {}
for s in sources:
    edges = [var_names[(s["id"], n["id"])] for n in ngos if (s["id"], n["id"]) in var_names]
    if edges:
        src_groups[s["id"]] = edges

def is_source_feasible(bits_dict):
    """Return True iff for each source, at most 1 NGO is assigned."""
    for src_id, src_vars in src_groups.items():
        if sum(int(bits_dict.get(v, 0)) for v in src_vars) > 1:
            return False
    return True

def original_utility(bits_dict):
    """Evaluate original MAXIMIZE objective (linear only, no penalty)."""
    return sum(linear.get(v, 0) * int(bits_dict.get(v, 0)) for v in var_order)

def qubo_obj_eval(bits_dict):
    """Evaluate QUBO objective (minimize, with penalty terms)."""
    x = np.array([int(bits_dict.get(v, 0)) for v in var_order], dtype=float)
    return float(qubo.objective.evaluate(x))

def int_to_bits(state_int):
    """
    Convert integer state from QuasiDistribution to variable assignment dict.
    Qiskit convention: state_int bit i (from LSB) = qubit i = var_order[i].
    """
    return {v: (state_int >> i) & 1 for i, v in enumerate(var_order)}

# ---------------------------------------------------------------------------
# Identify exact-optimal state integer
# ---------------------------------------------------------------------------
# Enumerate to find exact optimum (matches original script's approach)
c_vec = np.array([linear[v] for v in var_order])
vi    = {v: i for i, v in enumerate(var_order)}
import itertools
all_bits = np.array(list(itertools.product([0,1], repeat=N_VARS)), dtype=np.float64)
Q_mat    = np.zeros((N_VARS, N_VARS))
for (va, vb), coef in quadratic.items():
    ia, ib = vi[va], vi[vb]
    Q_mat[ia, ib] += coef
    Q_mat[ib, ia] += coef
vals        = all_bits @ c_vec + np.sum((all_bits @ Q_mat)*all_bits, axis=1)
exact_idx   = int(np.argmax(vals))
exact_obj_v = float(vals[exact_idx])
exact_bits_v= all_bits[exact_idx].astype(int).tolist()
exact_assign = dict(zip(var_order, exact_bits_v))

print(f"Exact binary optimum: {exact_obj_v:.10f}")
print(f"Expected:             {EXACT_OPT:.10f}")
assert abs(exact_obj_v - EXACT_OPT) < 1e-4, f"Exact-opt mismatch: {exact_obj_v}"

# Compute optimal state integer (Qiskit bit ordering)
exact_state_int = sum(int(exact_bits_v[i]) * (1 << i) for i in range(N_VARS))
exact_states    = {exact_state_int}

# Verify reverse mapping
test_bits = int_to_bits(exact_state_int)
test_util = original_utility(test_bits)
assert abs(test_util - EXACT_OPT) < 1e-4, f"Bit-order check failed: {test_util}"
print(f"Exact-optimal state integer: {exact_state_int}")
print(f"Bit-ordering check: utility = {test_util:.10f} (expected {EXACT_OPT:.10f}) OK")
print()


# ---------------------------------------------------------------------------
# Core postprocessing function
# ---------------------------------------------------------------------------
def run_postprocess(run_index, initial_point, seed, label):
    """
    Deterministic replay of one QAOA run.
    Returns a full record dict with distribution and diagnostics.
    """
    algorithm_globals.random_seed = seed

    sampler   = Sampler()
    qaoa      = QAOA(sampler=sampler, optimizer=COBYLA(maxiter=MAXITER),
                     reps=REPS, initial_point=initial_point)
    eigen_opt = MinimumEigenOptimizer(qaoa)

    t0 = time.monotonic()
    result = eigen_opt.solve(qubo)   # solve QUBO directly, same as originals
    wall_sec = time.monotonic() - t0

    # --- optimizer result ---
    svqe   = result.min_eigen_solver_result
    final_params  = svqe.optimal_point.tolist()
    final_fun     = float(svqe.optimal_value)   # Ising expectation at result.x
    n_evals       = int(svqe.cost_function_evals)
    param_names   = [str(p) for p in qaoa.ansatz.parameters]

    # --- final-state distribution (what MinimumEigenOptimizer uses) ---
    final_state  = svqe.eigenstate                        # QuasiDistribution
    dist_raw_str = final_state.binary_probabilities()     # {bitstring: prob}

    # Build integer-keyed dict
    dist_int = {}
    for bitstr, prob in dist_raw_str.items():
        dist_int[int(bitstr, 2)] = float(prob)

    total_prob = sum(dist_int.values())
    norm_ok    = abs(total_prob - 1.0) < 1e-4

    # Candidates above cutoff
    cands_above = [(k, v) for k, v in dist_int.items() if v >= MIN_PROB_CUTOFF]
    n_cands = len(cands_above)

    # Sort by probability descending
    dist_sorted = sorted(dist_int.items(), key=lambda kv: kv[1], reverse=True)

    # --- most-probable bitstring ---
    top_int, top_prob = dist_sorted[0]
    top_bits  = int_to_bits(top_int)
    top_util  = original_utility(top_bits)
    top_feas  = is_source_feasible(top_bits)
    top_opt   = abs(top_util - EXACT_OPT) < HIT_TOL

    # --- totals ---
    total_feas_prob = sum(
        prob for state_int, prob in dist_int.items()
        if is_source_feasible(int_to_bits(state_int))
    )
    total_opt_prob = sum(
        dist_int.get(s, 0.0) for s in exact_states
    )

    # --- reported assignment from MinimumEigenOptimizer ---
    # result.x is in QUBO variable space; since qubo == qp (embedded penalty, no extra vars),
    # variable ordering is the same.
    # result.fval = QUBO objective (MINIMIZE sense) = negative of original utility for feasible states.
    # Use independent evaluation for utility to avoid sign confusion.
    reported_bits = {var_order[i]: int(result.x[i]) for i in range(N_VARS)}
    reported_util = original_utility(reported_bits)   # independent eval, positive
    reported_qubo = float(result.fval)                # QUBO minimize value (negative for optimum)
    reported_feas = is_source_feasible(reported_bits)
    reported_opt  = abs(reported_util - EXACT_OPT) < HIT_TOL
    rep_state_int = sum(int(reported_bits[v]) * (1 << i) for i, v in enumerate(var_order))
    rep_prob      = dist_int.get(rep_state_int, 0.0)

    # --- best candidate under extraction logic ---
    # Mimics _eigenvector_to_solutions + _interpret_samples:
    # sort feasible states by original utility descending
    best_state_int = None
    best_util_v    = None
    best_feas_v    = False
    best_prob_v    = 0.0
    for state_int, prob in cands_above:
        bits = int_to_bits(state_int)
        feas = is_source_feasible(bits)
        util = original_utility(bits)
        if not best_feas_v:
            if feas:
                best_feas_v    = True
                best_util_v    = util
                best_state_int = state_int
                best_prob_v    = prob
        else:
            if feas and util > best_util_v:
                best_util_v    = util
                best_state_int = state_int
                best_prob_v    = prob

    extract_matches = (best_state_int == rep_state_int) if best_state_int is not None else False

    # --- best_measurement (across all evals, internal to Qiskit) ---
    best_meas = svqe.best_measurement or {}

    # --- QUBO energy cross-check for optimal state ---
    opt_qubo_v = qubo_obj_eval(test_bits)   # should equal -EXACT_OPT for MINIMIZE sense

    # --- build record (all Python native types for JSON) ---
    ri_str = str(run_index) if run_index is not None else "P"
    sd_str = str(seed)
    status = ("OPT" if extract_matches and reported_opt else
              "SUB" if extract_matches else "MISMATCH")
    print(f"  Run {ri_str:>3} (seed={sd_str:>2}): {wall_sec:6.1f}s  "
          f"reported={reported_util:>10.6f}  "
          f"top={top_util:>10.6f}({top_prob:.4f})  "
          f"feas={total_feas_prob:.4f}  "
          f"opt_p={total_opt_prob:.6f}  "
          f"match={extract_matches}  [{status}]", flush=True)

    top20 = []
    for rank, (state_int, prob) in enumerate(dist_sorted[:20], start=1):
        b = int_to_bits(state_int)
        top20.append({
            "rank":           rank,
            "state_int":      int(state_int),
            "bitstring_lsb":  bin(state_int)[2:].zfill(N_VARS),
            "probability":    float(prob),
            "original_utility": float(original_utility(b)),
            "qubo_objective": float(qubo_obj_eval(b)),
            "feasible":       bool(is_source_feasible(b)),
            "is_exact_opt":   bool(state_int in exact_states),
        })

    return {
        "run_index":               run_index,
        "label":                   label,
        "postprocess_type":        "new_evaluation_deterministic_replay",
        "initial_point":           initial_point,
        "algorithm_globals_seed":  seed,
        "cobyla_evaluations":      n_evals,
        "wall_sec_postprocess":    float(wall_sec),

        "final_params": {
            "values":            [float(x) for x in final_params],
            "param_names":       param_names,
            "cobyla_result_fun": float(final_fun),
            "note": (
                "optimizer_result.x from COBYLA (best parameter vector found, "
                "not necessarily the last-evaluated point). "
                "cobyla_result_fun is Ising expectation <H_Ising> at result.x."
            ),
        },

        "distribution": {
            "source":          "final_state at optimizer_result.x (MinimumEigenOptimizer eigenstate)",
            "n_entries_total": len(dist_int),
            "n_above_cutoff":  int(n_cands),
            "cutoff":          float(MIN_PROB_CUTOFF),
            "total_probability": float(total_prob),
            "normalization_ok":  bool(norm_ok),
            "top_20":          top20,
        },

        "most_probable_bitstring": {
            "state_int":      int(top_int),
            "bitstring_lsb":  bin(top_int)[2:].zfill(N_VARS),
            "probability":    float(top_prob),
            "original_utility": float(top_util),
            "qubo_objective": float(qubo_obj_eval(top_bits)),
            "feasible":       bool(top_feas),
            "hits_exact_opt": bool(top_opt),
            "assignment":     {v: int(top_bits[v]) for v in var_order},
        },

        "total_feasible_probability":    float(total_feas_prob),
        "total_exact_optimal_probability": float(total_opt_prob),

        "reported_assignment": {
            "assignment":          {v: int(reported_bits[v]) for v in var_order},
            "state_int":           int(rep_state_int),
            "utility_reported":    float(reported_util),
            "qubo_fval":           float(reported_qubo),
            "feasible":            bool(reported_feas),
            "hits_exact_opt":      bool(reported_opt),
            "reconstructed_probability": float(rep_prob),
        },

        "extraction_verification": {
            "best_candidate_state_int":  int(best_state_int) if best_state_int is not None else None,
            "best_candidate_utility":    float(best_util_v) if best_util_v is not None else None,
            "best_candidate_feasible":   bool(best_feas_v),
            "best_candidate_probability": float(best_prob_v),
            "n_candidates_above_cutoff": int(n_cands),
            "cutoff":                   float(MIN_PROB_CUTOFF),
            "extraction_matches_reported": bool(extract_matches),
        },

        "best_measurement_during_optimization": {
            "state_int":   int(best_meas["state"]) if "state" in best_meas else None,
            "bitstring":   best_meas.get("bitstring"),
            "value":       float(np.real(best_meas["value"])) if "value" in best_meas else None,
            "probability": float(best_meas["probability"]) if "probability" in best_meas else None,
            "note": (
                "Best single basis state seen across ALL optimizer evaluations "
                "(minimum H_Ising eigenvalue for any basis state in any evaluation). "
                "NOT used by MinimumEigenOptimizer for the final extraction."
            ),
        },

        "qubo_energy_cross_check": {
            "exact_opt_state_int":        int(exact_state_int),
            "qubo_obj_at_exact_opt":      float(opt_qubo_v),
            "original_obj_at_exact_opt":  float(EXACT_OPT),
            "note": "qubo_obj = -original_obj for feasible states (MINIMIZE = negate of MAXIMIZE)",
            "passes": bool(abs(opt_qubo_v + EXACT_OPT) < 1e-4),
        },
    }


# ---------------------------------------------------------------------------
# PILOT RUN (seed=42, initial_point=None)
# ---------------------------------------------------------------------------
print("=" * 70)
print("PILOT RUN (seed=42, initial_point=None)")
print("=" * 70)

pilot_rec = run_postprocess(
    run_index=None, initial_point=None, seed=42, label="pilot_seed42"
)

pilot_ts  = datetime.datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
pilot_out = OUT_DIR / f"qaoa_pilot_distribution_postprocess_{pilot_ts}.json"
with open(pilot_out, "w", encoding="utf-8") as f:
    json.dump(pilot_rec, f, indent=2)
print(f"\nPilot postprocess saved: {pilot_out}\n")


# ---------------------------------------------------------------------------
# 20-SEED CAMPAIGN
# ---------------------------------------------------------------------------
print("=" * 70)
print("20-SEED CAMPAIGN POSTPROCESSING")
print("=" * 70)
print(f"{'Run':>4} {'Seed':>5} {'Wall':>7} {'Reported':>11} {'Top_util':>11} "
      f"{'Top_p':>7} {'Feas_p':>7} {'Opt_p':>8} {'Match':>6}", flush=True)
print("-" * 72, flush=True)

SEEDS_JSON = OUT_DIR / "qaoa_20seeds_20261105T111128Z.json"
with open(SEEDS_JSON) as f:
    seeds_data = json.load(f)

all_records = []
csv_rows    = []

for run in seeds_data["runs"]:
    ri   = run["run_index"]
    seed = run["algorithm_globals_seed"]
    ip   = run["initial_point"]

    rec = run_postprocess(run_index=ri, initial_point=ip, seed=seed, label=f"seed_{seed}")

    # Augment with original campaign result
    orig_assign = run["assignment"]
    new_assign  = rec["reported_assignment"]["assignment"]
    assign_match = all(orig_assign.get(v) == new_assign.get(v) for v in var_order)
    rec["original_campaign"] = {
        "reeval_obj":         run["reeval_obj"],
        "feasible":           run["feasible"],
        "optimality_gap_pct": run["optimality_gap_pct"],
        "cobyla_evaluations": run["cobyla_evaluations"],
        "wall_sec_original":  run["wall_sec"],
        "assignment":         orig_assign,
    }
    rec["assignment_matches_original"] = bool(assign_match)

    if not assign_match:
        print(f"  *** ASSIGNMENT MISMATCH run {ri}:", flush=True)
        for v in var_order:
            if orig_assign.get(v) != new_assign.get(v):
                print(f"      {v}: orig={orig_assign.get(v)}, replay={new_assign.get(v)}", flush=True)

    all_records.append(rec)

    top  = rec["most_probable_bitstring"]
    ext  = rec["extraction_verification"]
    orig = rec["original_campaign"]
    csv_rows.append({
        "run_index":               int(ri),
        "seed":                    int(seed),
        "original_reeval_obj":     float(orig["reeval_obj"]),
        "original_feasible":       bool(orig["feasible"]),
        "original_gap_pct":        float(orig["optimality_gap_pct"]),
        "original_cobyla_evals":   int(orig["cobyla_evaluations"]),
        "original_wall_sec":       float(orig["wall_sec_original"]),
        "postproc_wall_sec":       float(rec["wall_sec_postprocess"]),
        "postproc_cobyla_evals":   int(rec["cobyla_evaluations"]),
        "reported_utility":        float(rec["reported_assignment"]["utility_reported"]),
        "reported_feasible":       bool(rec["reported_assignment"]["feasible"]),
        "reported_hits_exact_opt": bool(rec["reported_assignment"]["hits_exact_opt"]),
        "reported_state_prob":     float(rec["reported_assignment"]["reconstructed_probability"]),        "top_prob_state_int":      int(top["state_int"]),
        "top_prob_utility":        float(top["original_utility"]),
        "top_prob_feasible":       bool(top["feasible"]),
        "top_prob_probability":    float(top["probability"]),
        "top_prob_hits_opt":       bool(top["hits_exact_opt"]),
        "total_feasible_prob":     float(rec["total_feasible_probability"]),
        "total_exact_opt_prob":    float(rec["total_exact_optimal_probability"]),
        "n_distribution_entries":  int(rec["distribution"]["n_entries_total"]),
        "n_above_cutoff":          int(ext["n_candidates_above_cutoff"]),
        "best_cand_utility":       float(ext["best_candidate_utility"]) if ext["best_candidate_utility"] is not None else None,
        "best_cand_feasible":      bool(ext["best_candidate_feasible"]),
        "best_cand_prob":          float(ext["best_candidate_probability"]),
        "extraction_matches":      bool(ext["extraction_matches_reported"]),
        "assignment_matches_orig": bool(assign_match),
        "normalization_ok":        bool(rec["distribution"]["normalization_ok"]),
    })

# ---------------------------------------------------------------------------
# Save JSON
# ---------------------------------------------------------------------------
ts = datetime.datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")

full_record = {
    "postprocess_type":  "new_postprocessing_evaluation",
    "timestamp_utc":     ts,
    "description": (
        "Deterministic replay of 20-seed QAOA campaign to recover final-state distributions. "
        "Same QP construction, penalty formula, initial_point, algorithm_globals.random_seed, "
        "reps, maxiter, and statevector sampler as the original 03_qaoa_20seeds.py. "
        "This is a NEW evaluation; the original campaign did not save quasi-probability distributions."
    ),
    "versions": {
        "python":              sys.version,
        "qiskit":              qiskit.__version__,
        "qiskit_algorithms":   qiskit_algorithms.__version__,
        "qiskit_optimization": qiskit_optimization.__version__,
    },
    "construction_note": (
        "QP built with penalty embedded in quadratic objective (no linear constraints). "
        "QuadraticProgramToQubo() called without penalty argument (auto-compute). "
        "eigen_optimizer.solve(qubo) called on the already-converted QUBO. "
        "This replicates both 02_qaoa_pilot.py and 03_qaoa_20seeds.py exactly."
    ),
    "extraction_rule": (
        "MinimumEigenOptimizer._eigenvector_to_solutions iterates all entries in eigenstate "
        "(QuasiDistribution at optimizer_result.x) with probability >= 1e-6. "
        "_interpret_samples sorts: feasible first (re-checked via LP constraints), "
        "then by original-problem utility descending. Returns best feasible by utility."
    ),
    "extraction_cutoff":  float(MIN_PROB_CUTOFF),
    "exact_optimum":      float(EXACT_OPT),
    "exact_opt_state_int": int(exact_state_int),
    "hit_tolerance":      float(HIT_TOL),
    "instance_path":      str(INSTANCE_PATH),
    "penalty":            float(penalty),
    "runs":               all_records,
}

json_out = OUT_DIR / f"qaoa_distribution_postprocess_{ts}.json"
with open(json_out, "w", encoding="utf-8") as f:
    json.dump(full_record, f, indent=2)
print(f"\nFull postprocess JSON saved: {json_out}")

# ---------------------------------------------------------------------------
# Save CSV
# ---------------------------------------------------------------------------
csv_out = OUT_DIR / f"qaoa_distribution_comparison_{ts}.csv"
if csv_rows:
    with open(csv_out, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(csv_rows[0].keys()))
        writer.writeheader()
        writer.writerows(csv_rows)
print(f"Comparison CSV saved: {csv_out}")

# ---------------------------------------------------------------------------
# Summary
# ---------------------------------------------------------------------------
print()
print("=" * 70)
print("POSTPROCESSING SUMMARY")
print("=" * 70)
n_extract_match  = sum(1 for r in csv_rows if r["extraction_matches"])
n_assign_match   = sum(1 for r in csv_rows if r["assignment_matches_orig"])
n_top_hits       = sum(1 for r in csv_rows if r["top_prob_hits_opt"])
n_reported_hits  = sum(1 for r in csv_rows if r["reported_hits_exact_opt"])

print(f"  Extraction rule matches original assignment: {n_extract_match}/20")
print(f"  Full assignment matches original:            {n_assign_match}/20")
print(f"  Most-probable bitstring hits exact optimum:  {n_top_hits}/20")
print(f"  Reported assignment hits exact optimum:      {n_reported_hits}/20")
print()

def stat_line(vals, label):
    if not vals:
        return
    mn  = statistics.mean(vals)
    med = statistics.median(vals)
    lo  = min(vals)
    hi  = max(vals)
    sd  = statistics.stdev(vals) if len(vals) > 1 else 0.0
    print(f"  {label}: mean={mn:.4f} std={sd:.4f} med={med:.4f} min={lo:.4f} max={hi:.4f}")

stat_line([r["top_prob_probability"]    for r in csv_rows], "Most-probable bitstring prob")
stat_line([r["total_feasible_prob"]     for r in csv_rows], "Total feasible probability  ")
stat_line([r["total_exact_opt_prob"]    for r in csv_rows], "Total exact-optimal prob    ")
stat_line([r["reported_state_prob"]     for r in csv_rows], "Reported-assignment prob    ")
print()
print("Done. Original campaign files preserved and unmodified.")
print(f"JSON: {json_out}")
print(f"CSV:  {csv_out}")
