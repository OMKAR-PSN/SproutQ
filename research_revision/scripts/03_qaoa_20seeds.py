"""
03_qaoa_20seeds.py — 20-initialization QAOA experiment WITH per-seed checkpointing.

Writes a checkpoint JSON after every completed seed so a killed run can be
resumed. If the checkpoint file already exists, completed seeds are skipped.

Run from repository root with the research venv active:
    C:\\Users\\Omkar\\Desktop\\Hack4Hummanity\\research_revision\\envs\\qaoa_env\\Scripts\\python.exe research_revision/scripts/03_qaoa_20seeds.py

Output files (research_revision/results/raw/):
  qaoa_20seeds_checkpoint.json  — updated after every seed (safe to interrupt)
  qaoa_20seeds_<timestamp>.json — final combined record (written at completion)
  qaoa_20seeds_<timestamp>.csv  — per-run summary CSV
"""
import csv
import datetime
import hashlib
import itertools
import json
import sys
import time
import warnings
from math import radians, sin, cos, sqrt, atan2
from pathlib import Path

warnings.filterwarnings("ignore", message=".*sparse.*")
warnings.filterwarnings("ignore", category=DeprecationWarning)

# ---------------------------------------------------------------------------
# Hard-fail imports
# ---------------------------------------------------------------------------
print("Importing Qiskit (hard-fail)...", flush=True)
import numpy as np
from qiskit.primitives import Sampler
from qiskit_algorithms import QAOA
from qiskit_algorithms.optimizers import COBYLA
from qiskit_algorithms.utils import algorithm_globals
from qiskit_optimization import QuadraticProgram
from qiskit_optimization.algorithms import MinimumEigenOptimizer
from qiskit_optimization.converters import QuadraticProgramToQubo
import qiskit, qiskit_aer, qiskit_algorithms as _qa, qiskit_optimization as _qo

versions = {
    "python": sys.version,
    "python_executable": sys.executable,
    "qiskit": qiskit.__version__,
    "qiskit_aer": qiskit_aer.__version__,
    "qiskit_algorithms": _qa.__version__,
    "qiskit_optimization": _qo.__version__,
    "numpy": np.__version__,
}
print("Imports OK.", flush=True)

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
REPO_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR  = REPO_ROOT / "data"
OUT_DIR   = REPO_ROOT / "research_revision" / "results" / "raw"
OUT_DIR.mkdir(parents=True, exist_ok=True)
CHECKPOINT_PATH = OUT_DIR / "qaoa_20seeds_checkpoint.json"

# ---------------------------------------------------------------------------
# Instance & QUBO
# ---------------------------------------------------------------------------
INSTANCE_PATH = DATA_DIR / "instance_4x4.json"
if not INSTANCE_PATH.exists():
    INSTANCE_PATH = REPO_ROOT / "research_revision" / "data" / "original" / "instance_4x4.json"
raw_bytes = INSTANCE_PATH.read_bytes()
instance_sha256 = hashlib.sha256(raw_bytes).hexdigest()
instance = json.loads(raw_bytes)

W_DEMAND, W_URGENCY, W_COST = 10.0, 5.0, 1.0
CAT_SENS = {"cooked_meals": 1.00, "dairy": 0.85, "produce": 0.50,
            "bakery": 0.45, "canned_goods": 0.10}

def haversine_km(lat1, lon1, lat2, lon2):
    R = 6371.0
    dlat, dlon = radians(lat2-lat1), radians(lon2-lon1)
    a = sin(dlat/2)**2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon/2)**2
    return 2 * R * atan2(sqrt(a), sqrt(1-a))

sources, ngos = instance["sources"], instance["ngos"]
urgency  = {s["id"]: max(0.1, 1.0 - s["expiry_hours"] / 48.0) for s in sources}
priority = {n["id"]: n["priority"] for n in ngos}
qty      = {s["id"]: s["quantity_kg"] for s in sources}
dist     = {(s["id"], n["id"]): haversine_km(s["lat"], s["lon"], n["lat"], n["lon"])
            for s in sources for n in ngos}

