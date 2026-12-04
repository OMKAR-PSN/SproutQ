"""
02_qaoa_pilot.py — Single genuine QAOA run.

Guarantees:
  - Hard-fails on any missing Qiskit import (no fallback, no mock).
  - Uses real QUBO coefficients computed here, not from quantum_solver.py.
  - Primary extraction rule: most-probable bitstring from sampler output.
  - All timing via time.monotonic().
  - Full optimizer trace captured.

Run from repository root with the research venv active:
    python research_revision/scripts/02_qaoa_pilot.py

Output: research_revision/results/raw/qaoa_pilot_<timestamp>.json
"""
import hashlib
import inspect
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
# 0. Hard-fail imports — no try/except fallback
# ---------------------------------------------------------------------------
print("Importing Qiskit packages (hard-fail if absent)...")
t_import_start = time.monotonic()

import numpy as np
from qiskit.primitives import Sampler
from qiskit_algorithms import QAOA
from qiskit_algorithms.optimizers import COBYLA
from qiskit_algorithms.utils import algorithm_globals
from qiskit_optimization import QuadraticProgram
from qiskit_optimization.algorithms import MinimumEigenOptimizer
from qiskit_optimization.converters import QuadraticProgramToQubo

import qiskit
import qiskit_aer
import qiskit_algorithms
import qiskit_optimization

t_import_end = time.monotonic()
print(f"  All imports succeeded in {t_import_end - t_import_start:.3f} s")

# ---------------------------------------------------------------------------
# 1. Version record
# ---------------------------------------------------------------------------
versions = {
    "python":               sys.version,
    "python_executable":    sys.executable,
    "qiskit":               qiskit.__version__,
    "qiskit_aer":           qiskit_aer.__version__,
    "qiskit_algorithms":    qiskit_algorithms.__version__,
    "qiskit_optimization":  qiskit_optimization.__version__,
    "numpy":                np.__version__,
}
print("\nVersions:")
for k, v in versions.items():
    print(f"  {k}: {v}")

# ---------------------------------------------------------------------------
# 2. Script hash (for reproducibility record)
# ---------------------------------------------------------------------------
script_bytes = Path(__file__).read_bytes()
script_sha256 = hashlib.sha256(script_bytes).hexdigest()

# ---------------------------------------------------------------------------
# 3. Instance loading and QUBO construction
#    (independent of src/quantum_solver.py — no import from application code)
# ---------------------------------------------------------------------------
REPO_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR  = REPO_ROOT / "data"
OUT_DIR   = REPO_ROOT / "research_revision" / "results" / "raw"
OUT_DIR.mkdir(parents=True, exist_ok=True)

INSTANCE_PATH = DATA_DIR / "instance_4x4.json"
if not INSTANCE_PATH.exists():
    INSTANCE_PATH = REPO_ROOT / "research_revision" / "data" / "original" / "instance_4x4.json"
if not INSTANCE_PATH.exists():
    sys.exit("ERROR: instance_4x4.json not found")

raw_bytes = INSTANCE_PATH.read_bytes()
instance_sha256 = hashlib.sha256(raw_bytes).hexdigest()
instance = json.loads(raw_bytes)

W_DEMAND  = 10.0
W_URGENCY = 5.0
W_COST    = 1.0

CAT_SENS = {
    "cooked_meals": 1.00,
    "dairy":        0.85,
    "produce":      0.50,
    "bakery":       0.45,
    "canned_goods": 0.10,
}

def haversine_km(lat1, lon1, lat2, lon2):
    R = 6371.0
    dlat, dlon = radians(lat2-lat1), radians(lon2-lon1)
    a = sin(dlat/2)**2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon/2)**2
    return 2 * R * atan2(sqrt(a), sqrt(1-a))

sources = instance["sources"]
ngos    = instance["ngos"]

urgency = {}
for s in sources:
    sens = CAT_SENS.get(s["category"], 0.5)
    urgency[s["id"]] = max(0.1, 1.0 - s["expiry_hours"] / 48.0)

priority = {n["id"]: n["priority"] for n in ngos}
qty      = {s["id"]: s["quantity_kg"] for s in sources}
dist     = {
    (s["id"], n["id"]): haversine_km(s["lat"], s["lon"], n["lat"], n["lon"])
    for s in sources for n in ngos
}

var_names = {}
for s in sources:
    for n in ngos:
        if s["category"] in n["accepted_categories"]:
            var_names[(s["id"], n["id"])] = f"x_{s['id']}_{n['id']}"

n_vars = len(var_names)
print(f"\nEligible pairs / qubits: {n_vars}")

linear = {}
for (sid, nid), name in var_names.items():
    reward = W_DEMAND * qty[sid] / 100.0 + W_URGENCY * urgency[sid] * priority[nid]
    cost   = W_COST * dist[(sid, nid)] * 0.1
    linear[name] = reward - cost

M = max(abs(v) for v in linear.values())
penalty = 3 * M * len(ngos)

