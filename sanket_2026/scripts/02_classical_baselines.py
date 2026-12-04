"""
02_classical_baselines.py — SproutQ SANKET 2026
================================================
Run all classical solver baselines and pure-Python greedy heuristics across all
canonical, semi-synthetic (Pune / Delaware), and synthetic scenarios.
Results are saved to: sanket_2026/results/02_classical_baselines.json

Weather multiplier rationale
----------------------------
Scenario weather multipliers are NOT hardcoded globally. Instead, for every
scenario containing a ``weather`` block (and for canonical/synthetic reference
weather evaluations), this script calls
``src/weather_service.py::calculate_weather_impact(temp_c, humidity_pct, rainfall_mm)``
using the exact meteorological fields stored in the scenario JSON (or verified
Open-Meteo Pune reference records):

* Heatwave NWP forecast  (2026-05-12T13:00 IST: T=41.2 °C, RH=13 %, P=0.0 mm/h)
  -> calculate_weather_impact() computes spoilage_multiplier=2.29,
     transit_delay_multiplier=1.0 (extreme heat, dry roads).
* Monsoon NWP forecast   (2025-07-21T11:00 IST: T=28.0 °C, RH=72 %, P=0.0 mm/h)
  -> calculate_weather_impact() computes spoilage_multiplier=1.37,
     transit_delay_multiplier=1.0 (NWP missed the 14.5 mm/h rain).
* Monsoon ERA5 oracle    (2025-07-21T11:00 IST: T=25.1 °C, RH=86 %, P=14.5 mm/h)
  -> calculate_weather_impact() computes spoilage_multiplier=1.24,
     transit_delay_multiplier=1.26 (heavy realized rain, unavailable at
     decision time — explicitly tagged ``is_oracle: true``).

Fixed-urgency & urgency-only ablation
--------------------------------------
* ``lp_no_urgency``: ``solve(..., w_urgency=0.0)`` under nominal weather (1.0, 1.0).
* ``lp_fixed_urgency_nominal``: ``solve(..., w_urgency=5.0)`` under nominal
  weather (1.0, 1.0) — static shelf-life urgency baseline.
* ``lp_weather_urgency_only``: ``solve(..., w_urgency=5.0)`` with scenario
  ``spoilage_multiplier`` and ``transit_delay_multiplier=1.0`` FIXED, isolating
  the biological urgency effect from road transit friction.
* ``lp_weather_full``: ``solve(..., w_urgency=5.0)`` with both scenario
  ``spoilage_multiplier`` and ``transit_delay_multiplier``.

Greedy heuristics (pure Python, no external solver)
---------------------------------------------------
Both iterate unexpired sources sorted by ``expiry_hours`` ascending (most
urgent first) and assign greedily up to ``min(rem_source, rem_ngo_cap,
vehicle_cap_kg=150.0)`` across compatible NGOs with remaining capacity > 0:

* ``greedy_nearest_recipient`` — orders compatible NGOs by Haversine distance
  ascending (nearest first).
* ``greedy_expiry_priority`` — orders compatible NGOs by highest priority first
  (``priority=3`` > ``priority=2`` > ``priority=1``, consistent with
  ``src/classical_solver.py``), breaking ties by nearest Haversine distance.
"""

import json
import os
import sys
import time
from datetime import datetime, timezone
from typing import Any, Callable, Dict, List, Optional, Tuple

# ---------------------------------------------------------------------------
# Path setup — allow importing src/classical_solver, weather_service, validator
# ---------------------------------------------------------------------------
_REPO_ROOT = r"C:\Users\Omkar\Desktop\Hack4Hummanity"
_SRC_DIR = os.path.join(_REPO_ROOT, "src")
for _p in (_REPO_ROOT, _SRC_DIR):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from classical_solver import (  # noqa: E402
    calculate_edge_weights,
    haversine_km,
    solve,
    solve_binary_capacity_constrained,
    solve_binary_separable_exact,
)
from validator import validate_allocation  # noqa: E402
from weather_service import calculate_weather_impact  # noqa: E402

# ---------------------------------------------------------------------------
# Paths & constants
# ---------------------------------------------------------------------------
_DATA_DIR = os.path.join(_REPO_ROOT, "data")
_SCENARIO_DIR = os.path.join(_REPO_ROOT, "sanket_2026", "data", "scenarios")
_RESULTS_DIR = os.path.join(_REPO_ROOT, "sanket_2026", "results")
os.makedirs(_RESULTS_DIR, exist_ok=True)

HIGH_PERISHABLE_CATEGORIES = {"cooked_meals", "dairy"}
ALL_PERISHABLE_CATEGORIES = {"cooked_meals", "dairy", "produce", "bakery"}
DEFAULT_VEHICLE_CAP_KG = 150.0
W_DEMAND = 10.0
W_URGENCY = 5.0
W_COST = 1.0

# Verified Pune meteorological reference conditions (Open-Meteo prevruns, 01g_audit_stats)
REFERENCE_WEATHER_CONDITIONS = [
    {
        "tag": "heatwave_forecast",
        "temp_c": 41.2,
        "humidity_pct": 13.0,
        "rainfall_mm": 0.0,
        "is_oracle": False,
        "source_note": "2026-05-12T13:00 IST previous_day1 NWP forecast",
    },
    {
        "tag": "monsoon_forecast",
        "temp_c": 28.0,
        "humidity_pct": 72.0,
        "rainfall_mm": 0.0,
        "is_oracle": False,
        "source_note": "2025-07-21T11:00 IST previous_day1 NWP forecast (missed 14.5 mm/h rain)",
    },
    {
        "tag": "monsoon_oracle",
        "temp_c": 25.1,
        "humidity_pct": 86.0,
        "rainfall_mm": 14.5,
        "is_oracle": True,
        "source_note": "2025-07-21T11:00 IST ERA5 realized weather — ORACLE",
    },
]


