"""
07_qaoa_bounded_investigation.py — Bounded empirical investigation into QAOA feasibility remedies:
1. Default Penalty (P=373.31) vs Tight Penalty (P=1.5*M ≈ 46.66)
2. Evaluation Budget (maxiter=100 vs maxiter=200)
3. Circuit Depth (reps=2 vs reps=3)

Evaluates:
- Feasible subspace probability
- Exact-optimal state probability
- Most-probable bitstring feasibility & utility
- MinimumEigenOptimizer extracted candidate & utility
- Wall runtime & optimizer evaluations

Execute with research venv:
    research_revision/envs/qaoa_env/Scripts/python.exe research_revision/scripts/07_qaoa_bounded_investigation.py

Output:
    research_revision/results/raw/qaoa_investigation.json
"""

import sys
import os
import json
import time
import math
import itertools
import datetime
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = REPO_ROOT / "research_revision" / "results" / "raw"
OUT_DIR.mkdir(parents=True, exist_ok=True)

try:
    import numpy as np
    from qiskit.primitives import Sampler
    from qiskit_algorithms import QAOA
    from qiskit_algorithms.optimizers import COBYLA
    from qiskit_algorithms.utils import algorithm_globals
    from qiskit_optimization import QuadraticProgram
    from qiskit_optimization.algorithms import MinimumEigenOptimizer
    from qiskit_optimization.converters import QuadraticProgramToQubo
    import qiskit
except ImportError as e:
    sys.exit(f"FATAL: Required Qiskit package missing: {e}. Run with qaoa_env.")

# ---------------------------------------------------------------------------
# Setup instance and ground truth
# ---------------------------------------------------------------------------
inst_path = REPO_ROOT / "data" / "instance_4x4.json"
with open(inst_path, "r", encoding="utf-8") as f:
    instance = json.load(f)

sources = instance["sources"]
ngos = instance["ngos"]

W_DEMAND = 10.0
W_URGENCY = 5.0
W_COST = 1.0

def haversine_km(lat1, lon1, lat2, lon2):
    R = 6371.0
    dlat, dlon = math.radians(lat2 - lat1), math.radians(lon2 - lon1)
    a = math.sin(dlat/2)**2 + math.cos(math.radians(lat1))*math.cos(math.radians(lat2))*math.sin(dlon/2)**2
    return 2 * R * math.atan2(math.sqrt(a), math.sqrt(1 - a))

urgency = {s["id"]: max(0.1, 1.0 - s["expiry_hours"] / 48.0) for s in sources}
priority = {n["id"]: n["priority"] for n in ngos}
qty = {s["id"]: s["quantity_kg"] for s in sources}
dist_km = {(s["id"], n["id"]): haversine_km(s["lat"], s["lon"], n["lat"], n["lon"])
           for s in sources for n in ngos}

var_names = {}
for s in sources:
    for n in ngos:
        if s["category"] in n["accepted_categories"]:
            var_names[(s["id"], n["id"])] = f"x_{s['id']}_{n['id']}"

var_order = list(var_names.values())
N_VARS = len(var_order)
vi = {v: i for i, v in enumerate(var_order)}

linear = {}
for (sid, nid), name in var_names.items():
    reward = W_DEMAND * qty[sid] / 100.0 + W_URGENCY * urgency[sid] * priority[nid]
    cost = W_COST * dist_km[(sid, nid)] * 0.1
    linear[name] = reward - cost

M_linear = max(abs(v) for v in linear.values())
P_DEFAULT = 3.0 * M_linear * len(ngos)       # 373.3168
P_TIGHT   = 1.5 * M_linear                   # 46.6646

EXACT_OPT = 100.97459492877417
HIT_TOL   = 1e-4
CUTOFF    = 1e-6

# Source-exclusivity check
source_to_vars = {}
for (sid, nid), vname in var_names.items():
    source_to_vars.setdefault(sid, []).append(vname)

def is_source_feasible(bits_dict):
    for sid, vlist in source_to_vars.items():
        if sum(bits_dict.get(v, 0) for v in vlist) > 1:
            return False
    return True

def original_utility(bits_dict):
    return sum(linear[v] * bits_dict.get(v, 0) for v in var_order)

def int_to_bits(int_val):
    return {var_order[i]: (int_val >> i) & 1 for i in range(N_VARS)}

