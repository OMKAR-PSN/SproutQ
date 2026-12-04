"""
01_validate_instance.py — Load, hash, and fully characterise the 4x4 instance.

Outputs (to research_revision/results/raw/):
  instance_4x4_validated.json  — full QUBO characterisation + hashes
  instance_4x4_exact.json      — exact binary optimum via source-wise closed-form
                                  AND independent enumeration (cross-check)

Run from repository root:
    python research_revision/scripts/01_validate_instance.py

NO Qiskit required. Fails explicitly if data or modules are missing.
"""
import hashlib
import itertools
import json
import sys
import time
from math import radians, sin, cos, sqrt, atan2
from pathlib import Path

# ---------------------------------------------------------------------------
# 1. Locate source files — read-only; never import from src/ to avoid
#    accidentally exercising the application's mock fallback.
# ---------------------------------------------------------------------------
REPO_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR = REPO_ROOT / "data"
OUT_DIR = REPO_ROOT / "research_revision" / "results" / "raw"
OUT_DIR.mkdir(parents=True, exist_ok=True)

INSTANCE_PATH = DATA_DIR / "instance_4x4.json"
if not INSTANCE_PATH.exists():
    INSTANCE_PATH = REPO_ROOT / "research_revision" / "data" / "original" / "instance_4x4.json"
if not INSTANCE_PATH.exists():
    sys.exit("ERROR: instance_4x4.json not found in data/ or research_revision/data/original/")

raw_bytes = INSTANCE_PATH.read_bytes()
sha256 = hashlib.sha256(raw_bytes).hexdigest()
md5    = hashlib.md5(raw_bytes).hexdigest()

instance = json.loads(raw_bytes)
print(f"Loaded: {INSTANCE_PATH}")
print(f"  SHA-256 : {sha256}")
print(f"  MD5     : {md5}")
print(f"  Size    : {len(raw_bytes)} bytes")

# ---------------------------------------------------------------------------
# 2. QUBO parameters — replicated exactly from quantum_solver.py build_qubo()
#    for independent validation. No import from src/.
# ---------------------------------------------------------------------------
W_DEMAND  = 10.0
W_URGENCY = 5.0
W_COST    = 1.0
WEATHER   = None   # no weather for baseline

CAT_SENS = {
    "cooked_meals": 1.00,
    "dairy":        0.85,
    "produce":      0.50,
    "bakery":       0.45,
    "canned_goods": 0.10,
}

def haversine_km(lat1, lon1, lat2, lon2):
    R = 6371.0
    dlat, dlon = radians(lat2 - lat1), radians(lon2 - lon1)
    a = sin(dlat/2)**2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon/2)**2
    return 2 * R * atan2(sqrt(a), sqrt(1 - a))

sources = instance["sources"]
ngos    = instance["ngos"]

# Urgency scores (no weather)
urgency = {}
for s in sources:
    sens = CAT_SENS.get(s["category"], 0.5)
    effective_expiry = s["expiry_hours"]   # no spoilage multiplier
    urgency[s["id"]] = max(0.1, 1.0 - effective_expiry / 48.0)

priority = {n["id"]: n["priority"] for n in ngos}
qty      = {s["id"]: s["quantity_kg"] for s in sources}
dist     = {
    (s["id"], n["id"]): haversine_km(s["lat"], s["lon"], n["lat"], n["lon"])
    for s in sources for n in ngos
}

# Eligible pairs
var_names = {}
for s in sources:
    for n in ngos:
        if s["category"] in n["accepted_categories"]:
            name = f"x_{s['id']}_{n['id']}"
            var_names[(s["id"], n["id"])] = name

print(f"\nEligible (source, NGO) pairs: {len(var_names)}")
print("  Variable mapping:")
for (sid, nid), vname in sorted(var_names.items()):
    print(f"    {vname:35s}  dist={dist[(sid,nid)]:.3f} km")

# Linear coefficients
linear = {}
for (sid, nid), name in var_names.items():
    reward = W_DEMAND * qty[sid] / 100.0 + W_URGENCY * urgency[sid] * priority[nid]
    cost   = W_COST   * dist[(sid, nid)] * 0.1
    linear[name] = reward - cost

# Penalty
M = max(abs(v) for v in linear.values())
penalty = 3 * M * len(ngos)

print(f"\nLinear coefficients (maximize):")
for name, coef in sorted(linear.items()):
    print(f"    {name:35s}  {coef:+.6f}")
print(f"\nPenalty magnitude P = 3 * max|linear| * n_ngos")
print(f"  max|linear| = {M:.6f}")
print(f"  n_ngos      = {len(ngos)}")
print(f"  P           = {penalty:.6f}")

# Quadratic coefficients (penalty: at-most-one per source)
quadratic = {}
for s in sources:
    edges = [var_names[(s["id"], n["id"])] for n in ngos if (s["id"], n["id"]) in var_names]
    for a in range(len(edges)):
        for b in range(a + 1, len(edges)):
            key = (edges[a], edges[b])
            quadratic[key] = quadratic.get(key, 0) - penalty

print(f"\nQuadratic penalty pairs: {len(quadratic)}")
for (va, vb), coef in sorted(quadratic.items()):
    print(f"    ({va}, {vb})  {coef:+.6f}")

# ---------------------------------------------------------------------------
# 3. Exact binary optimum — source-wise closed-form (source-separable structure)
# ---------------------------------------------------------------------------
# Since sources have disjoint variable sets and penalties only apply within
# a source, the QUBO decomposes: optimise each source independently.
# For each source, the best feasible assignment is the NGO with highest
# linear coefficient (or "none assigned" if all coefficients are negative).
print("\n" + "=" * 60)
print("Source-wise exact solution (closed-form):")
print("=" * 60)

