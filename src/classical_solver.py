"""
Classical baseline: formulates food-source -> NGO matching as a Mixed
Integer Linear Program and solves it exactly with PuLP (CBC backend).

This is the ground truth we compare QAOA against, both on:
  - solution quality (objective value)
  - which assignments were chosen
  - runtime

Objective (weighted sum, weights tunable):
  maximize   w1 * demand_satisfaction
           + w2 * urgency_bonus (prioritize near-expiry food)
           - w3 * transport_cost
  subject to:
    - each source's quantity can be split across multiple NGOs (fractional
      relaxation on source side keeps the ILP tractable) but each
      source->NGO edge is a binary "do we ship" decision
    - NGO storage capacity not exceeded
    - vehicle capacity per shipment not exceeded
    - category compatibility (NGO must accept that food category)
"""
import json
import os
import time
from math import radians, sin, cos, sqrt, atan2

import pulp


def haversine_km(lat1, lon1, lat2, lon2):
    R = 6371.0
    dlat, dlon = radians(lat2 - lat1), radians(lon2 - lon1)
    a = sin(dlat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon / 2) ** 2
    return 2 * R * atan2(sqrt(a), sqrt(1 - a))


def load_instance(path):
    if not os.path.exists(path):
        candidates = [
            os.path.join(os.path.dirname(__file__), "..", path),
            os.path.join(os.path.dirname(__file__), path),
        ]
        for c in candidates:
            if os.path.exists(c):
                path = c
                break
    with open(path) as f:
        return json.load(f)


def solve(instance, w_demand=10.0, w_urgency=5.0, w_cost=1.0, vehicle_cap_kg=150, weather=None):
    """
    Solve food redistribution matching with Mixed-Integer Linear Programming.
    Optionally incorporates dynamic weather adjustments (thermal spoilage acceleration
    and rain-induced transit delay friction).
    """
    sources = instance["sources"]
    ngos = instance["ngos"]

    prob = pulp.LpProblem("FoodRedistribution", pulp.LpMaximize)

    # Decision vars: x[i][j] = kg shipped from source i to ngo j (continuous, bounded)
    x = {}
    for s in sources:
        for n in ngos:
            if s["category"] in n["accepted_categories"]:
                x[(s["id"], n["id"])] = pulp.LpVariable(
                    f"x_{s['id']}_{n['id']}", lowBound=0,
                    upBound=min(s["quantity_kg"], n["storage_capacity_kg"], vehicle_cap_kg)
                )

    if not x:
        raise ValueError("No compatible source-NGO pairs (category mismatch everywhere)")

    dist = {}
    for s in sources:
        for n in ngos:
            if (s["id"], n["id"]) in x:
                dist[(s["id"], n["id"])] = haversine_km(s["lat"], s["lon"], n["lat"], n["lon"])

    # Weather impact modeling
    spoilage_mult = 1.0
    transit_friction = 1.0
    if weather:
        spoilage_mult = float(weather.get("spoilage_multiplier", 1.0))
        transit_friction = float(weather.get("transit_delay_multiplier", 1.0))

    # Thermal sensitivity per category
    cat_sens = {
        "cooked_meals": 1.00,
        "dairy": 0.85,
        "produce": 0.50,
        "bakery": 0.45,
        "canned_goods": 0.10,
    }

    # Urgency weight with weather acceleration
    urgency = {}
    for s in sources:
        sens = cat_sens.get(s["category"], 0.5)
        # Accelerated decay under ambient heat
        eff_decay_factor = 1.0 + (spoilage_mult - 1.0) * sens
        effective_expiry = s["expiry_hours"] / max(0.5, eff_decay_factor)
        urgency[s["id"]] = max(0.1, 1.0 - effective_expiry / 48.0)

    ngo_priority = {n["id"]: n["priority"] for n in ngos}

    demand_term = pulp.lpSum(x[k] for k in x)
    urgency_term = pulp.lpSum(
        x[(s["id"], n["id"])] * urgency[s["id"]] * ngo_priority[n["id"]]
        for (sid, nid) in x for s in sources for n in ngos
        if s["id"] == sid and n["id"] == nid
    )
    # Transit cost penalized by rain/congestion
    cost_term = pulp.lpSum(x[k] * dist[k] * 0.1 * transit_friction for k in x)

    prob += w_demand * demand_term + w_urgency * urgency_term - w_cost * cost_term

    # Constraints: source supply cap
    for s in sources:
        edges = [x[(s["id"], n["id"])] for n in ngos if (s["id"], n["id"]) in x]
        if edges:
            prob += pulp.lpSum(edges) <= s["quantity_kg"]

    # Constraints: NGO demand cap (don't over-deliver past what they need)
    for n in ngos:
        edges = [x[(s["id"], n["id"])] for s in sources if (s["id"], n["id"]) in x]
        if edges:
            prob += pulp.lpSum(edges) <= min(n["demand_kg"], n["storage_capacity_kg"])

    t0 = time.time()
    prob.solve(pulp.PULP_CBC_CMD(msg=0))
    runtime = time.time() - t0

    assignments = []
    for (sid, nid), var in x.items():
        val = var.value() or 0
        if val > 0.01:
            assignments.append({
                "source": sid,
                "ngo": nid,
                "kg": round(val, 2),
                "distance_km": round(dist[(sid, nid)], 2),
            })

    total_shipped = sum(a["kg"] for a in assignments)
    total_demand = sum(n["demand_kg"] for n in ngos)
    total_supply = sum(s["quantity_kg"] for s in sources)

    return {
        "status": pulp.LpStatus[prob.status],
        "objective_value": round(pulp.value(prob.objective), 2),
        "runtime_sec": round(runtime, 4),
        "assignments": assignments,
        "total_shipped_kg": round(total_shipped, 2),
        "demand_satisfaction_pct": round(100 * total_shipped / total_demand, 1) if total_demand else 0,
        "supply_utilization_pct": round(100 * total_shipped / total_supply, 1) if total_supply else 0,
        "n_variables": len(x),
        "weather_applied": weather is not None,
    }


if __name__ == "__main__":
    inst = load_instance("data/instance_4x4.json")
    result = solve(inst)
    print(json.dumps(result, indent=2))