# ---------------------------------------------------------------------------
# Instance discovery
# ---------------------------------------------------------------------------

def _discover_instances() -> List[Tuple[str, str, Dict[str, Any]]]:
    """
    Discover canonical data instances and frozen scenarios.
    Excludes SCENARIOS_MANIFEST.json and any JSON missing 'sources'/'ngos'.
    """
    discovered: List[Tuple[str, str, Dict[str, Any]]] = []

    # 1. Canonical instances in data/
    for fname in ("instance_4x4.json", "instance_bottleneck.json"):
        p = os.path.join(_DATA_DIR, fname)
        if os.path.exists(p):
            with open(p, "r", encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, dict) and "sources" in data and "ngos" in data:
                discovered.append((os.path.splitext(fname)[0], p, data))
            else:
                print(f"[WARN] Skipping malformed canonical file: {p}")
        else:
            print(f"[WARN] Expected canonical instance not found: {p}")

    # 2. Frozen scenarios in sanket_2026/data/scenarios/
    if os.path.isdir(_SCENARIO_DIR):
        for fname in sorted(os.listdir(_SCENARIO_DIR)):
            if not fname.endswith(".json") or fname == "SCENARIOS_MANIFEST.json":
                continue
            p = os.path.join(_SCENARIO_DIR, fname)
            with open(p, "r", encoding="utf-8") as f:
                data = json.load(f)
            if not (isinstance(data, dict) and "sources" in data and "ngos" in data):
                print(f"[WARN] Skipping non-instance JSON: {p}")
                continue
            discovered.append((os.path.splitext(fname)[0], p, data))
    else:
        print(f"[INFO] Scenario dir not found ({_SCENARIO_DIR}); using canonical instances only.")

    return discovered


# ---------------------------------------------------------------------------
# Weather & objective evaluation helpers
# ---------------------------------------------------------------------------

def _weather_params_from_scenario(w: Dict[str, Any]) -> Dict[str, Any]:
    """Compute exact spoilage & transit multipliers from scenario weather dict."""
    temp_c = float(w["temperature_2m_C"])
    humidity_pct = float(w["relative_humidity_2m_pct"])
    rainfall_mm = float(w["precipitation_mmh"])
    impact = calculate_weather_impact(
        temp_c=temp_c,
        humidity_pct=humidity_pct,
        rainfall_mm=rainfall_mm,
    )
    w_type = str(w.get("type", ""))
    is_oracle = "ERA5_reanalysis" in w_type
    return {
        "spoilage_multiplier": float(impact["spoilage_multiplier"]),
        "transit_delay_multiplier": float(impact["transit_delay_multiplier"]),
        "temp_c": temp_c,
        "humidity_pct": humidity_pct,
        "rainfall_mm": rainfall_mm,
        "weather_type": w_type,
        "is_oracle": is_oracle,
        "risk_level": impact["risk_level"],
    }


def _weather_params_from_ref(ref: Dict[str, Any]) -> Dict[str, Any]:
    impact = calculate_weather_impact(
        temp_c=float(ref["temp_c"]),
        humidity_pct=float(ref["humidity_pct"]),
        rainfall_mm=float(ref["rainfall_mm"]),
    )
    return {
        "spoilage_multiplier": float(impact["spoilage_multiplier"]),
        "transit_delay_multiplier": float(impact["transit_delay_multiplier"]),
        "temp_c": float(ref["temp_c"]),
        "humidity_pct": float(ref["humidity_pct"]),
        "rainfall_mm": float(ref["rainfall_mm"]),
        "weather_type": "ERA5_reanalysis" if ref["is_oracle"] else "NWP_forecast_previous_day1",
        "is_oracle": bool(ref["is_oracle"]),
        "risk_level": impact["risk_level"],
    }


def _evaluate_lp_objective(
    instance: Dict[str, Any],
    assignments: List[Dict[str, Any]],
    weather: Optional[Dict[str, Any]],
    w_demand: float = W_DEMAND,
    w_urgency: float = W_URGENCY,
    w_cost: float = W_COST,
) -> float:
    """
    Evaluate the exact continuous-LP objective function from src/classical_solver.py
    on any allocation list under a specified weather state.
    """
    ew = calculate_edge_weights(
        instance,
        w_demand=w_demand,
        w_urgency=w_urgency,
        w_cost=w_cost,
        weather=weather,
    )
    urgency = ew["urgency"]
    transit = ew["transit_friction"]
    sources_map = {s["id"]: s for s in instance.get("sources", [])}
    ngos_map = {n["id"]: n for n in instance.get("ngos", [])}

    obj = 0.0
    for a in assignments:
        sid = a.get("source") or a.get("source_id")
        nid = a.get("ngo") or a.get("ngo_id")
        kg = float(a.get("kg", 0.0))
        if sid not in sources_map or nid not in ngos_map or kg <= 0.0:
            continue
        s = sources_map[sid]
        n = ngos_map[nid]
        d = haversine_km(s["lat"], s["lon"], n["lat"], n["lon"])
        u = urgency.get(sid, 0.0)
        prio = n.get("priority", 1)
        obj += kg * (w_demand + w_urgency * u * prio - w_cost * d * 0.1 * transit)
    return round(obj, 4)


# ---------------------------------------------------------------------------
# Metrics helper (consistent across ALL LP, Binary, and Greedy baselines)
# ---------------------------------------------------------------------------

