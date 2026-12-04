"""
Classical solvers for SproutQ food redistribution.

Includes:
1. solve() / solve_continuous_lp():
   Formulates food-source -> NGO matching as a Continuous Linear Program (LP)
   with fractional kg-splitting, solved via PuLP / COIN-OR CBC backend.
   Enforces source supply, NGO demand, storage capacity, vehicle capacity bounds,
   category compatibility, and food-safety expiry gates.

2. solve_binary_separable_exact():
   Exact solver for the source-separable binary baseline model (Research Baseline).
   Each source is matched to at most one NGO; no recipient capacity constraint.
   Solves in O(N*M) time by selecting the maximum positive reward edge per source.

3. solve_binary_capacity_constrained():
   Exact classical solver for the capacity-constrained atomic binary model.
   Enforces both source exclusivity (at most one NGO per source) AND aggregate
   recipient storage capacity (sum_i q_i * x_ij <= C_j).
   Solved as a binary integer program via PuLP / CBC.
"""
import json
import os
import sys
import time
from math import radians, sin, cos, sqrt, atan2
from typing import Dict, Any, Optional, List

import pulp

# Ensure validator is importable
_src_dir = os.path.dirname(os.path.abspath(__file__))
if _src_dir not in sys.path:
    sys.path.insert(0, _src_dir)

try:
    import validator
except ImportError:
    from . import validator


