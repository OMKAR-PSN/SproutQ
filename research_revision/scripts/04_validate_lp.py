"""
04_validate_lp.py — Full-precision LP validation, independent of any application rounding.

Validates the continuous allocation (LP, not ILP — variables are continuous).
Checks supply, demand, storage, transfer bounds, and objective values independently.
Does NOT compare to the binary QAOA model (different feasible spaces).

Run from repository root with the research venv active (pulp required):
    python research_revision/scripts/04_validate_lp.py

Output: research_revision/results/raw/lp_validated_<timestamp>.json
"""
import hashlib
import json
import sys
import time
import datetime
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
DATA_DIR  = REPO_ROOT / "data"
OUT_DIR   = REPO_ROOT / "research_revision" / "results" / "raw"
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Hard-fail PuLP import
try:
    import pulp
    print(f"PuLP version: {pulp.__version__}")
except ImportError:
    sys.exit("ERROR: pulp not installed — activate the research venv")

try:
    import numpy as np
    print(f"NumPy version: {np.__version__}")
except ImportError:
    sys.exit("ERROR: numpy not installed")

# ---------------------------------------------------------------------------
# 1. Load instance
# ---------------------------------------------------------------------------
INSTANCE_PATH = DATA_DIR / "instance_4x4.json"
if not INSTANCE_PATH.exists():
    INSTANCE_PATH = REPO_ROOT / "research_revision" / "data" / "original" / "instance_4x4.json"
raw_bytes = INSTANCE_PATH.read_bytes()
sha256 = hashlib.sha256(raw_bytes).hexdigest()
instance = json.loads(raw_bytes)

sources = instance["sources"]
ngos    = instance["ngos"]
print(f"\nInstance: {len(sources)} sources, {len(ngos)} NGOs")
print(f"  SHA-256: {sha256}")

# ---------------------------------------------------------------------------
# 2. LP parameters — replicated from classical_solver.py build/solve logic
#    for independent validation. No import from src/.
# ---------------------------------------------------------------------------
W_DEMAND  = 10.0
W_URGENCY = 5.0
W_COST    = 1.0
MAX_TRANSFER_KG = 150.0

CAT_SENS = {
    "cooked_meals": 1.00, "dairy": 0.85, "produce": 0.50,
    "bakery": 0.45, "canned_goods": 0.10,
}

from math import radians, sin, cos, sqrt, atan2

def haversine_km(lat1, lon1, lat2, lon2):
    R = 6371.0
    dlat, dlon = radians(lat2 - lat1), radians(lon2 - lon1)
    a = sin(dlat/2)**2 + cos(radians(lat1))*cos(radians(lat2))*sin(dlon/2)**2
    return 2 * R * atan2(sqrt(a), sqrt(1 - a))

urgency = {s["id"]: max(0.1, 1.0 - s["expiry_hours"] / 48.0) for s in sources}
priority = {n["id"]: n["priority"] for n in ngos}
qty      = {s["id"]: s["quantity_kg"] for s in sources}
demand   = {n["id"]: n["demand_kg"] for n in ngos}
storage  = {n["id"]: n["storage_capacity_kg"] for n in ngos}
dist     = {(s["id"], n["id"]): haversine_km(s["lat"], s["lon"], n["lat"], n["lon"])
            for s in sources for n in ngos}

# ---------------------------------------------------------------------------
# 3. Build LP model — CONTINUOUS allocation (not integer / binary)
# ---------------------------------------------------------------------------
prob = pulp.LpProblem("food_lp_validation", pulp.LpMaximize)

x = {}
eligible = []
for s in sources:
    for n in ngos:
        if s["category"] in n["accepted_categories"]:
            eligible.append((s["id"], n["id"]))
            ub = min(qty[s["id"]], storage[n["id"]], MAX_TRANSFER_KG)
            x[(s["id"], n["id"])] = pulp.LpVariable(
                f"x_{s['id']}_{n['id']}", lowBound=0, upBound=ub, cat="Continuous"
            )

print(f"LP variables (eligible pairs): {len(eligible)}")

# Objective
obj_terms = []
for (sid, nid), var in x.items():
    per_kg_coef = W_DEMAND + W_URGENCY * urgency[sid] * priority[nid] - W_COST * dist[(sid, nid)] * 0.1
    obj_terms.append(per_kg_coef * var)
prob += pulp.lpSum(obj_terms), "Objective"

# Supply constraints
for s in sources:
    vars_s = [x[(s["id"], n["id"])] for n in ngos if (s["id"], n["id"]) in x]
    if vars_s:
        prob += pulp.lpSum(vars_s) <= qty[s["id"]], f"supply_{s['id']}"

# Demand/storage constraints (soft upper bound via min(demand, storage))
for n in ngos:
    vars_n = [x[(s["id"], n["id"])] for s in sources if (s["id"], n["id"]) in x]
    if vars_n:
        prob += pulp.lpSum(vars_n) <= min(demand[n["id"]], storage[n["id"]]), f"recv_{n['id']}"