def _compute_metrics(
    instance: Dict[str, Any],
    raw_result: Dict[str, Any],
    policy_weather: Optional[Dict[str, Any]],
) -> Dict[str, Any]:
    """
    Compute standardized metrics across ALL solvers and greedy heuristics.
    - demand_satisfaction_pct uses capped NGO deliveries: sum_j min(D_j, recv_j) / sum_j D_j * 100
    - ngo_overload_kg = sum_j max(0.0, recv_j - C_j)
    - urgency_weighted_mass_PROXY uses calculate_edge_weights(..., weather=policy_weather)["urgency"]
    - Both high_perishable_kg_allocated and all_perishable_kg_allocated are reported
    """
    sources = instance.get("sources", [])
    ngos = instance.get("ngos", [])
    sources_map = {s["id"]: s for s in sources}
    ngos_map = {n["id"]: n for n in ngos}
    assignments = raw_result.get("assignments", [])

    # Compute urgency weights using classical_solver.calculate_edge_weights
    ew = calculate_edge_weights(instance, weather=policy_weather)
    urgency_map = ew["urgency"]

    ngo_received: Dict[str, float] = {}
    high_perishable_kg = 0.0
    all_perishable_kg = 0.0
    urgency_weighted = 0.0
    dist_weighted = 0.0
    total_shipped = 0.0

    for a in assignments:
        sid = a.get("source") or a.get("source_id")
        nid = a.get("ngo") or a.get("ngo_id")
        kg = float(a.get("kg", 0.0))
        if kg <= 0.0:
            continue

        total_shipped += kg
        if nid:
            ngo_received[nid] = ngo_received.get(nid, 0.0) + kg

        s_data = sources_map.get(sid, {})
        n_data = ngos_map.get(nid, {})
        cat = s_data.get("category", "")

        if cat in HIGH_PERISHABLE_CATEGORIES:
            high_perishable_kg += kg
        if cat in ALL_PERISHABLE_CATEGORIES:
            all_perishable_kg += kg

        u_score = float(urgency_map.get(sid, 0.0))
        urgency_weighted += u_score * kg

        if sid in sources_map and nid in ngos_map:
            d_km = haversine_km(
                float(s_data["lat"]),
                float(s_data["lon"]),
                float(n_data["lat"]),
                float(n_data["lon"]),
            )
        else:
            d_km = float(a.get("distance_km", 0.0))
        dist_weighted += d_km * kg

    total_supply = sum(float(s.get("quantity_kg", 0.0)) for s in sources)
    total_demand = sum(float(n.get("demand_kg", 0.0)) for n in ngos)

    capped_satisfied = sum(
        min(float(n.get("demand_kg", 0.0)), ngo_received.get(n["id"], 0.0))
        for n in ngos
    )
    demand_satisfaction_pct = (
        round(100.0 * capped_satisfied / total_demand, 2) if total_demand > 0 else 0.0
    )
    supply_utilization_pct = (
        round(100.0 * total_shipped / total_supply, 2) if total_supply > 0 else 0.0
    )
    ngo_overload_kg = sum(
        max(0.0, ngo_received.get(n["id"], 0.0) - float(n.get("storage_capacity_kg", float("inf"))))
        for n in ngos
    )

    val = raw_result.get("validation", {})
    violations = val.get("violations", [])
    warnings = val.get("warnings", [])
    constraint_violations = len(violations) if isinstance(violations, list) else int(bool(violations))
    validation_warnings_count = len(warnings) if isinstance(warnings, list) else 0

    return {
        "total_shipped_kg": round(total_shipped, 4),
        "demand_satisfaction_pct": demand_satisfaction_pct,
        "supply_utilization_pct": supply_utilization_pct,
        "ngo_overload_kg": round(ngo_overload_kg, 4),
        "high_perishable_kg_allocated": round(high_perishable_kg, 4),
        "all_perishable_kg_allocated": round(all_perishable_kg, 4),
        "urgency_weighted_mass_PROXY": round(urgency_weighted, 4),
        "distance_weighted_allocation_km_kg": round(dist_weighted, 4),
        "unallocated_supply_kg": round(max(0.0, total_supply - total_shipped), 4),
        "constraint_violations": constraint_violations,
        "validation_warnings_count": validation_warnings_count,
        "assignments_count": len(assignments),
        "validation_is_valid": bool(val.get("is_valid", False)),
    }


# ---------------------------------------------------------------------------
# Pure-Python greedy baselines
# ---------------------------------------------------------------------------