sw_assignment = {}
sw_objective  = 0.0
for s in sources:
    candidates = {
        n["id"]: linear[var_names[(s["id"], n["id"])]]
        for n in ngos if (s["id"], n["id"]) in var_names
    }
    if not candidates:
        print(f"  {s['id']}: no eligible NGO")
        continue
    best_ngo = max(candidates, key=candidates.get)
    best_val = candidates[best_ngo]
    # Assign iff positive; assigning a negative-coefficient variable reduces objective
    if best_val > 0:
        sw_assignment[s["id"]] = best_ngo
        sw_objective += best_val
        print(f"  {s['id']} -> {best_ngo}  coef={best_val:+.6f}  (assigned)")
    else:
        print(f"  {s['id']}: best coef={best_val:+.6f} <= 0  (not assigned)")

print(f"\n  Source-wise objective: {sw_objective:.6f}")

# Build the full bitstring for the source-wise solution
var_order = list(var_names.values())
sw_bits = {v: 0 for v in var_order}
for sid, nid in sw_assignment.items():
    sw_bits[var_names[(sid, nid)]] = 1

# ---------------------------------------------------------------------------
# 4. Independent enumeration — brute-force all 2^N assignments
# ---------------------------------------------------------------------------
import numpy as np

n = len(var_order)
print(f"\n{'=' * 60}")
print(f"Enumeration cross-check ({n} variables, {2**n} candidates):")
print(f"{'=' * 60}")

c_vec = np.array([linear[v] for v in var_order])
# Build Q matrix: Q[i,j] = penalty coef for pair (var_order[i], var_order[j])
Q = np.zeros((n, n))
vi = {v: i for i, v in enumerate(var_order)}
for (va, vb), coef in quadratic.items():
    ia, ib = vi[va], vi[vb]
    Q[ia, ib] += coef
    Q[ib, ia] += coef   # symmetric

t0 = time.monotonic()
all_bits = np.array(list(itertools.product([0, 1], repeat=n)), dtype=np.float64)
vals = all_bits @ c_vec + np.sum((all_bits @ Q) * all_bits, axis=1)
enum_runtime = time.monotonic() - t0

best_idx  = int(np.argmax(vals))
best_val  = float(vals[best_idx])
best_bits = all_bits[best_idx].astype(int).tolist()
best_assign = dict(zip(var_order, best_bits))

print(f"  Enumeration runtime : {enum_runtime:.6f} s")
print(f"  Best objective      : {best_val:.6f}")
print(f"  Best assignment     :")
for v, b in best_assign.items():
    if b:
        print(f"    {v} = 1")

# Verify feasibility: at most one NGO per source
print("\n  Feasibility check (at-most-one per source):")
feasible = True
for s in sources:
    assigned = [v for v in var_order if v.startswith(f"x_{s['id']}_") and best_assign.get(v, 0) == 1]
    if len(assigned) > 1:
        print(f"    {s['id']}: INFEASIBLE — {assigned}")
        feasible = False
    else:
        print(f"    {s['id']}: OK  ({assigned if assigned else 'unassigned'})")

# Cross-check
sw_obj_enum = float(np.array([sw_bits[v] for v in var_order]) @ c_vec
              + np.sum((np.array([sw_bits[v] for v in var_order]) @ Q)
                       * np.array([sw_bits[v] for v in var_order])))

print(f"\n  Source-wise objective (re-evaluated via Q): {sw_obj_enum:.6f}")
print(f"  Enumeration best objective               : {best_val:.6f}")

agree = abs(sw_obj_enum - best_val) < 1e-9
print(f"  Cross-check: {'AGREE' if agree else 'DISAGREE — investigate'}")

# ---------------------------------------------------------------------------
# 5. Save validated results
# ---------------------------------------------------------------------------
out = {
    "instance_file":    str(INSTANCE_PATH),
    "sha256":           sha256,
    "md5":              md5,
    "file_size_bytes":  len(raw_bytes),
    "qubo_parameters": {
        "w_demand":   W_DEMAND,
        "w_urgency":  W_URGENCY,
        "w_cost":     W_COST,
        "weather":    WEATHER,
    },
    "urgency_scores":   urgency,
    "linear_coefficients":    linear,
    "quadratic_coefficients": {f"{a}|{b}": v for (a, b), v in quadratic.items()},
    "penalty": {
        "max_abs_linear": M,
        "n_ngos":         len(ngos),
        "P":              penalty,
        "formula":        "P = 3 * max(|linear|) * n_ngos",
    },
    "variable_order": var_order,
    "n_variables":    n,
    "eligible_pairs": len(var_names),
    "exact_result": {
        "method":           "enumeration",
        "objective":        round(best_val, 8),
        "assignment":       best_assign,
        "runtime_sec":      round(enum_runtime, 8),
        "feasible":         feasible,
    },
    "sourcewise_result": {
        "method":    "source-separable closed-form",
        "objective": round(sw_obj_enum, 8),
        "assignment": sw_bits,
        "agrees_with_enumeration": agree,
    },
}

out_path = OUT_DIR / "instance_4x4_validated.json"
out_path.write_text(json.dumps(out, indent=2))
print(f"\nSaved: {out_path}")

if not agree:
    sys.exit("ERROR: source-wise and enumeration solutions disagree — check QUBO construction")
if not feasible:
    sys.exit("ERROR: enumeration best solution is infeasible — check QUBO construction")

print(f"\nExact binary optimum: {best_val:.6f}")
print("Validation PASSED.")