# ---------------------------------------------------------------------------
# 4. Solve
# ---------------------------------------------------------------------------
t0 = time.monotonic()
solver = pulp.PULP_CBC_CMD(msg=1)
status = prob.solve(solver)
lp_wall = time.monotonic() - t0

print(f"\nLP status : {pulp.LpStatus[prob.status]}")
print(f"LP wall   : {lp_wall:.6f} s")
print(f"Objective : {pulp.value(prob.objective):.8f}")

# ---------------------------------------------------------------------------
# 5. Full-precision extraction BEFORE any rounding
# ---------------------------------------------------------------------------
allocations = []
for (sid, nid), var in x.items():
    val = pulp.value(var)
    if val is not None and val > 1e-9:  # above solver tolerance, not display threshold
        per_kg = W_DEMAND + W_URGENCY * urgency[sid] * priority[nid] - W_COST * dist[(sid, nid)] * 0.1
        allocations.append({
            "source": sid, "ngo": nid,
            "kg_full_precision": val,
            "kg_rounded_2dp":    round(val, 2),
            "per_kg_coef":       per_kg,
            "contribution":      val * per_kg,
            "distance_km":       dist[(sid, nid)],
        })

# ---------------------------------------------------------------------------
# 6. Independent feasibility check
# ---------------------------------------------------------------------------
supply_used = {s["id"]: 0.0 for s in sources}
demand_recv = {n["id"]: 0.0 for n in ngos}
for a in allocations:
    supply_used[a["source"]] += a["kg_full_precision"]
    demand_recv[a["ngo"]]    += a["kg_full_precision"]

print("\nSupply feasibility:")
supply_ok = True
for s in sources:
    used = supply_used[s["id"]]
    cap  = qty[s["id"]]
    ok   = used <= cap + 1e-6
    print(f"  {s['id']}: used={used:.6f} <= cap={cap:.1f}  {'OK' if ok else 'VIOLATED'}")
    if not ok: supply_ok = False

print("\nDemand/storage feasibility:")
recv_ok = True
for n in ngos:
    recv = demand_recv[n["id"]]
    cap  = min(demand[n["id"]], storage[n["id"]])
    ok   = recv <= cap + 1e-6
    print(f"  {n['id']}: recv={recv:.6f} <= cap={cap:.1f}  {'OK' if ok else 'VIOLATED'}")
    if not ok: recv_ok = False

# Independent objective re-evaluation
reeval_obj = sum(a["contribution"] for a in allocations)
print(f"\nObjective (PuLP):       {pulp.value(prob.objective):.8f}")
print(f"Objective (re-eval):    {reeval_obj:.8f}")
print(f"Agree (< 1e-4):         {abs(pulp.value(prob.objective) - reeval_obj) < 1e-4}")

# Total shipped
total_kg = sum(a["kg_full_precision"] for a in allocations)
total_demand = sum(demand[n["id"]] for n in ngos)
demand_sat   = 100 * min(total_kg, total_demand) / total_demand if total_demand > 0 else 0
supply_total = sum(qty[s["id"]] for s in sources)
supply_util  = 100 * total_kg / supply_total if supply_total > 0 else 0
print(f"\nTotal shipped:          {total_kg:.6f} kg")
print(f"Demand satisfaction:    {demand_sat:.4f}%")
print(f"Supply utilisation:     {supply_util:.4f}%")

# ---------------------------------------------------------------------------
# 7. Save
# ---------------------------------------------------------------------------
timestamp = datetime.datetime.utcnow().strftime("%Y%m%dT%H%M%SZ")
record = {
    "experiment":    "lp_validated",
    "timestamp_utc": timestamp,
    "model_type":    "continuous LP (not integer/binary)",
    "note":          "Feasible space differs from binary QAOA model — results are not directly comparable",
    "instance_sha256": sha256,
    "lp_config": {
        "w_demand": W_DEMAND, "w_urgency": W_URGENCY, "w_cost": W_COST,
        "max_transfer_kg": MAX_TRANSFER_KG, "weather": None,
    },
    "urgency_scores": urgency,
    "n_eligible_pairs": len(eligible),
    "lp_status": pulp.LpStatus[prob.status],
    "lp_wall_sec": lp_wall,
    "objective_pulp": pulp.value(prob.objective),
    "objective_reeval": reeval_obj,
    "total_kg_full_precision": total_kg,
    "demand_satisfaction_pct": demand_sat,
    "supply_utilisation_pct": supply_util,
    "supply_feasible": supply_ok,
    "demand_feasible": recv_ok,
    "allocations_full_precision": allocations,
    "pulp_version": pulp.__version__,
}

out_path = OUT_DIR / f"lp_validated_{timestamp}.json"
out_path.write_text(json.dumps(record, indent=2))
print(f"\nSaved: {out_path}")
print("LP validation complete.")

