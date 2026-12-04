"""
SproutQ SANKET 2026 (Paper ID 174) — Automated Mathematical & Scenario Validation Script.
Reproduces representative classical scenarios and verifies saved QUBO/QAOA evidence.
Does NOT alter any frozen scenarios or historical experimental outputs.
"""
import json
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "src"))

import classical_solver as cs
import weather_service as ws


def load_json(rel_path):
    with open(os.path.join(ROOT, rel_path), "r", encoding="utf-8") as f:
        return json.load(f)


def resolve_weather(w_obj):
    if not w_obj:
        return {"spoilage_multiplier": 1.0, "transit_delay_multiplier": 1.0}
    if "spoilage_multiplier" in w_obj:
        return w_obj
    return ws.calculate_weather_impact(
        temp_c=float(w_obj.get("temperature_2m_C", 25.0)),
        humidity_pct=float(w_obj.get("relative_humidity_2m_pct", 50.0)),
        rainfall_mm=float(w_obj.get("precipitation_mmh", 0.0)),
    )


def compute_uwdm(inst, res, weather):
    ew = cs.calculate_edge_weights(inst, weather=weather)
    urg = ew["urgency"]
    total = 0.0
    for a in res.get("assignments", []):
        sid = a["source"]
        kg = float(a.get("kg", 0.0))
        total += kg * float(urg.get(sid, 0.0))
    return round(total, 2)


def compute_dist_wt(inst, res):
    sources = {s["id"]: s for s in inst["sources"]}
    ngos = {n["id"]: n for n in inst["ngos"]}
    total = 0.0
    for a in res.get("assignments", []):
        s = sources[a["source"]]
        n = ngos[a["ngo"]]
        kg = float(a.get("kg", 0.0))
        d = cs.haversine_km(s["lat"], s["lon"], n["lat"], n["lon"])
        total += kg * d
    return round(total, 2)


def compute_storage_overload(inst, res):
    cap_map = {n["id"]: float(n.get("storage_capacity_kg", n.get("demand_kg", 0.0))) for n in inst["ngos"]}
    loads = {nid: 0.0 for nid in cap_map}
    for a in res.get("assignments", []):
        loads[a["ngo"]] = loads.get(a["ngo"], 0.0) + float(a.get("kg", 0.0))
    return round(sum(max(0.0, loads[nid] - cap_map[nid]) for nid in cap_map), 2)