quadratic = {}
for s in sources:
    edges = [var_names[(s["id"], n["id"])] for n in ngos if (s["id"], n["id"]) in var_names]
    for a in range(len(edges)):
        for b in range(a + 1, len(edges)):
            key = (edges[a], edges[b])
            quadratic[key] = quadratic.get(key, 0) - penalty

# Build QuadraticProgram
qp = QuadraticProgram("food_redistribution_binary")
for name in var_names.values():
    qp.binary_var(name)
qp.maximize(linear=linear, quadratic=quadratic)

print(f"QP built: {qp.get_num_binary_vars()} binary variables")

# ---------------------------------------------------------------------------
# 4. Exact binary optimum (enumeration, for gap calculation)
# ---------------------------------------------------------------------------
var_order = [v.name for v in qp.variables]
c_vec = np.array([linear[v] for v in var_order])
vi    = {v: i for i, v in enumerate(var_order)}
Q_mat = np.zeros((n_vars, n_vars))
for (va, vb), coef in quadratic.items():
    ia, ib = vi[va], vi[vb]
    Q_mat[ia, ib] += coef
    Q_mat[ib, ia] += coef

all_bits = np.array(list(itertools.product([0, 1], repeat=n_vars)), dtype=np.float64)
vals     = all_bits @ c_vec + np.sum((all_bits @ Q_mat) * all_bits, axis=1)
exact_idx = int(np.argmax(vals))
exact_obj = float(vals[exact_idx])
exact_bits = all_bits[exact_idx].astype(int).tolist()
exact_assign = dict(zip(var_order, exact_bits))
print(f"Exact binary optimum: {exact_obj:.6f}")

# ---------------------------------------------------------------------------
# 5. QAOA configuration
# ---------------------------------------------------------------------------
REPS    = 2
MAXITER = 100
SEED    = 42

algorithm_globals.random_seed = SEED

# COBYLA in scipy: maxiter controls the maximum number of function evaluations.
# Note: in scipy.optimize.fmin_cobyla, maxfun (not maxiter) is the parameter;
# qiskit_algorithms COBYLA wraps scipy and passes maxiter as maxfun.
# We document the actual parameter name in the optimizer kwargs.
optimizer = COBYLA(maxiter=MAXITER)

# Record initial angles (None means Qiskit will use its default initialisation,
# which for QAOA with the statevector Sampler is zeros for all angles).
initial_point = None   # Qiskit QAOA default: zeros

# ---------------------------------------------------------------------------
# 6. Optimizer trace capture
# ---------------------------------------------------------------------------
optimizer_trace = []   # list of {"iteration": i, "fval": float, "x": list}
eval_count = [0]

original_minimize = None
_wrapped_sampler_calls = []

# Wrap COBYLA to capture iterations
class TracingCOBYLA(COBYLA):
    def minimize(self, fun, x0, jac=None, bounds=None):
        traced_x = []
        traced_f = []
        def traced_fun(x):
            f = fun(x)
            eval_count[0] += 1
            optimizer_trace.append({
                "evaluation": eval_count[0],
                "angles": x.tolist(),
                "fval": float(f),
            })
            return f
        result = super().minimize(traced_fun, x0, jac=jac, bounds=bounds)
        return result

tracing_optimizer = TracingCOBYLA(maxiter=MAXITER)

sampler = Sampler()
qaoa    = QAOA(sampler=sampler, optimizer=tracing_optimizer, reps=REPS,
               initial_point=initial_point)
eigen_optimizer = MinimumEigenOptimizer(qaoa)

converter = QuadraticProgramToQubo()
qubo      = converter.convert(qp)

print(f"\nQAOA configuration:")
print(f"  reps             = {REPS}")
print(f"  maxiter (COBYLA) = {MAXITER}")
print(f"  initial_point    = {initial_point!r}  (None => Qiskit default zeros)")
print(f"  seed             = {SEED}")
print(f"  Sampler          = {type(sampler).__name__} (statevector, no shots noise)")
print(f"  QUBO variables   = {qubo.get_num_binary_vars()}")

# ---------------------------------------------------------------------------
# 7. Run QAOA
# ---------------------------------------------------------------------------
print(f"\nStarting QAOA...")
t_qaoa_start = time.monotonic()
result = eigen_optimizer.solve(qubo)
t_qaoa_end   = time.monotonic()
qaoa_wall_sec = t_qaoa_end - t_qaoa_start

print(f"QAOA complete in {qaoa_wall_sec:.3f} s")

# ---------------------------------------------------------------------------
# 8. Introspect ansatz
# ---------------------------------------------------------------------------
ansatz_info = {}
try:
    ansatz = qaoa.ansatz
    ansatz_info["num_parameters"] = ansatz.num_parameters if ansatz else None
    ansatz_info["num_qubits"]     = ansatz.num_qubits if ansatz else None
    print(f"  Ansatz qubits:      {ansatz_info['num_qubits']}")
    print(f"  Ansatz parameters:  {ansatz_info['num_parameters']}")
except Exception as e:
    ansatz_info["error"] = str(e)
    print(f"  Could not inspect ansatz: {e}")