var_names = {}
for s in sources:
    for n in ngos:
        if s["category"] in n["accepted_categories"]:
            var_names[(s["id"], n["id"])] = f"x_{s['id']}_{n['id']}"

linear = {v: (W_DEMAND * qty[sid] / 100.0 + W_URGENCY * urgency[sid] * priority[nid]
              - W_COST * dist[(sid, nid)] * 0.1)
          for (sid, nid), v in var_names.items()}

M = max(abs(v) for v in linear.values())
penalty = 3 * M * len(ngos)
quadratic = {}
for s in sources:
    edges = [var_names[(s["id"], n["id"])] for n in ngos if (s["id"], n["id"]) in var_names]
    for a in range(len(edges)):
        for b in range(a + 1, len(edges)):
            key = (edges[a], edges[b])
            quadratic[key] = quadratic.get(key, 0) - penalty

qp = QuadraticProgram("food_redistribution_binary")
for name in var_names.values():
    qp.binary_var(name)
qp.maximize(linear=linear, quadratic=quadratic)

var_order = [v.name for v in qp.variables]
n_vars    = len(var_order)
c_vec     = np.array([linear[v] for v in var_order])
vi        = {v: i for i, v in enumerate(var_order)}
Q_mat     = np.zeros((n_vars, n_vars))
for (va, vb), coef in quadratic.items():
    ia, ib = vi[va], vi[vb]
    Q_mat[ia, ib] += coef
    Q_mat[ib, ia] += coef

all_bits  = np.array(list(itertools.product([0, 1], repeat=n_vars)), dtype=np.float64)
vals      = all_bits @ c_vec + np.sum((all_bits @ Q_mat) * all_bits, axis=1)
exact_idx = int(np.argmax(vals))
exact_obj = float(vals[exact_idx])
print(f"Exact optimum: {exact_obj:.6f}", flush=True)

converter = QuadraticProgramToQubo()
qubo      = converter.convert(qp)

# ---------------------------------------------------------------------------
# Checkpoint: load previously completed seeds
# ---------------------------------------------------------------------------
REPS    = 2
MAXITER = 100
N_SEEDS = 20
N_PARAMS = 2 * REPS

rng = np.random.default_rng(42)
initial_points = rng.uniform(0, np.pi, size=(N_SEEDS, N_PARAMS))

completed_runs = {}
if CHECKPOINT_PATH.exists():
    ckpt = json.loads(CHECKPOINT_PATH.read_text())
    completed_runs = {r["run_index"]: r for r in ckpt.get("runs", [])}
    print(f"Resuming: {len(completed_runs)} seeds already completed.", flush=True)

timestamp_start = datetime.datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
t_total_start   = time.monotonic()

all_runs = list(completed_runs.values())  # already done