# Precompute exact optimal state integer(s)
all_bits_mat = np.array(list(itertools.product([0, 1], repeat=N_VARS)), dtype=np.float64)
c_vec = np.array([linear[v] for v in var_order])
exact_states = []
for state_idx in range(len(all_bits_mat)):
    bits_arr = all_bits_mat[state_idx]
    bdict = {var_order[i]: int(bits_arr[i]) for i in range(N_VARS)}
    if is_source_feasible(bdict):
        util = float(bits_arr @ c_vec)
        if abs(util - EXACT_OPT) < HIT_TOL:
            state_int = sum(int(bits_arr[i]) * (1 << i) for i in range(N_VARS))
            exact_states.append(state_int)

print(f"Exact optimal state(s): {exact_states} (Target utility = {EXACT_OPT:.4f})")
print(f"Linear M = {M_linear:.4f} | Default P = {P_DEFAULT:.4f} | Tight P = {P_TIGHT:.4f}")

# ---------------------------------------------------------------------------
# Function to build QUBO for a given penalty
# ---------------------------------------------------------------------------
def build_qubo_with_penalty(penalty_val):
    quadratic = {}
    for sid, vlist in source_to_vars.items():
        for va, vb in itertools.combinations(vlist, 2):
            key = (va, vb) if va < vb else (vb, va)
            quadratic[key] = quadratic.get(key, 0.0) - penalty_val

    qp = QuadraticProgram("sproutq_investigation")
    for v in var_order:
        qp.binary_var(v)
    qp.maximize(linear=linear, quadratic=quadratic)

    converter = QuadraticProgramToQubo()
    qubo = converter.convert(qp)
    return qubo


# ---------------------------------------------------------------------------
# Single Evaluation Runner
# ---------------------------------------------------------------------------
def evaluate_run(config_name, penalty_val, reps, maxiter, seed):
    print(f"\n--- Running: {config_name} (Seed {seed}) ---")
    print(f"    Params: P={penalty_val:.2f}, reps={reps}, maxiter={maxiter}")

    algorithm_globals.random_seed = seed
    qubo = build_qubo_with_penalty(penalty_val)

    optimizer = COBYLA(maxiter=maxiter)
    sampler = Sampler()
    qaoa = QAOA(sampler=sampler, optimizer=optimizer, reps=reps, initial_point=None)
    eigen_opt = MinimumEigenOptimizer(qaoa)

    t0 = time.monotonic()
    result = eigen_opt.solve(qubo)
    wall_sec = time.monotonic() - t0

    # Extract distribution
    svqe = result.min_eigen_solver_result
    final_params = svqe.optimal_point.tolist()
    final_expectation = float(svqe.optimal_value)
    eval_count = int(svqe.cost_function_evals)

    final_state = svqe.eigenstate
    dist_raw_str = final_state.binary_probabilities()

    dist_int = {int(bitstr, 2): float(prob) for bitstr, prob in dist_raw_str.items()}
    total_prob = sum(dist_int.values())

    dist_sorted = sorted(dist_int.items(), key=lambda kv: kv[1], reverse=True)
    top_int, top_prob = dist_sorted[0]
    top_bits = int_to_bits(top_int)
    top_util = original_utility(top_bits)
    top_feas = is_source_feasible(top_bits)
    top_opt  = abs(top_util - EXACT_OPT) < HIT_TOL

    total_feas_prob = sum(prob for state_int, prob in dist_int.items()
                          if is_source_feasible(int_to_bits(state_int)))
    total_opt_prob = sum(dist_int.get(s, 0.0) for s in exact_states)

    reported_bits = {var_order[i]: int(result.x[i]) for i in range(N_VARS)}
    reported_util = original_utility(reported_bits)
    reported_feas = is_source_feasible(reported_bits)
    reported_opt  = abs(reported_util - EXACT_OPT) < HIT_TOL
    rep_state_int = sum(int(reported_bits[v]) * (1 << i) for i, v in enumerate(var_order))
    rep_prob      = dist_int.get(rep_state_int, 0.0)

    record = {
        "config_name": config_name,
        "seed": seed,
        "penalty": round(penalty_val, 4),
        "reps": reps,
        "maxiter": maxiter,
        "wall_sec": round(wall_sec, 2),
        "optimizer_evals": eval_count,
        "final_expectation": round(final_expectation, 4),
        "total_probability_norm": round(total_prob, 6),
        "feasible_probability": round(total_feas_prob, 6),
        "exact_optimum_probability": total_opt_prob,
        "most_probable_candidate": {
            "state_int": top_int,
            "probability": round(top_prob, 6),
            "utility": round(top_util, 4),
            "is_feasible": top_feas,
            "is_optimal": top_opt,
        },
        "optimizer_returned_candidate": {
            "state_int": rep_state_int,
            "probability": rep_prob,
            "utility": round(reported_util, 4),
            "is_feasible": reported_feas,
            "is_optimal": reported_opt,
        },
        "final_angles": [round(a, 6) for a in final_params],
    }

    print(f"    Done in {wall_sec:.1f}s ({eval_count} evals)")
    print(f"    Feasible Prob: {total_feas_prob*100:6.2f}% | Exact Opt Prob: {total_opt_prob:.2e}")
    print(f"    Most-Probable: Util={top_util:6.2f}, Feasible={top_feas}, Prob={top_prob:.4f}")
    print(f"    Returned Opt:  Util={reported_util:6.2f}, Feasible={reported_feas}, IsOptimal={reported_opt}")

    return record