def _greedy_solve(
    instance: Dict[str, Any],
    candidate_sorter: Callable[[Dict[str, Any], List[Dict[str, Any]]], List[Dict[str, Any]]],
    baseline_name: str,
    vehicle_cap_kg: float = DEFAULT_VEHICLE_CAP_KG,
) -> Dict[str, Any]:
    """
    Pure-Python greedy baseline allocator.
    Iterates unexpired sources sorted by expiry_hours ascending (most urgent
    first), and allocates greedily across compatible NGOs ordered by
    `candidate_sorter`, respecting NGO min(demand, storage_capacity) and
    vehicle_cap_kg=150.0. Validated independently via validator.validate_allocation().
    """
    t0 = time.perf_counter()

    sources = sorted(
        [
            s
            for s in instance.get("sources", [])
            if s.get("expiry_hours") is None or float(s.get("expiry_hours", 0.0)) > 0.0
        ],
        key=lambda s: (float(s.get("expiry_hours", float("inf"))), s["id"]),
    )
    ngos = instance.get("ngos", [])

    remaining_ngo_cap = {
        n["id"]: min(
            float(n.get("demand_kg", 0.0)),
            float(n.get("storage_capacity_kg", float("inf"))),
        )
        for n in ngos
    }

    raw_assignments: List[Dict[str, Any]] = []
    assignments: List[Dict[str, Any]] = []

    for s in sources:
        sid = s["id"]
        cat = s.get("category")
        rem_src = float(s.get("quantity_kg", 0.0))
        if rem_src <= 1e-6:
            continue

        candidates = [
            n
            for n in ngos
            if cat in n.get("accepted_categories", []) and remaining_ngo_cap[n["id"]] > 1e-6
        ]
        if not candidates:
            continue

        ordered = candidate_sorter(s, candidates)
        for chosen in ordered:
            if rem_src <= 1e-6:
                break
            nid = chosen["id"]
            cap_left = remaining_ngo_cap[nid]
            if cap_left <= 1e-6:
                continue
            alloc = min(rem_src, cap_left, vehicle_cap_kg)
            if alloc <= 1e-6:
                continue

            remaining_ngo_cap[nid] -= alloc
            rem_src -= alloc
            dist_km = haversine_km(s["lat"], s["lon"], chosen["lat"], chosen["lon"])

            raw_assignments.append({
                "source": sid,
                "ngo": nid,
                "kg": float(alloc),
                "distance_km": float(dist_km),
            })
            assignments.append({
                "source": sid,
                "ngo": nid,
                "kg": round(alloc, 4),
                "distance_km": round(dist_km, 2),
            })

    t1 = time.perf_counter()

    val_report = validate_allocation(
        instance=instance,
        allocation=raw_assignments,
        model_type="continuous",
        vehicle_cap_kg=vehicle_cap_kg,
    )
    nominal_obj = _evaluate_lp_objective(instance, raw_assignments, weather=None)

    return {
        "status": "Greedy",
        "objective_value": nominal_obj,
        "runtime_sec": round(t1 - t0, 6),
        "assignments": assignments,
        "raw_assignments": raw_assignments,
        "total_shipped_kg": round(sum(a["kg"] for a in assignments), 4),
        "weather_applied": False,
        "model_type": baseline_name,
        "validation": val_report,
    }