for seed_idx in range(N_SEEDS):
    if seed_idx in completed_runs:
        init_pt = initial_points[seed_idx]
        print(f"  Run {seed_idx+1:2d}/{N_SEEDS}: SKIPPED (checkpoint)", flush=True)
        continue

    init_pt = initial_points[seed_idx]
    algorithm_globals.random_seed = seed_idx

    eval_count    = [0]
    optimizer_trace = []

    class TracingCOBYLA(COBYLA):
        def minimize(self, fun, x0, jac=None, bounds=None):
            def traced_fun(x):
                f = fun(x)
                eval_count[0] += 1
                optimizer_trace.append({"evaluation": eval_count[0], "fval": float(f)})
                return f
            return super().minimize(traced_fun, x0, jac=jac, bounds=bounds)

    sampler   = Sampler()
    qaoa      = QAOA(sampler=sampler, optimizer=TracingCOBYLA(maxiter=MAXITER),
                     reps=REPS, initial_point=init_pt.tolist())
    eigen_opt = MinimumEigenOptimizer(qaoa)

    t0 = time.monotonic()
    try:
        result   = eigen_opt.solve(qubo)
        wall     = time.monotonic() - t0
        raw_fval = result.fval
        qaoa_obj = -raw_fval if raw_fval < 0 else raw_fval

        assignment = dict(zip(result.variable_names, [int(round(x)) for x in result.x]))
        bits_vec   = np.array([assignment.get(v, 0) for v in var_order], dtype=np.float64)
        reeval     = float(bits_vec @ c_vec + np.sum((bits_vec @ Q_mat) * bits_vec))

        feasible = True
        for s in sources:
            asgn = [v for v in var_order
                    if v.startswith(f"x_{s['id']}_") and assignment.get(v, 0) == 1]
            if len(asgn) > 1:
                feasible = False
                break

        gap = (100 * (exact_obj - reeval) / abs(exact_obj)
               if exact_obj != 0 and feasible else None)

        run_record = {
            "run_index": seed_idx,
            "initial_point": init_pt.tolist(),
            "algorithm_globals_seed": seed_idx,
            "success": True,
            "raw_fval": raw_fval,
            "sign_corrected_obj": qaoa_obj,
            "reeval_obj": reeval,
            "assignment": assignment,
            "feasible": feasible,
            "optimality_gap_pct": gap,
            "cobyla_evaluations": eval_count[0],
            "wall_sec": wall,
            "optimizer_trace": optimizer_trace,
            "error": None,
        }
        status = (f"obj={reeval:.4f} gap={gap:.2f}% feasible={feasible}"
                  if feasible else f"INFEASIBLE obj={reeval:.4f}")

    except Exception as e:
        wall = time.monotonic() - t0
        run_record = {
            "run_index": seed_idx,
            "initial_point": init_pt.tolist(),
            "algorithm_globals_seed": seed_idx,
            "success": False,
            "raw_fval": None,
            "sign_corrected_obj": None,
            "reeval_obj": None,
            "assignment": None,
            "feasible": None,
            "optimality_gap_pct": None,
            "cobyla_evaluations": eval_count[0],
            "wall_sec": wall,
            "optimizer_trace": optimizer_trace,
            "error": str(e),
        }
        status = f"ERROR: {e}"

    all_runs.append(run_record)
    all_runs_sorted = sorted(all_runs, key=lambda r: r["run_index"])
    print(f"  Run {seed_idx+1:2d}/{N_SEEDS}: {wall:.1f}s  {status}", flush=True)

    # Checkpoint after every seed
    ckpt_data = {
        "checkpoint_utc": datetime.datetime.utcnow().strftime("%Y%m%dT%H%M%SZ"),
        "n_completed": len(all_runs),
        "exact_optimum": exact_obj,
        "runs": all_runs_sorted,
    }
    CHECKPOINT_PATH.write_text(json.dumps(ckpt_data, indent=2))

# ---------------------------------------------------------------------------
# Final statistics
# ---------------------------------------------------------------------------
all_runs_sorted   = sorted(all_runs, key=lambda r: r["run_index"])
successful        = [r for r in all_runs_sorted if r["success"]]
feasible_runs     = [r for r in successful if r["feasible"]]
infeasible_runs   = [r for r in successful if not r["feasible"]]
error_runs        = [r for r in all_runs_sorted if not r["success"]]

objs  = [r["reeval_obj"] for r in feasible_runs]
gaps  = [r["optimality_gap_pct"] for r in feasible_runs]
times = [r["wall_sec"] for r in successful]
hits  = sum(1 for g in gaps if g is not None and abs(g) < 0.01)
t_total = time.monotonic() - t_total_start

print(f"\n{'='*60}", flush=True)
print(f"SUMMARY  ({N_SEEDS} runs)", flush=True)
print(f"{'='*60}", flush=True)
print(f"  Successful runs:      {len(successful)}/{N_SEEDS}", flush=True)
print(f"  Feasible runs:        {len(feasible_runs)}/{N_SEEDS}", flush=True)
print(f"  Infeasible runs:      {len(infeasible_runs)}/{N_SEEDS}", flush=True)
print(f"  Error runs:           {len(error_runs)}/{N_SEEDS}", flush=True)
if feasible_runs:
    print(f"  Optimum-hit rate:     {hits}/{len(feasible_runs)} (gap < 0.01%)", flush=True)
    print(f"  Objective range:      [{min(objs):.4f}, {max(objs):.4f}]", flush=True)
    print(f"  Objective mean:       {np.mean(objs):.4f}", flush=True)
    print(f"  Gap range:            [{min(gaps):.4f}%, {max(gaps):.4f}%]", flush=True)
    print(f"  Gap mean (feasible):  {np.mean(gaps):.4f}%", flush=True)