def main():
    report = {
        "classical_baselines_summary": {},
        "scenarios": [],
        "qubo_13q": {},
        "qaoa_15q_historical": {},
    }

    # 1. Classical baselines summary (02_classical_baselines.json)
    cb = load_json("sanket_2026/results/02_classical_baselines.json")
    runs = cb["results"]
    instances = sorted(set(r["instance"] for r in runs))
    cases = sorted(set((r["instance"], r["weather_condition"], r["is_oracle"]) for r in runs))
    report["classical_baselines_summary"] = {
        "total_runs": len(runs),
        "unique_instances": len(instances),
        "instance_weather_oracle_cases": len(cases),
        "matches_reference_166_15_53": (len(runs) == 166 and len(instances) == 15 and len(cases) == 53),
    }

    # 2. Representative scenarios reproduction
    hw_raw = load_json("sanket_2026/data/scenarios/pune_heatwave_forecast.json")["weather"]
    hw_weather = resolve_weather(hw_raw)
    nominal_weather = {"spoilage_multiplier": 1.0, "transit_delay_multiplier": 1.0}

    def eval_case(name, inst_path, weather, expected, tol=0.2):
        inst = load_json(inst_path)
        w = resolve_weather(weather if weather is not None else inst.get("weather"))
        lp = cs.solve(inst, weather=w)
        sep = cs.solve_binary_separable_exact(inst, weather=w)
        cap = cs.solve_binary_capacity_constrained(inst, weather=w)

        entry = {
            "scenario_id": name,
            "provenance": inst_path,
            "lp_allocated_kg": lp["total_shipped_kg"],
            "lp_objective": lp["objective_value"],
            "lp_uwdm_proxy": compute_uwdm(inst, lp, w),
            "lp_dist_wt_kg_km": compute_dist_wt(inst, lp),
            "lp_storage_overload_kg": compute_storage_overload(inst, lp),
            "lp_valid": lp["validation"]["is_valid"],
            "base_binary_allocated_kg": sep["total_shipped_kg"],
            "base_binary_storage_overload_kg": compute_storage_overload(inst, sep),
            "base_binary_valid_storage": sep["validation"]["is_valid"],
            "cap_binary_allocated_kg": cap["total_shipped_kg"],
            "cap_binary_storage_overload_kg": compute_storage_overload(inst, cap),
            "cap_binary_valid": cap["validation"]["is_valid"],
            "expected": expected,
            "tolerance": tol,
        }
        passed = True
        for k, exp_val in expected.items():
            act_val = entry.get(k)
            if act_val is None or abs(float(act_val) - float(exp_val)) > tol:
                passed = False
        entry["status"] = "PASS" if passed else "FAIL"
        report["scenarios"].append(entry)

    eval_case("canonical_4x4_nominal", "data/instance_4x4.json", nominal_weather, {
        "lp_allocated_kg": 535.0, "lp_uwdm_proxy": 454.17, "lp_dist_wt_kg_km": 5242.87, "lp_storage_overload_kg": 0.0
    })
    eval_case("canonical_4x4_heatwave", "data/instance_4x4.json", hw_weather, {
        "lp_allocated_kg": 535.0, "lp_uwdm_proxy": 492.51, "lp_dist_wt_kg_km": 5242.87, "lp_storage_overload_kg": 0.0
    })
    eval_case("scarcity_bottleneck_nominal", "data/instance_bottleneck.json", nominal_weather, {
        "lp_allocated_kg": 100.0, "lp_uwdm_proxy": 10.00
    })
    eval_case("scarcity_bottleneck_heatwave", "data/instance_bottleneck.json", hw_weather, {
        "lp_allocated_kg": 100.0, "lp_uwdm_proxy": 83.62
    })
    eval_case("shared_storage_3x3", "sanket_2026/data/scenarios/synth_capacity_binding_small.json", None, {
        "lp_allocated_kg": 160.0, "lp_storage_overload_kg": 0.0,
        "base_binary_allocated_kg": 200.0, "base_binary_storage_overload_kg": 120.0,
        "cap_binary_allocated_kg": 120.0, "cap_binary_storage_overload_kg": 0.0,
    })
    eval_case("pune_12x16_tight_heatwave", "sanket_2026/data/scenarios/pune_12x16_tight_heatwave_forecast.json", None, {
        "lp_allocated_kg": 1325.0, "cap_binary_allocated_kg": 570.0, "cap_binary_storage_overload_kg": 0.0
    })
    eval_case("delaware_10x10_july_heat", "sanket_2026/data/scenarios/delaware_10x10_july_heat_forecast.json", None, {
        "lp_allocated_kg": 700.0, "cap_binary_allocated_kg": 155.0, "cap_binary_storage_overload_kg": 0.0
    })

    # 3. 13-qubit Capacity QUBO & QAOA verification
    q = load_json("sanket_2026/results/03_qubo_verification.json")
    qc = q["qubo_construction"]
    en = q["enumeration"]
    cbcv = q["cbc_verification"]
    qaoa = q["qaoa"]
    ms = qaoa.get("p1_multiseed", [])
    se = qc.get("slack_encoding", {})
    pp = qc.get("penalty_params", {})
    miv = qc.get("matrix_and_ising_verification", {})
    n_total = len(qc.get("variable_names", []))
    n_assign = sum(1 for v in qc.get("variable_names", []) if str(v).startswith("x_"))
    n_slack = n_total - n_assign
    se_item = se[0] if isinstance(se, list) and se else (se if isinstance(se, dict) else {})
    unit_kg = (
        se_item.get("storage_capacity_kg") / se_item.get("capacity_units")
        if se_item.get("storage_capacity_kg") and se_item.get("capacity_units")
        else None
    )
    report["qubo_13q"] = {
        "n_assignment_qubits": n_assign,
        "n_slack_qubits": n_slack,
        "n_total_qubits": n_total,
        "unit_kg": unit_kg,
        "P1_exclusivity": pp.get("P1_exclusivity"),
        "P2_capacity": pp.get("P2_capacity"),
        "ising_max_abs_diff": miv.get("max_diff_ising_vs_poly"),
        "total_states": 2 ** n_total,
        "feasible_encoding_states": en.get("n_qubo_feasible_states"),
        "distinct_feasible_allocation_vectors": en.get("n_x_feasible_assignments"),
        "unique_ground_states": en.get("n_ground_states"),
        "optimal_utility": en.get("best_feasible_original_utility"),
        "optimal_allocated_kg": cbcv.get("cbc_total_shipped_kg"),
        "cbc_exact_agree": cbcv.get("matches_enumeration_ground_state"),
        "depth1_runs": len(ms),
        "depth1_seeds": [r.get("seed") for r in ms],
        "depth1_shots_per_run": qaoa.get("shots"),
        "depth1_total_shots": sum(r.get("shots", 0) for r in ms),
        "depth1_feas_alloc_obs": sum(round(r.get("x_feasible_probability_shots", 0.0) * r.get("shots", 0)) for r in ms),
        "depth1_gs_obs": sum(round(r.get("ground_state_probability_shots", 0.0) * r.get("shots", 0)) for r in ms),
        "depth2_run_present": bool(qaoa.get("p2_seed42")),
    }

    # 4. Historical 15-qubit baseline QAOA
    q20_path = "research_revision/results/raw/qaoa_20seeds_20261105T111128Z.json"
    if os.path.exists(os.path.join(ROOT, q20_path)):
        q20 = load_json(q20_path)
        runs20 = q20.get("runs", [])
        hits = sum(1 for r in runs20 if abs(r.get("optimality_gap_pct", 999)) <= 1e-4)
        qcfg = q20.get("qaoa_config", {})
        report["qaoa_15q_historical"] = {
            "source_file": q20_path,
            "n_qubits": qcfg.get("n_qubits"),
            "reps": qcfg.get("reps"),
            "n_seeds": len(runs20),
            "opt_hits_support_cutoff": hits,
            "mean_ground_state_prob": q20.get("statistics", {}).get("mean_ground_state_prob"),
        }

    out_path = os.path.join(os.path.dirname(__file__), "validation_results.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