def haversine_km(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    R = 6371.0
    dlat, dlon = radians(lat2 - lat1), radians(lon2 - lon1)
    a = sin(dlat / 2) ** 2 + cos(radians(lat1)) * cos(radians(lat2)) * sin(dlon / 2) ** 2
    return 2 * R * atan2(sqrt(a), sqrt(1 - a))


def load_instance(path: str) -> Dict[str, Any]:
    if not os.path.exists(path):
        candidates = [
            os.path.join(os.path.dirname(__file__), "..", path),
            os.path.join(os.path.dirname(__file__), path),
        ]
        for c in candidates:
            if os.path.exists(c):
                path = c
                break
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def calculate_edge_weights(
    instance: Dict[str, Any],
    w_demand: float = 10.0,
    w_urgency: float = 5.0,
    w_cost: float = 1.0,
    weather: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Computes shared linear edge weights, distances, and urgency scores.
    """
    sources = instance["sources"]
    ngos = instance["ngos"]

    spoilage_mult = 1.0
    transit_friction = 1.0
    if weather:
        spoilage_mult = float(weather.get("spoilage_multiplier", 1.0))
        transit_friction = float(weather.get("transit_delay_multiplier", 1.0))

    cat_sens = {
        "cooked_meals": 1.00,
        "dairy": 0.85,
        "produce": 0.50,
        "bakery": 0.45,
        "canned_goods": 0.10,
    }

    urgency = {}
    expired_sources = set()
    for s in sources:
        exp_h = s.get("expiry_hours")
        if exp_h is not None and exp_h <= 0:
            expired_sources.add(s["id"])
            urgency[s["id"]] = 0.0
            continue

        sens = cat_sens.get(s["category"], 0.5)
        eff_decay = 1.0 + (spoilage_mult - 1.0) * sens
        effective_expiry = (exp_h if exp_h is not None else 24.0) / max(0.5, eff_decay)
        urgency[s["id"]] = max(0.1, 1.0 - effective_expiry / 48.0)

    dist = {}
    linear_rewards = {}
    compatible_edges = []

    for s in sources:
        if s["id"] in expired_sources:
            continue
        for n in ngos:
            if s["category"] in n.get("accepted_categories", []):
                edge = (s["id"], n["id"])
                compatible_edges.append(edge)
                d = haversine_km(s["lat"], s["lon"], n["lat"], n["lon"])
                dist[edge] = d

                reward = w_demand * (s.get("quantity_kg", 0.0) / 100.0) + w_urgency * urgency[s["id"]] * n.get("priority", 1)
                cost = w_cost * d * 0.1 * transit_friction
                linear_rewards[edge] = reward - cost

    return {
        "compatible_edges": compatible_edges,
        "distances": dist,
        "linear_rewards": linear_rewards,
        "urgency": urgency,
        "expired_sources": expired_sources,
        "spoilage_multiplier": spoilage_mult,
        "transit_friction": transit_friction,
    }


def solve(
    instance: Dict[str, Any],
    w_demand: float = 10.0,
    w_urgency: float = 5.0,
    w_cost: float = 1.0,
    vehicle_cap_kg: float = 150.0,
    weather: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Solve continuous food redistribution matching via Linear Programming (PuLP / CBC).
    Allows fractional kg allocation. Enforces supply, demand, capacity, vehicle cap,
    and food safety expiry gates.
    """
    t0 = time.time()
    sources = instance.get("sources", [])
    ngos = instance.get("ngos", [])

    weights_info = calculate_edge_weights(instance, w_demand, w_urgency, w_cost, weather)
    compatible_edges = weights_info["compatible_edges"]
    dist = weights_info["distances"]
    urgency = weights_info["urgency"]
    transit_friction = weights_info["transit_friction"]
    expired_sources = weights_info["expired_sources"]

    # Filter sources to unexpired ones
    active_sources = [s for s in sources if s["id"] not in expired_sources]

    if not compatible_edges:
        runtime = time.time() - t0
        empty_res = {
            "status": "Infeasible",
            "objective_value": 0.0,
            "runtime_sec": round(runtime, 4),
            "assignments": [],
            "total_shipped_kg": 0.0,
            "demand_satisfaction_pct": 0.0,
            "supply_utilization_pct": 0.0,
            "n_variables": 0,
            "weather_applied": weather is not None,
            "model_type": "continuous",
            "validation": {
                "is_valid": False,
                "feasibility_status": "INFEASIBLE",
                "violations": ["No compatible unexpired source-NGO pairs available."],
                "warnings": [f"{len(expired_sources)} expired sources excluded."] if expired_sources else [],
            },
        }
        return empty_res

    prob = pulp.LpProblem("FoodRedistribution_ContinuousLP", pulp.LpMaximize)

    # Decision variables: x[i, j] = kg transferred (continuous)
    x = {}
    sources_map = {s["id"]: s for s in active_sources}
    ngos_map = {n["id"]: n for n in ngos}

    for (sid, nid) in compatible_edges:
        s = sources_map[sid]
        n = ngos_map[nid]
        upper_bound = min(
            float(s.get("quantity_kg", 0.0)),
            float(n.get("storage_capacity_kg", float("inf"))),
            float(n.get("demand_kg", float("inf"))),
            float(vehicle_cap_kg),
        )
        x[(sid, nid)] = pulp.LpVariable(f"x_{sid}_{nid}", lowBound=0.0, upBound=upper_bound)

    # Objective function
    demand_term = pulp.lpSum(x[k] for k in x)
    urgency_term = pulp.lpSum(
        x[(sid, nid)] * urgency[sid] * ngos_map[nid].get("priority", 1)
        for (sid, nid) in x
    )
    cost_term = pulp.lpSum(x[k] * dist[k] * 0.1 * transit_friction for k in x)

    prob += w_demand * demand_term + w_urgency * urgency_term - w_cost * cost_term

    # Constraint 1: Source supply limit
    for s in active_sources:
        edges = [x[(s["id"], n["id"])] for n in ngos if (s["id"], n["id"]) in x]
        if edges:
            prob += pulp.lpSum(edges) <= float(s.get("quantity_kg", 0.0))

    # Constraint 2: NGO demand / storage limit
    for n in ngos:
        edges = [x[(s["id"], n["id"])] for s in active_sources if (s["id"], n["id"]) in x]
        if edges:
            limit = min(float(n.get("demand_kg", 0.0)), float(n.get("storage_capacity_kg", 0.0)))
            prob += pulp.lpSum(edges) <= limit

    prob.solve(pulp.PULP_CBC_CMD(msg=0))
    runtime = time.time() - t0

    status_str = pulp.LpStatus[prob.status]

    raw_assignments = []
    assignments = []
    for (sid, nid), var in x.items():
        val = var.value() or 0.0
        if val > 1e-4:
            raw_assignments.append({
                "source": sid,
                "ngo": nid,
                "kg": float(val),
                "distance_km": float(dist[(sid, nid)]),
            })
            assignments.append({
                "source": sid,
                "ngo": nid,
                "kg": round(val, 4),
                "distance_km": round(dist[(sid, nid)], 2),
            })

    total_shipped = sum(a["kg"] for a in assignments)
    total_demand = sum(n.get("demand_kg", 0.0) for n in ngos)
    total_supply = sum(s.get("quantity_kg", 0.0) for s in sources)

    # Validate raw unrounded allocation using independent validator
    val_report = validator.validate_allocation(
        instance=instance,
        allocation=raw_assignments,
        model_type="continuous",
        vehicle_cap_kg=vehicle_cap_kg,
    )
    if expired_sources:
        val_report["warnings"].append(
            f"{len(expired_sources)} expired source donations ({list(expired_sources)}) were safely excluded from distribution."
        )

    obj_val = pulp.value(prob.objective) if prob.status == pulp.constants.LpStatusOptimal else 0.0

    return {
        "status": status_str,
        "objective_value": round(float(obj_val), 4) if obj_val is not None else 0.0,
        "runtime_sec": round(runtime, 4),
        "assignments": assignments,
        "total_shipped_kg": round(total_shipped, 4),
        "demand_satisfaction_pct": round(100.0 * total_shipped / total_demand, 2) if total_demand else 0.0,
        "supply_utilization_pct": round(100.0 * total_shipped / total_supply, 2) if total_supply else 0.0,
        "n_variables": len(x),
        "weather_applied": weather is not None,
        "model_type": "continuous",
        "validation": val_report,
    }


def solve_binary_separable_exact(
    instance: Dict[str, Any],
    w_demand: float = 10.0,
    w_urgency: float = 5.0,
    w_cost: float = 1.0,
    weather: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Exact classical solver for the original source-separable binary baseline model (Research Baseline).
    Each source is assigned to AT MOST ONE NGO. No recipient capacity constraints are enforced.
    Solves in O(N*M) time by selecting for each source i the NGO j with the highest positive linear reward.
    """
    t0 = time.time()
    weights_info = calculate_edge_weights(instance, w_demand, w_urgency, w_cost, weather)
    compatible_edges = weights_info["compatible_edges"]
    linear_rewards = weights_info["linear_rewards"]
    dist = weights_info["distances"]
    expired_sources = weights_info["expired_sources"]

    sources = [s for s in instance.get("sources", []) if s["id"] not in expired_sources]
    ngos = instance.get("ngos", [])

    # Group compatible edges by source
    edges_by_source = {}
    for (sid, nid) in compatible_edges:
        if sid not in edges_by_source:
            edges_by_source[sid] = []
        edges_by_source[sid].append(nid)

    raw_assignments = []
    assignments = []
    assignment_dict = {}
    total_obj = 0.0

    for s in sources:
        sid = s["id"]
        candidates = edges_by_source.get(sid, [])
        best_nid = None
        best_reward = -float("inf")

        for nid in candidates:
            r = linear_rewards[(sid, nid)]
            if r > best_reward:
                best_reward = r
                best_nid = nid

        # Only assign if reward > 0 (otherwise leaving unassigned yields 0 >= negative reward)
        if best_nid is not None and best_reward > 0.0:
            raw_qty = float(s.get("quantity_kg", 0.0))
            raw_assignments.append({
                "source": sid,
                "ngo": best_nid,
                "kg": raw_qty,
                "distance_km": float(dist[(sid, best_nid)]),
                "reward": float(best_reward),
                "indicator": 1.0,
            })
            assignments.append({
                "source": sid,
                "ngo": best_nid,
                "kg": round(raw_qty, 4),
                "distance_km": round(dist[(sid, best_nid)], 2),
                "reward": round(best_reward, 4),
            })
            assignment_dict[f"x_{sid}_{best_nid}"] = 1
            total_obj += best_reward
        else:
            # Source remains unassigned
            pass

    runtime = time.time() - t0

    # Validate raw unrounded allocation
    val_report = validator.validate_allocation(
        instance=instance,
        allocation=raw_assignments,
        model_type="binary_baseline",
    )
    if expired_sources:
        val_report["warnings"].append(
            f"{len(expired_sources)} expired source donations ({list(expired_sources)}) were safely excluded."
        )

    return {
        "status": "Optimal",
        "objective_value": round(float(total_obj), 4),
        "runtime_sec": round(runtime, 6),
        "assignments": assignments,
        "assignment_dict": assignment_dict,
        "n_variables": len(compatible_edges),
        "total_shipped_kg": sum(a["kg"] for a in assignments),
        "model_type": "binary_baseline",
        "is_separable": True,
        "weather_applied": weather is not None,
        "validation": val_report,
    }


def solve_binary_capacity_constrained(
    instance: Dict[str, Any],
    w_demand: float = 10.0,
    w_urgency: float = 5.0,
    w_cost: float = 1.0,
    weather: Optional[Dict[str, Any]] = None,
) -> Dict[str, Any]:
    """
    Exact classical solver for the capacity-constrained atomic binary allocation model.
    Enforces:
    1. Source exclusivity: sum_j x_ij <= 1 for all i
    2. Recipient aggregate storage capacity: sum_i q_i * x_ij <= C_j for all j
    Solved as an Integer Linear Program with binary decision variables using PuLP / CBC.
    """
    t0 = time.time()
    weights_info = calculate_edge_weights(instance, w_demand, w_urgency, w_cost, weather)
    compatible_edges = weights_info["compatible_edges"]
    linear_rewards = weights_info["linear_rewards"]
    dist = weights_info["distances"]
    expired_sources = weights_info["expired_sources"]

    sources = [s for s in instance.get("sources", []) if s["id"] not in expired_sources]
    ngos = instance.get("ngos", [])

    sources_map = {s["id"]: s for s in sources}
    ngos_map = {n["id"]: n for n in ngos}

    if not compatible_edges:
        runtime = time.time() - t0
        return {
            "status": "Infeasible",
            "objective_value": 0.0,
            "runtime_sec": round(runtime, 4),
            "assignments": [],
            "n_variables": 0,
            "model_type": "binary_capacity",
            "validation": {
                "is_valid": False,
                "feasibility_status": "INFEASIBLE",
                "violations": ["No compatible unexpired source-NGO pairs available."],
            },
        }

    prob = pulp.LpProblem("CapacityConstrained_BinaryAllocation", pulp.LpMaximize)

    # Binary decision variables x_ij in {0, 1}
    x = {}
    for (sid, nid) in compatible_edges:
        x[(sid, nid)] = pulp.LpVariable(f"x_{sid}_{nid}", cat=pulp.LpBinary)

    # Objective: maximize sum of linear rewards
    prob += pulp.lpSum(linear_rewards[edge] * x[edge] for edge in compatible_edges)

    # Constraint 1: Source exclusivity (each source to at most one NGO)
    for s in sources:
        edges = [x[(s["id"], n["id"])] for n in ngos if (s["id"], n["id"]) in x]
        if edges:
            prob += pulp.lpSum(edges) <= 1, f"Exclusivity_{s['id']}"

    # Constraint 2: Recipient capacity (sum_i q_i * x_ij <= C_j)
    for n in ngos:
        nid = n["id"]
        cap = float(n.get("storage_capacity_kg", float("inf")))
        edges = [x[(s["id"], nid)] for s in sources if (s["id"], nid) in x]
        if edges:
            prob += (
                pulp.lpSum(float(sources_map[s["id"]].get("quantity_kg", 0.0)) * x[(s["id"], nid)] for s in sources if (s["id"], nid) in x) <= cap,
                f"Capacity_{nid}",
            )

    prob.solve(pulp.PULP_CBC_CMD(msg=0))
    runtime = time.time() - t0

    status_str = pulp.LpStatus[prob.status]

    raw_assignments = []
    assignments = []
    assignment_dict = {}
    for (sid, nid), var in x.items():
        val = var.value() or 0.0
        if val > 0.5:
            qty = float(sources_map[sid].get("quantity_kg", 0.0))
            raw_assignments.append({
                "source": sid,
                "ngo": nid,
                "kg": qty,
                "distance_km": float(dist[(sid, nid)]),
                "reward": float(linear_rewards[(sid, nid)]),
                "indicator": float(val),
            })
            assignments.append({
                "source": sid,
                "ngo": nid,
                "kg": round(qty, 4),
                "distance_km": round(dist[(sid, nid)], 2),
                "reward": round(linear_rewards[(sid, nid)], 4),
            })
            assignment_dict[f"x_{sid}_{nid}"] = 1

    obj_val = pulp.value(prob.objective) if prob.status == pulp.constants.LpStatusOptimal else 0.0

    val_report = validator.validate_allocation(
        instance=instance,
        allocation=raw_assignments,
        model_type="binary_capacity",
    )
    if expired_sources:
        val_report["warnings"].append(
            f"{len(expired_sources)} expired source donations ({list(expired_sources)}) were safely excluded."
        )

    return {
        "status": status_str,
        "objective_value": round(float(obj_val), 4) if obj_val is not None else 0.0,
        "runtime_sec": round(runtime, 4),
        "assignments": assignments,
        "assignment_dict": assignment_dict,
        "n_variables": len(x),
        "total_shipped_kg": sum(a["kg"] for a in assignments),
        "model_type": "binary_capacity",
        "is_separable": False,
        "weather_applied": weather is not None,
        "validation": val_report,
    }


if __name__ == "__main__":
    inst = load_instance("data/instance_4x4.json")
    print("--- 1. CONTINUOUS LP ---")
    res_cont = solve(inst)
    print(f"Status: {res_cont['status']}, Obj: {res_cont['objective_value']}, Feasible: {res_cont['validation']['is_valid']}")

    print("\n--- 2. BINARY BASELINE (SEPARABLE) ---")
    res_base = solve_binary_separable_exact(inst)
    print(f"Status: {res_base['status']}, Obj: {res_base['objective_value']}, Feasible: {res_base['validation']['is_valid']}")

    print("\n--- 3. BINARY CAPACITY-CONSTRAINED ---")
    res_cap = solve_binary_capacity_constrained(inst)
    print(f"Status: {res_cap['status']}, Obj: {res_cap['objective_value']}, Feasible: {res_cap['validation']['is_valid']}")