if times:
    print(f"  Runtime range:        [{min(times):.1f}s, {max(times):.1f}s]", flush=True)
    print(f"  Runtime mean:         {np.mean(times):.1f}s", flush=True)
print(f"  Total session time:   {t_total:.1f}s", flush=True)

# ---------------------------------------------------------------------------
# Save final JSON and CSV
# ---------------------------------------------------------------------------
timestamp_end = datetime.datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
full_record = {
    "experiment":          "qaoa_20seeds",
    "timestamp_start_utc": timestamp_start,
    "timestamp_end_utc":   timestamp_end,
    "versions":            versions,
    "instance_sha256":     instance_sha256,
    "exact_optimum":       exact_obj,
    "qaoa_config": {
        "reps": REPS, "maxiter_cobyla": MAXITER,
        "cobyla_maxiter_meaning": "maximum function evaluations (scipy maxfun)",
        "initial_point_strategy": "uniform random in [0, pi], numpy rng seed=42",
        "n_runs": N_SEEDS,
        "sampler": "qiskit.primitives.Sampler (statevector, no shot noise)",
        "note_on_variability": (
            "COBYLA is deterministic for fixed inputs and deterministic objective evaluations. "
            "Variability across runs arises from different initial angle vectors, not from "
            "COBYLA itself or the statevector Sampler."
        ),
    },
    "statistics": {
        "n_runs": N_SEEDS,
        "n_successful": len(successful),
        "n_feasible": len(feasible_runs),
        "n_infeasible": len(infeasible_runs),
        "n_errors": len(error_runs),
        "feasibility_rate_pct": 100 * len(feasible_runs) / N_SEEDS,
        "optimum_hit_count": hits if feasible_runs else None,
        "optimum_hit_rate_pct": 100 * hits / len(feasible_runs) if feasible_runs else None,
        "obj_min": min(objs) if objs else None,
        "obj_max": max(objs) if objs else None,
        "obj_mean": float(np.mean(objs)) if objs else None,
        "obj_std":  float(np.std(objs))  if objs else None,
        "gap_min_pct":  min(gaps)             if gaps else None,
        "gap_max_pct":  max(gaps)             if gaps else None,
        "gap_mean_pct": float(np.mean(gaps))  if gaps else None,
        "gap_std_pct":  float(np.std(gaps))   if gaps else None,
        "runtime_min_sec":  min(times)             if times else None,
        "runtime_max_sec":  max(times)             if times else None,
        "runtime_mean_sec": float(np.mean(times))  if times else None,
        "runtime_std_sec":  float(np.std(times))   if times else None,
        "total_session_sec": t_total,
    },
    "runs": all_runs_sorted,
}

out_json = OUT_DIR / f"qaoa_20seeds_{timestamp_end}.json"
out_json.write_text(json.dumps(full_record, indent=2))
print(f"\nSaved JSON: {out_json}", flush=True)

out_csv = OUT_DIR / f"qaoa_20seeds_{timestamp_end}.csv"
with open(out_csv, "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["run_index", "success", "feasible", "reeval_obj", "exact_obj",
                     "optimality_gap_pct", "cobyla_evaluations", "wall_sec", "error"])
    for r in all_runs_sorted:
        writer.writerow([
            r["run_index"], r["success"], r["feasible"],
            r["reeval_obj"], exact_obj, r["optimality_gap_pct"],
            r["cobyla_evaluations"], round(r["wall_sec"], 3), r["error"] or "",
        ])
print(f"Saved CSV:  {out_csv}", flush=True)

# Clean up checkpoint on successful completion
if CHECKPOINT_PATH.exists():
    CHECKPOINT_PATH.unlink()
    print("Checkpoint removed (run complete).", flush=True)

print("\n20-seed experiment complete.", flush=True)