def greedy_nearest_recipient(instance: Dict[str, Any]) -> Dict[str, Any]:
    def sorter(s: Dict[str, Any], candidates: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        return sorted(
            candidates,
            key=lambda n: (haversine_km(s["lat"], s["lon"], n["lat"], n["lon"]), n["id"]),
        )
    return _greedy_solve(instance, sorter, "greedy_nearest_recipient")


def greedy_expiry_priority(instance: Dict[str, Any]) -> Dict[str, Any]:
    def sorter(s: Dict[str, Any], candidates: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
        # Highest priority integer first (3 > 2 > 1 in src/classical_solver.py),
        # ties broken by nearest Haversine distance
        return sorted(
            candidates,
            key=lambda n: (-int(n.get("priority", 1)), haversine_km(s["lat"], s["lon"], n["lat"], n["lon"]), n["id"]),
        )
    return _greedy_solve(instance, sorter, "greedy_expiry_priority")


# ---------------------------------------------------------------------------
# Baseline suite construction per instance
# ---------------------------------------------------------------------------

def _build_baseline_specs(inst_name: str, instance: Dict[str, Any]) -> List[Dict[str, Any]]:
    """
    Build the exact list of baseline specs to run on `instance`:
    - Scenarios WITH `weather`: run nominal + scenario urgency-only + scenario full + binary + greedy.
    - Canonical instances (`instance_4x4`, `instance_bottleneck`): run nominal + 3 Pune ref conditions.
    - Weather-null synthetic scenarios (`synth_*`): run nominal + Pune extreme heatwave (41.2°C).
    """
    specs: List[Dict[str, Any]] = [
        {
            "baseline": "lp_no_urgency",
            "fn": lambda inst: solve(inst, w_demand=W_DEMAND, w_urgency=0.0, w_cost=W_COST, weather=None),
            "weather_params": None,
            "is_oracle": False,
            "weather_condition": "nominal",
        },
        {
            "baseline": "lp_fixed_urgency_nominal",
            "fn": lambda inst: solve(inst, w_demand=W_DEMAND, w_urgency=W_URGENCY, w_cost=W_COST, weather=None),
            "weather_params": None,
            "is_oracle": False,
            "weather_condition": "nominal",
        },
    ]

    w_raw = instance.get("weather")
    if w_raw is not None:
        wp = _weather_params_from_scenario(w_raw)
        spoil = wp["spoilage_multiplier"]
        trans = wp["transit_delay_multiplier"]
        is_oracle = wp["is_oracle"]
        w_urg_only = {"spoilage_multiplier": spoil, "transit_delay_multiplier": 1.0}
        w_full = {"spoilage_multiplier": spoil, "transit_delay_multiplier": trans}

        specs.extend([
            {
                "baseline": "lp_weather_urgency_only",
                "fn": lambda inst, w=w_urg_only: solve(inst, w_demand=W_DEMAND, w_urgency=W_URGENCY, w_cost=W_COST, weather=w),
                "weather_params": w_urg_only,
                "is_oracle": is_oracle,
                "weather_condition": "scenario_weather_urgency_only",
            },
            {
                "baseline": "lp_weather_full",
                "fn": lambda inst, w=w_full: solve(inst, w_demand=W_DEMAND, w_urgency=W_URGENCY, w_cost=W_COST, weather=w),
                "weather_params": w_full,
                "is_oracle": is_oracle,
                "weather_condition": "scenario_weather_full",
            },
            {
                "baseline": "binary_separable_nominal",
                "fn": lambda inst: solve_binary_separable_exact(inst, w_demand=W_DEMAND, w_urgency=W_URGENCY, w_cost=W_COST, weather=None),
                "weather_params": None,
                "is_oracle": False,
                "weather_condition": "nominal",
            },
            {
                "baseline": "binary_separable_weather",
                "fn": lambda inst, w=w_full: solve_binary_separable_exact(inst, w_demand=W_DEMAND, w_urgency=W_URGENCY, w_cost=W_COST, weather=w),
                "weather_params": w_full,
                "is_oracle": is_oracle,
                "weather_condition": "scenario_weather_full",
            },
            {
                "baseline": "binary_capacity_constrained_nominal",
                "fn": lambda inst: solve_binary_capacity_constrained(inst, w_demand=W_DEMAND, w_urgency=W_URGENCY, w_cost=W_COST, weather=None),
                "weather_params": None,
                "is_oracle": False,
                "weather_condition": "nominal",
            },
            {
                "baseline": "binary_capacity_constrained_weather",
                "fn": lambda inst, w=w_full: solve_binary_capacity_constrained(inst, w_demand=W_DEMAND, w_urgency=W_URGENCY, w_cost=W_COST, weather=w),
                "weather_params": w_full,
                "is_oracle": is_oracle,
                "weather_condition": "scenario_weather_full",
            },
        ])
    else:
        # Weather-null instance: add nominal binary baselines first
        specs.extend([
            {
                "baseline": "binary_separable_nominal",
                "fn": lambda inst: solve_binary_separable_exact(inst, w_demand=W_DEMAND, w_urgency=W_URGENCY, w_cost=W_COST, weather=None),
                "weather_params": None,
                "is_oracle": False,
                "weather_condition": "nominal",
            },
            {
                "baseline": "binary_capacity_constrained_nominal",
                "fn": lambda inst: solve_binary_capacity_constrained(inst, w_demand=W_DEMAND, w_urgency=W_URGENCY, w_cost=W_COST, weather=None),
                "weather_params": None,
                "is_oracle": False,
                "weather_condition": "nominal",
            },
        ])

        # Choose reference weather conditions:
        # Canonical instances -> heatwave_forecast, monsoon_forecast, monsoon_oracle
        # Synthetic weather-null scenarios -> heatwave_forecast (41.2°C)
        if inst_name in ("instance_4x4", "instance_bottleneck"):
            refs = REFERENCE_WEATHER_CONDITIONS
        else:
            refs = [r for r in REFERENCE_WEATHER_CONDITIONS if r["tag"] == "heatwave_forecast"]

        for ref in refs:
            tag = ref["tag"]
            wp = _weather_params_from_ref(ref)
            w_urg_only = {"spoilage_multiplier": wp["spoilage_multiplier"], "transit_delay_multiplier": 1.0}
            w_full = {"spoilage_multiplier": wp["spoilage_multiplier"], "transit_delay_multiplier": wp["transit_delay_multiplier"]}
            is_oracle = wp["is_oracle"]

            specs.extend([
                {
                    "baseline": f"lp_weather_urgency_only_{tag}",
                    "fn": lambda inst, w=w_urg_only: solve(inst, w_demand=W_DEMAND, w_urgency=W_URGENCY, w_cost=W_COST, weather=w),
                    "weather_params": w_urg_only,
                    "is_oracle": is_oracle,
                    "weather_condition": f"{tag}_urgency_only",
                },
                {
                    "baseline": f"lp_weather_full_{tag}",
                    "fn": lambda inst, w=w_full: solve(inst, w_demand=W_DEMAND, w_urgency=W_URGENCY, w_cost=W_COST, weather=w),
                    "weather_params": w_full,
                    "is_oracle": is_oracle,
                    "weather_condition": f"{tag}_full",
                },
                {
                    "baseline": f"binary_separable_{tag}",
                    "fn": lambda inst, w=w_full: solve_binary_separable_exact(inst, w_demand=W_DEMAND, w_urgency=W_URGENCY, w_cost=W_COST, weather=w),
                    "weather_params": w_full,
                    "is_oracle": is_oracle,
                    "weather_condition": f"{tag}_full",
                },
                {
                    "baseline": f"binary_capacity_constrained_{tag}",
                    "fn": lambda inst, w=w_full: solve_binary_capacity_constrained(inst, w_demand=W_DEMAND, w_urgency=W_URGENCY, w_cost=W_COST, weather=w),
                    "weather_params": w_full,
                    "is_oracle": is_oracle,
                    "weather_condition": f"{tag}_full",
                },
            ])

    # Pure-Python greedy baselines (always run)
    specs.extend([
        {
            "baseline": "greedy_nearest_recipient",
            "fn": greedy_nearest_recipient,
            "weather_params": None,
            "is_oracle": False,
            "weather_condition": "nominal",
        },
        {
            "baseline": "greedy_expiry_priority",
            "fn": greedy_expiry_priority,
            "weather_params": None,
            "is_oracle": False,
            "weather_condition": "nominal",
        },
    ])

    return specs


# ---------------------------------------------------------------------------
# Comparison & Forecast-vs-Oracle paired evaluation helpers
# ---------------------------------------------------------------------------

def _alloc_map(assignments: List[Dict[str, Any]]) -> Dict[Tuple[str, str], float]:
    m: Dict[Tuple[str, str], float] = {}
    for a in assignments:
        sid = a.get("source") or a.get("source_id")
        nid = a.get("ngo") or a.get("ngo_id")
        kg = float(a.get("kg", 0.0))
        if sid and nid and kg > 1e-6:
            k = (sid, nid)
            m[k] = m.get(k, 0.0) + kg
    return m


def _l1_alloc_diff(a_list: List[Dict[str, Any]], b_list: List[Dict[str, Any]]) -> float:
    ma = _alloc_map(a_list)
    mb = _alloc_map(b_list)
    keys = set(ma.keys()) | set(mb.keys())
    return round(sum(abs(ma.get(k, 0.0) - mb.get(k, 0.0)) for k in keys), 4)


def _compare_pair(
    inst_name: str,
    comparison_type: str,
    row_a: Dict[str, Any],
    alloc_a: List[Dict[str, Any]],
    row_b: Dict[str, Any],
    alloc_b: List[Dict[str, Any]],
    note: str,
) -> Dict[str, Any]:
    hp_a = row_a["high_perishable_kg_allocated"]
    hp_b = row_b["high_perishable_kg_allocated"]
    ap_a = row_a["all_perishable_kg_allocated"]
    ap_b = row_b["all_perishable_kg_allocated"]
    uwm_a = row_a["urgency_weighted_mass_PROXY"]
    uwm_b = row_b["urgency_weighted_mass_PROXY"]
    dwa_a = row_a["distance_weighted_allocation_km_kg"]
    dwa_b = row_b["distance_weighted_allocation_km_kg"]

    l1_diff = _l1_alloc_diff(alloc_a, alloc_b)
    if abs(hp_b - hp_a) < 1e-4:
        more_hp = "EQUAL"
    elif hp_b > hp_a:
        more_hp = row_b["baseline"]
    else:
        more_hp = row_a["baseline"]

    return {
        "instance": inst_name,
        "comparison_type": comparison_type,
        "baseline_a": row_a["baseline"],
        "baseline_b": row_b["baseline"],
        "is_oracle": bool(row_b.get("is_oracle", False)),
        "note": note,
        "allocation_changed": l1_diff > 1e-3,
        "allocation_l1_diff_kg": l1_diff,
        "more_high_perishable_kg_baseline": more_hp,
        "baseline_a_high_perishable_kg": hp_a,
        "baseline_b_high_perishable_kg": hp_b,
        "delta_high_perishable_kg": round(hp_b - hp_a, 4),
        "baseline_a_all_perishable_kg": ap_a,
        "baseline_b_all_perishable_kg": ap_b,
        "delta_all_perishable_kg": round(ap_b - ap_a, 4),
        "delta_urgency_weighted_mass_PROXY": round(uwm_b - uwm_a, 4),
        "delta_distance_weighted_allocation_km_kg": round(dwa_b - dwa_a, 4),
        "delta_total_shipped_kg": round(row_b["total_shipped_kg"] - row_a["total_shipped_kg"], 4),
        "delta_demand_satisfaction_pct": round(
            row_b["demand_satisfaction_pct"] - row_a["demand_satisfaction_pct"], 2
        ),
    }


def _build_comparisons_for_instance(
    inst_name: str,
    instance: Dict[str, Any],
    by_baseline: Dict[str, Dict[str, Any]],
    allocs_by_baseline: Dict[str, List[Dict[str, Any]]],
) -> List[Dict[str, Any]]:
    comps: List[Dict[str, Any]] = []
    fu = by_baseline.get("lp_fixed_urgency_nominal")
    if not fu:
        return comps
    fu_alloc = allocs_by_baseline.get("lp_fixed_urgency_nominal", [])

    if instance.get("weather") is not None:
        pairs = [
            (
                "urgency_only_transit_fixed_1.0",
                "lp_weather_urgency_only",
                "Only urgency component differs (transit_delay_multiplier fixed at 1.0); all constraints, weights, and instance are identical.",
            ),
            (
                "full_weather",
                "lp_weather_full",
                "Full weather adaptation (spoilage_multiplier and transit_delay_multiplier applied); all constraints, base weights, and instance are identical.",
            ),
        ]
    else:
        tags = (
            ("heatwave_forecast", "monsoon_forecast", "monsoon_oracle")
            if inst_name in ("instance_4x4", "instance_bottleneck")
            else ("heatwave_forecast",)
        )
        pairs = []
        for tag in tags:
            pairs.append((
                f"{tag}_urgency_only_transit_fixed_1.0",
                f"lp_weather_urgency_only_{tag}",
                f"Reference {tag}: only urgency component differs (transit_delay_multiplier fixed at 1.0); all constraints, weights, and instance are identical.",
            ))
            pairs.append((
                f"{tag}_full_weather",
                f"lp_weather_full_{tag}",
                f"Reference {tag}: full weather adaptation applied; all constraints, base weights, and instance are identical.",
            ))

    for comp_type, b_name, note in pairs:
        if b_name in by_baseline:
            comps.append(
                _compare_pair(
                    inst_name,
                    comp_type,
                    fu,
                    fu_alloc,
                    by_baseline[b_name],
                    allocs_by_baseline.get(b_name, []),
                    note,
                )
            )
    return comps


def _evaluate_paired_forecast_vs_oracle(
    instances_by_name: Dict[str, Dict[str, Any]],
    rows_by_inst: Dict[str, Dict[str, Dict[str, Any]]],
    allocs_by_inst: Dict[str, Dict[str, List[Dict[str, Any]]]],
) -> List[Dict[str, Any]]:
    """
    For paired *_forecast and *_oracle scenarios, evaluate candidate policies
    (lp_no_urgency, lp_fixed_urgency_nominal, forecast lp_weather_urgency_only,
    forecast lp_weather_full, oracle lp_weather_full) under the SAME realized
    ERA5 weather weights.
    """
    paired_results: List[Dict[str, Any]] = []

    forecast_names = sorted(k for k in instances_by_name if k.endswith("_forecast"))
    for f_name in forecast_names:
        prefix = f_name[: -len("_forecast")]
        o_name = f"{prefix}_oracle"
        if o_name not in instances_by_name:
            continue

        f_inst = instances_by_name[f_name]
        o_inst = instances_by_name[o_name]
        f_wp = _weather_params_from_scenario(f_inst["weather"])
        o_wp = _weather_params_from_scenario(o_inst["weather"])
        realized_weather = {
            "spoilage_multiplier": o_wp["spoilage_multiplier"],
            "transit_delay_multiplier": o_wp["transit_delay_multiplier"],
        }

        f_allocs = allocs_by_inst[f_name]
        o_allocs = allocs_by_inst[o_name]

        candidates = [
            ("no_urgency", f_allocs.get("lp_no_urgency", []), False),
            ("fixed_urgency", f_allocs.get("lp_fixed_urgency_nominal", []), False),
            ("forecast_urgency_only", f_allocs.get("lp_weather_urgency_only", []), False),
            ("forecast_full", f_allocs.get("lp_weather_full", []), False),
            ("oracle_full", o_allocs.get("lp_weather_full", []), True),
        ]

        # Compute realized metrics for each candidate under the SAME realized ERA5 weights
        ew_realized = calculate_edge_weights(o_inst, weather=realized_weather)
        realized_urg_map = ew_realized["urgency"]
        sources_map = {s["id"]: s for s in o_inst.get("sources", [])}
        ngos_map = {n["id"]: n for n in o_inst.get("ngos", [])}
        total_demand = sum(float(n.get("demand_kg", 0.0)) for n in o_inst.get("ngos", []))

        eval_map: Dict[str, Dict[str, Any]] = {}
        for pol_name, alloc, is_ora in candidates:
            real_obj = _evaluate_lp_objective(o_inst, alloc, weather=realized_weather)
            real_uwm = 0.0
            hp_kg = 0.0
            ap_kg = 0.0
            dwa = 0.0
            shipped = 0.0
            ngo_recv: Dict[str, float] = {}
            for a in alloc:
                sid = a.get("source") or a.get("source_id")
                nid = a.get("ngo") or a.get("ngo_id")
                kg = float(a.get("kg", 0.0))
                if kg <= 0.0:
                    continue
                shipped += kg
                ngo_recv[nid] = ngo_recv.get(nid, 0.0) + kg
                cat = sources_map.get(sid, {}).get("category", "")
                if cat in HIGH_PERISHABLE_CATEGORIES:
                    hp_kg += kg
                if cat in ALL_PERISHABLE_CATEGORIES:
                    ap_kg += kg
                real_uwm += float(realized_urg_map.get(sid, 0.0)) * kg
                if sid in sources_map and nid in ngos_map:
                    d_km = haversine_km(
                        sources_map[sid]["lat"],
                        sources_map[sid]["lon"],
                        ngos_map[nid]["lat"],
                        ngos_map[nid]["lon"],
                    )
                else:
                    d_km = float(a.get("distance_km", 0.0))
                dwa += d_km * kg

            capped_sat = sum(
                min(float(n.get("demand_kg", 0.0)), ngo_recv.get(n["id"], 0.0))
                for n in o_inst.get("ngos", [])
            )
            dem_pct = round(100.0 * capped_sat / total_demand, 2) if total_demand > 0 else 0.0

            eval_map[pol_name] = {
                "policy": pol_name,
                "is_oracle": is_ora,
                "realized_lp_objective": real_obj,
                "realized_urgency_weighted_mass_PROXY": round(real_uwm, 4),
                "total_shipped_kg": round(shipped, 4),
                "demand_satisfaction_pct": dem_pct,
                "high_perishable_kg_allocated": round(hp_kg, 4),
                "all_perishable_kg_allocated": round(ap_kg, 4),
                "distance_weighted_allocation_km_kg": round(dwa, 4),
                "_alloc": alloc,
            }

        oracle_obj = eval_map["oracle_full"]["realized_lp_objective"]
        fixed_obj = eval_map["fixed_urgency"]["realized_lp_objective"]
        fixed_alloc = eval_map["fixed_urgency"]["_alloc"]
        oracle_alloc = eval_map["oracle_full"]["_alloc"]

        policies_out = []
        for pol_name, _, _ in candidates:
            rec = eval_map[pol_name]
            alloc = rec.pop("_alloc")
            rec["regret_vs_oracle_lp_obj"] = round(oracle_obj - rec["realized_lp_objective"], 4)
            rec["gain_vs_fixed_urgency_lp_obj"] = round(rec["realized_lp_objective"] - fixed_obj, 4)
            rec["allocation_l1_diff_kg_vs_fixed"] = _l1_alloc_diff(alloc, fixed_alloc)
            rec["allocation_l1_diff_kg_vs_oracle"] = _l1_alloc_diff(alloc, oracle_alloc)
            policies_out.append(rec)

        ff_row = next(p for p in policies_out if p["policy"] == "forecast_full")
        ora_row = next(p for p in policies_out if p["policy"] == "oracle_full")
        if ff_row["allocation_l1_diff_kg_vs_fixed"] < 1e-3 and ora_row["allocation_l1_diff_kg_vs_fixed"] < 1e-3:
            verdict = "NO_DIFFERENCE_IDENTICAL_ALLOCATION"
        elif ff_row["gain_vs_fixed_urgency_lp_obj"] > 1e-4:
            if ff_row["regret_vs_oracle_lp_obj"] <= 1e-4:
                verdict = "FORECAST_MATCHED_ORACLE_AND_IMPROVED_OVER_FIXED"
            else:
                verdict = "FORECAST_IMPROVED_OVER_FIXED_PARTIAL_GAP_TO_ORACLE"
        elif ff_row["gain_vs_fixed_urgency_lp_obj"] < -1e-4:
            verdict = "FORECAST_HURT_REALIZED_OBJECTIVE_VS_FIXED"
        else:
            if ff_row["regret_vs_oracle_lp_obj"] > 1e-4:
                verdict = "FORECAST_NO_GAIN_OVER_FIXED_MISSED_ORACLE"
            else:
                verdict = "NEUTRAL_TIE"

        paired_results.append({
            "pair_id": prefix,
            "forecast_scenario": f_name,
            "oracle_scenario": o_name,
            "forecast_weather": f_wp,
            "realized_oracle_weather": o_wp,
            "verdict": verdict,
            "policies_evaluated_under_realized_weather": policies_out,
        })

    return paired_results


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    discovered = _discover_instances()
    instances_used = [name for name, _, _ in discovered]

    print(f"\n{'='*92}")
    print("SproutQ SANKET 2026 — Classical Baselines & Greedy Heuristics")
    print(f"Instances ({len(discovered)}): {instances_used}")
    print(f"{'='*92}\n")

    hdr = (
        f"{'Instance':<34} {'Baseline':<40} {'Status':<8} "
        f"{'Shipped':>8} {'Dem%':>6} {'Ovld':>7} {'HiPer':>7} {'RT(s)':>7}"
    )
    print(hdr)
    print("-" * len(hdr))

    all_results: List[Dict[str, Any]] = []
    comparisons: List[Dict[str, Any]] = []
    instances_by_name: Dict[str, Dict[str, Any]] = {}
    rows_by_inst: Dict[str, Dict[str, Dict[str, Any]]] = {}
    allocs_by_inst: Dict[str, Dict[str, List[Dict[str, Any]]]] = {}

    for inst_name, inst_path, instance in discovered:
        instances_by_name[inst_name] = instance
        specs = _build_baseline_specs(inst_name, instance)

        by_baseline: Dict[str, Dict[str, Any]] = {}
        allocs_by_baseline: Dict[str, List[Dict[str, Any]]] = {}

        for spec in specs:
            b_name = spec["baseline"]
            b_fn = spec["fn"]
            w_params = spec["weather_params"]
            is_oracle = bool(spec["is_oracle"])
            w_cond = spec["weather_condition"]

            t_start = time.perf_counter()
            try:
                raw = b_fn(instance)
            except Exception as exc:
                print(f"[ERROR] {inst_name} / {b_name}: {exc}")
                raw = {
                    "status": f"ERROR: {exc}",
                    "objective_value": None,
                    "assignments": [],
                    "validation": {"is_valid": False, "violations": [str(exc)], "warnings": []},
                }
            t_stop = time.perf_counter()
            runtime_sec = round(t_stop - t_start, 6)

            metrics = _compute_metrics(instance, raw, policy_weather=w_params)

            row: Dict[str, Any] = {
                "instance": inst_name,
                "scenario_category": instance.get("category", "Canonical"),
                "evaluation_split": instance.get("evaluation_split", "canonical"),
                "baseline": b_name,
                "weather_condition": w_cond,
                "is_oracle": is_oracle,
                "oracle_warning": "UNAVAILABLE AT DECISION TIME" if is_oracle else None,
                "status": raw.get("status", "unknown"),
                "objective_value": raw.get("objective_value"),
                "runtime_sec": runtime_sec,
                **metrics,
                "weather_params": w_params,
            }

            all_results.append(row)
            by_baseline[b_name] = row
            allocs_by_baseline[b_name] = raw.get("raw_assignments", raw.get("assignments", []))

            ora_tag = " [ORACLE]" if is_oracle else ""
            print(
                f"{inst_name:<34} {(b_name + ora_tag):<40} "
                f"{str(row['status']):<8} "
                f"{row['total_shipped_kg']:>8.1f} "
                f"{row['demand_satisfaction_pct']:>6.1f} "
                f"{row['ngo_overload_kg']:>7.1f} "
                f"{row['high_perishable_kg_allocated']:>7.1f} "
                f"{runtime_sec:>7.4f}"
            )

        rows_by_inst[inst_name] = by_baseline
        allocs_by_inst[inst_name] = allocs_by_baseline
        comparisons.extend(
            _build_comparisons_for_instance(inst_name, instance, by_baseline, allocs_by_baseline)
        )
        print()

    paired_evaluations = _evaluate_paired_forecast_vs_oracle(
        instances_by_name, rows_by_inst, allocs_by_inst
    )

    output = {
        "provenance": {
            "script": "02_classical_baselines.py",
            "run_utc": datetime.now(timezone.utc).isoformat(),
            "instances_used": instances_used,
            "note": (
                "Fixed-urgency baseline (lp_fixed_urgency_nominal) uses w_urgency=5.0 and "
                "nominal weather (1.0, 1.0); lp_no_urgency uses w_urgency=0.0; "
                "lp_weather_urgency_only isolates spoilage_multiplier with "
                "transit_delay_multiplier fixed at 1.0; lp_weather_full applies both "
                "scenario multipliers computed via src/weather_service.calculate_weather_impact(). "
                "urgency_weighted_mass_PROXY uses calculate_edge_weights(..., weather=policy_weather)['urgency']."
            ),
        },
        "results": all_results,
        "baseline_comparisons": comparisons,
        "forecast_vs_oracle_evaluations": paired_evaluations,
    }

    out_path = os.path.join(_RESULTS_DIR, "02_classical_baselines.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)

    print(f"Results saved -> {out_path}")
    print(f"Total rows: {len(all_results)} | Instances: {len(discovered)} | Comparisons: {len(comparisons)} | Paired forecast-vs-oracle: {len(paired_evaluations)}")

    if paired_evaluations:
        print("\nPaired Forecast-vs-Oracle Evaluations (under realized ERA5 weather):")
        for pe in paired_evaluations:
            print(f"  - {pe['pair_id']}: {pe['verdict']}")
            for pol in pe["policies_evaluated_under_realized_weather"]:
                print(
                    f"      {pol['policy']:<24} real_obj={pol['realized_lp_objective']:>9.2f} "
                    f"regret={pol['regret_vs_oracle_lp_obj']:>7.2f} "
                    f"gain_vs_fixed={pol['gain_vs_fixed_urgency_lp_obj']:>+8.2f} "
                    f"L1_vs_fixed={pol['allocation_l1_diff_kg_vs_fixed']:>6.1f}"
                )

    return output


if __name__ == "__main__":
    main()