# ---------------------------------------------------------------------------
# Main Campaign
# ---------------------------------------------------------------------------
def main():
    timestamp = datetime.datetime.now(datetime.timezone.utc).isoformat()
    print("=" * 70)
    print("SPROUTQ QAOA BOUNDED INVESTIGATION")
    print(f"Started at: {timestamp}")
    print("=" * 70)

    experiments = [
        # 1. Baseline Reference (P=373.31, p=2, maxiter=100)
        {"config": "Baseline (P=373.31, p=2, maxiter=100)", "penalty": P_DEFAULT, "reps": 2, "maxiter": 100, "seed": 42},
        # 2. Remedy 1: Tight Penalty (P=46.66, p=2, maxiter=100)
        {"config": "Tight Penalty (P=46.66, p=2, maxiter=100)", "penalty": P_TIGHT, "reps": 2, "maxiter": 100, "seed": 42},
        # 3. Remedy 2: Budget Scaling (P=373.31, p=2, maxiter=200)
        {"config": "Increased Budget (P=373.31, p=2, maxiter=200)", "penalty": P_DEFAULT, "reps": 2, "maxiter": 200, "seed": 42},
        # 4. Remedy 3: Tight Penalty + Increased Budget (P=46.66, p=2, maxiter=200)
        {"config": "Tight Penalty + Budget (P=46.66, p=2, maxiter=200)", "penalty": P_TIGHT, "reps": 2, "maxiter": 200, "seed": 42},
        # 5. Remedy 4: Circuit Depth (P=46.66, p=3, maxiter=100)
        {"config": "Depth Scaling (P=46.66, p=3, maxiter=100)", "penalty": P_TIGHT, "reps": 3, "maxiter": 100, "seed": 42},
        # 6. Cross-Validation Seed 101: Baseline
        {"config": "Baseline Cross-Check (Seed 101)", "penalty": P_DEFAULT, "reps": 2, "maxiter": 100, "seed": 101},
        # 7. Cross-Validation Seed 101: Tight Penalty
        {"config": "Tight Penalty Cross-Check (Seed 101)", "penalty": P_TIGHT, "reps": 2, "maxiter": 100, "seed": 101},
    ]

    all_records = []
    for exp in experiments:
        rec = evaluate_run(exp["config"], exp["penalty"], exp["reps"], exp["maxiter"], exp["seed"])
        all_records.append(rec)

    # Summary table
    print("\n" + "=" * 70)
    print("INVESTIGATION SUMMARY TABLE")
    print("=" * 70)
    print(f"{'Configuration':<42} {'Feas Prob':<11} {'Opt Prob':<12} {'Most-Prob Feas':<15} {'Opt Hit'}")
    print("-" * 90)
    for r in all_records:
        top_f_str = f"{r['most_probable_candidate']['is_feasible']} ({r['most_probable_candidate']['utility']:.1f})"
        opt_hit_str = "YES" if r["optimizer_returned_candidate"]["is_optimal"] else "NO"
        print(f"{r['config_name']:<42} {r['feasible_probability']*100:6.2f}%     {r['exact_optimum_probability']:.2e}    {top_f_str:<15} {opt_hit_str}")

    report = {
        "metadata": {
            "timestamp_utc": timestamp,
            "qiskit_version": qiskit.__version__,
            "instance": "instance_4x4.json (15 qubits)",
            "exact_optimum": EXACT_OPT,
            "default_penalty": P_DEFAULT,
            "tight_penalty": P_TIGHT,
            "description": "Bounded empirical investigation into penalty tuning, evaluation budgets, and circuit depth for 15-qubit SproutQ QAOA."
        },
        "runs": all_records,
    }

    out_file = OUT_DIR / "qaoa_investigation.json"
    with open(out_file, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)

    print("\n" + "=" * 70)
    print(f"SUCCESS: Saved investigation results to {out_file}")
    print("=" * 70)

if __name__ == "__main__":
    main()