# ---------------------------------------------------------------------------
# 9. Extract result
#    Primary rule: most-probable bitstring from result.x (MinimumEigenOptimizer
#    decodes the highest-probability bitstring from the sampler distribution).
# ---------------------------------------------------------------------------
raw_fval = result.fval
x_arr    = list(result.x)
var_names_result = list(result.variable_names)

# result.fval for a QUBO minimisation problem: Qiskit minimises,
# so fval is typically negative (negated maximisation objective).
# The sign correction used in compare.py HEAD (commit 0f68829):
#   qaoa_true_value = -fval if fval < 0 else fval
qaoa_obj_signed   = -raw_fval if raw_fval < 0 else raw_fval

# Independent re-evaluation of returned bitstring against ORIGINAL linear/quadratic
assignment_dict = dict(zip(var_names_result, [int(round(x)) for x in x_arr]))
bits_vec = np.array([assignment_dict.get(v, 0) for v in var_order], dtype=np.float64)
reeval_obj = float(bits_vec @ c_vec + np.sum((bits_vec @ Q_mat) * bits_vec))

print(f"\n--- RESULT ---")
print(f"  raw fval (Qiskit minimiser):    {raw_fval:.6f}")
print(f"  sign-corrected objective:       {qaoa_obj_signed:.6f}")
print(f"  re-evaluated from QUBO:         {reeval_obj:.6f}")

# Feasibility
print(f"\n  Feasibility (at-most-one per source):")
feasible = True
assigned_ngos = {}
for s in sources:
    asgn = [v for v in var_order if v.startswith(f"x_{s['id']}_") and assignment_dict.get(v, 0) == 1]
    if len(asgn) > 1:
        print(f"    {s['id']}: INFEASIBLE  ({asgn})")
        feasible = False
    else:
        print(f"    {s['id']}: OK  ({asgn if asgn else 'unassigned'})")
        if asgn:
            assigned_ngos[s["id"]] = asgn[0].split("_", 2)[2]  # ngo id portion

optimality_gap_pct = (
    100 * (exact_obj - reeval_obj) / abs(exact_obj)
    if exact_obj != 0 and feasible else None
)

print(f"\n  Exact optimum:          {exact_obj:.6f}")
print(f"  QAOA re-eval objective: {reeval_obj:.6f}")
print(f"  Optimality gap:         {f'{optimality_gap_pct:.4f}%' if optimality_gap_pct is not None else 'N/A (infeasible)'}")
print(f"  Feasible:               {feasible}")
print(f"  COBYLA evaluations:     {eval_count[0]}")
print(f"  QAOA wall time:         {qaoa_wall_sec:.3f} s")

# ---------------------------------------------------------------------------
# 10. Save full record
# ---------------------------------------------------------------------------
import datetime
timestamp = datetime.datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")

record = {
    "experiment":   "qaoa_pilot",
    "timestamp_utc": timestamp,
    "script_sha256": script_sha256,
    "versions": versions,
    "instance": {
        "path":    str(INSTANCE_PATH),
        "sha256":  instance_sha256,
        "n_sources": len(sources),
        "n_ngos":    len(ngos),
        "n_eligible_pairs": n_vars,
    },
    "qubo_parameters": {
        "w_demand": W_DEMAND, "w_urgency": W_URGENCY, "w_cost": W_COST,
        "weather": None, "penalty": penalty,
        "max_abs_linear": M,
    },
    "linear_coefficients": linear,
    "urgency_scores": urgency,
    "qaoa_config": {
        "reps": REPS,
        "maxiter_cobyla": MAXITER,
        "cobyla_maxiter_meaning": "maximum number of function evaluations passed to scipy.optimize.fmin_cobyla as maxfun",
        "initial_point": initial_point,
        "seed_algorithm_globals": SEED,
        "sampler_type": type(sampler).__name__,
        "sampler_shots": "statevector (exact amplitudes, no shot noise)",
    },
    "ansatz": ansatz_info,
    "exact_reference": {
        "method": "enumeration",
        "objective": round(exact_obj, 8),
        "assignment": exact_assign,
    },
    "qaoa_result": {
        "raw_fval_qiskit":    raw_fval,
        "sign_corrected_obj": qaoa_obj_signed,
        "reeval_obj_from_qubo": reeval_obj,
        "assignment": assignment_dict,
        "feasible": feasible,
        "optimality_gap_pct": optimality_gap_pct,
        "cobyla_evaluations": eval_count[0],
        "qaoa_wall_sec": qaoa_wall_sec,
    },
    "optimizer_trace_length": len(optimizer_trace),
    "optimizer_trace": optimizer_trace,  # full trace
    "timing_notes": "All times via time.monotonic(). Wall time covers QAOA.solve() call only, excluding QUBO conversion and import.",
}

out_path = OUT_DIR / f"qaoa_pilot_{timestamp}.json"
out_path.write_text(json.dumps(record, indent=2))
print(f"\nSaved: {out_path}")
print("\nPilot complete.")

