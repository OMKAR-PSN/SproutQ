"""
04_export_summary_tables.py — SproutQ SANKET 2026
==================================================
Programmatically export publication-ready CSV summaries and Markdown tables
from:
  - sanket_2026/results/02_classical_baselines.json
  - sanket_2026/results/03_qubo_verification.json

Outputs written to sanket_2026/results/summary/:
  1. 04_classical_baselines_summary.csv
  2. 04_qubo_verification_summary.csv
  3. 04_results_tables.md

All numeric values are formatted directly from the verified JSON artifacts
(zero hardcoded/manual numbers).
"""

import csv
import json
import os
from typing import Any, Dict, List, Optional, Tuple

_REPO_ROOT = r"C:\Users\Omkar\Desktop\Hack4Hummanity"
_DATA_DIR = os.path.join(_REPO_ROOT, "data")
_SCENARIO_DIR = os.path.join(_REPO_ROOT, "sanket_2026", "data", "scenarios")
_RESULTS_DIR = os.path.join(_REPO_ROOT, "sanket_2026", "results")
_SUMMARY_DIR = os.path.join(_RESULTS_DIR, "summary")
os.makedirs(_SUMMARY_DIR, exist_ok=True)

_BASELINES_JSON = os.path.join(_RESULTS_DIR, "02_classical_baselines.json")
_QUBO_JSON = os.path.join(_RESULTS_DIR, "03_qubo_verification.json")


def _load_instance_demands(instance_names: List[str]) -> Dict[str, float]:
    """Load total NGO demand_kg for each instance directly from disk JSON."""
    demands: Dict[str, float] = {}
    for name in instance_names:
        candidates = [
            os.path.join(_DATA_DIR, f"{name}.json"),
            os.path.join(_SCENARIO_DIR, f"{name}.json"),
        ]
        for path in candidates:
            if os.path.exists(path):
                with open(path, "r", encoding="utf-8") as f:
                    inst = json.load(f)
                demands[name] = sum(float(n.get("demand_kg", 0.0)) for n in inst.get("ngos", []))
                break
    return demands


def _fmt_num(val: Optional[float], decimals: int = 2) -> str:
    if val is None or val == "":
        return "—"
    return f"{float(val):.{decimals}f}"


def _fmt_bool(val: Optional[bool]) -> str:
    if val is None:
        return "—"
    return "Yes" if val else "No"


# ---------------------------------------------------------------------------
# 1. Export 04_classical_baselines_summary.csv
# ---------------------------------------------------------------------------

def export_classical_csv(
    baselines_data: Dict[str, Any],
    demands_by_inst: Dict[str, float],
) -> List[Dict[str, Any]]:
    rows_in = baselines_data["results"]
    out_csv = os.path.join(_SUMMARY_DIR, "04_classical_baselines_summary.csv")

    fieldnames = [
        "category",
        "evaluation_split",
        "instance",
        "baseline",
        "is_oracle",
        "status",
        "objective_value",
        "runtime_sec",
        "total_shipped_kg",
        "demand_satisfaction_pct",
        "raw_shipped_pct_of_demand",
        "supply_utilization_pct",
        "high_perishable_kg_allocated",
        "all_perishable_kg_allocated",
        "urgency_weighted_mass_PROXY",
        "distance_weighted_allocation_km_kg",
        "unallocated_supply_kg",
        "ngo_overload_kg",
        "constraint_violations",
        "validation_is_valid",
        "oracle_warning",
    ]

    enriched_rows: List[Dict[str, Any]] = []
    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for r in rows_in:
            inst = r["instance"]
            tot_dem = demands_by_inst.get(inst, 0.0)
            raw_pct = round(100.0 * float(r["total_shipped_kg"]) / tot_dem, 2) if tot_dem > 0 else 0.0
            row_out = {
                "category": r.get("scenario_category", ""),
                "evaluation_split": r.get("evaluation_split", ""),
                "instance": inst,
                "baseline": r["baseline"],
                "is_oracle": r["is_oracle"],
                "status": r["status"],
                "objective_value": r["objective_value"],
                "runtime_sec": r["runtime_sec"],
                "total_shipped_kg": r["total_shipped_kg"],
                "demand_satisfaction_pct": r["demand_satisfaction_pct"],
                "raw_shipped_pct_of_demand": raw_pct,
                "supply_utilization_pct": r["supply_utilization_pct"],
                "high_perishable_kg_allocated": r["high_perishable_kg_allocated"],
                "all_perishable_kg_allocated": r["all_perishable_kg_allocated"],
                "urgency_weighted_mass_PROXY": r["urgency_weighted_mass_PROXY"],
                "distance_weighted_allocation_km_kg": r["distance_weighted_allocation_km_kg"],
                "unallocated_supply_kg": r["unallocated_supply_kg"],
                "ngo_overload_kg": r["ngo_overload_kg"],
                "constraint_violations": r["constraint_violations"],
                "validation_is_valid": r["validation_is_valid"],
                "oracle_warning": r.get("oracle_warning") or "",
            }
            writer.writerow(row_out)
            enriched_rows.append(row_out)

    print(f"Wrote {len(enriched_rows)} rows -> {out_csv}")
    return enriched_rows


# ---------------------------------------------------------------------------
# 2. Export 04_qubo_verification_summary.csv
# ---------------------------------------------------------------------------

def export_qubo_csv(
    qubo_data: Dict[str, Any],
    baselines_data: Dict[str, Any],
) -> List[Dict[str, Any]]:
    out_csv = os.path.join(_SUMMARY_DIR, "04_qubo_verification_summary.csv")

    prov = qubo_data["provenance"]
    enum = qubo_data["enumeration"]
    diag = qubo_data["insufficient_penalty_diagnostic"]
    cbc = qubo_data["cbc_verification"]
    sep = cbc["separable_baseline_comparison"]
    qaoa = qubo_data["qaoa"]
    p1 = qaoa["p1_seed42"]
    p2 = qaoa["p2_seed42"]
    ms = qaoa["p1_multiseed"]
    ms_sum = qaoa["p1_multiseed_summary"]

    # Look up CBC and binary_separable runtimes from 02_classical_baselines.json
    synth_rows = {
        r["baseline"]: r
        for r in baselines_data["results"]
        if r["instance"] == prov["instance_used"]
    }
    cbc_rt = synth_rows.get("binary_capacity_constrained_nominal", {}).get("runtime_sec", "")
    sep_rt = synth_rows.get("binary_separable_nominal", {}).get("runtime_sec", "")

    n_qubits = prov["n_variables"]
    n_states = prov["n_states_enumerated"]
    enum_shipped = sum(a["kg"] for a in enum["ground_state_assignments"])
    diag_shipped = sum(a["kg"] for a in diag["ground_state_assignments"])

    # Programmatic helper details (zero hardcoded numbers in prose/notes)
    qc = qubo_data["qubo_construction"]
    with open(os.path.join(_SCENARIO_DIR, f"{prov['instance_used']}.json"), "r", encoding="utf-8") as f:
        inst_obj = json.load(f)
    ngo_caps = {n["id"]: float(n.get("storage_capacity_kg", float("inf"))) for n in inst_obj.get("ngos", [])}
    sep_top_ngo, sep_top_load = max(sep["ngo_loads_kg"].items(), key=lambda kv: kv[1])
    sep_top_cap = ngo_caps.get(sep_top_ngo, 0.0)

    # Compute exact ranges and best-feasible shipped mass across p1_multiseed
    ms_seeds = [m["seed"] for m in ms]
    gs_shots_vals = [m["ground_state_probability_shots"] for m in ms]
    gs_sv_vals = [m["ground_state_probability_statevector"] for m in ms]
    feas_shots_vals = [m["feasible_subspace_probability_shots"] for m in ms]
    feas_sv_vals = [m["feasible_subspace_probability_statevector"] for m in ms]
    ar_all_vals = [m["approximation_ratio_mean_all_shots"] for m in ms]
    ar_best_vals = [m["approximation_ratio_best_measured_feasible"] for m in ms]
    rt_vals = [m["runtime_sec"] for m in ms]
    ms_best_shipped_vals = [
        sum(a["kg"] for a in m["best_measured_feasible_state"]["assignments"])
        for m in ms
    ]
    ms_all_best_feasible = all(m["best_measured_feasible_state"]["qubo_feasible"] for m in ms)
    ms_all_top1_feasible = all(m["top1_most_probable_state"]["qubo_feasible"] for m in ms)

    mean_gs_sv = round(sum(gs_sv_vals) / len(gs_sv_vals), 6)
    mean_feas_sv = round(sum(feas_sv_vals) / len(feas_sv_vals), 6)
    mean_rt = round(sum(rt_vals) / len(rt_vals), 4)
    mean_ar_best = round(sum(ar_best_vals) / len(ar_best_vals), 6)
    mean_ar_top1 = round(sum(m["approximation_ratio_top1"] for m in ms) / len(ms), 6)
    mean_best_shipped = round(sum(ms_best_shipped_vals) / len(ms_best_shipped_vals), 1)
    ar_top1_vals = [m["approximation_ratio_top1"] for m in ms]

    p1_best_shipped = sum(a["kg"] for a in p1["best_measured_feasible_state"]["assignments"])
    p2_best_shipped = sum(a["kg"] for a in p2["best_measured_feasible_state"]["assignments"])
    p2_feas_vs_uniform = p2["feasible_subspace_probability_shots"] / (enum["n_qubo_feasible_states"] / n_states)

    fieldnames = [
        "method_id",
        "method_label",
        "n_qubits",
        "n_states",
        "qubo_energy",
        "original_utility",
        "total_shipped_kg",
        "ngo_overload_kg",
        "is_feasible",
        "ground_state_prob_shots",
        "ground_state_prob_sv",
        "feasible_state_prob_shots",
        "feasible_state_prob_sv",
        "x_feasible_prob_shots",
        "ar_top1",
        "ar_mean_all_shots",
        "ar_best_measured_feasible",
        "runtime_sec",
        "range_or_notes",
    ]

    qubo_rows = [
        {
            "method_id": f"exact_enumeration_{n_qubits}q",
            "method_label": f"Exact Enumeration ({n_qubits}-qubit QUBO, 2^{n_qubits}={n_states})",
            "n_qubits": n_qubits,
            "n_states": n_states,
            "qubo_energy": enum["ground_state_energy"],
            "original_utility": enum["ground_state_original_utility"],
            "total_shipped_kg": enum_shipped,
            "ngo_overload_kg": 0.0 if enum["ground_state_feasible"] else "",
            "is_feasible": enum["ground_state_feasible"],
            "ground_state_prob_shots": 1.0,
            "ground_state_prob_sv": 1.0,
            "feasible_state_prob_shots": round(enum["n_qubo_feasible_states"] / n_states, 6),
            "feasible_state_prob_sv": round(enum["n_qubo_feasible_states"] / n_states, 6),
            "x_feasible_prob_shots": round(enum["n_x_feasible_assignments"] / (2 ** prov["n_assignment_variables"]), 6),
            "ar_top1": 1.0,
            "ar_mean_all_shots": "",
            "ar_best_measured_feasible": 1.0,
            "runtime_sec": enum["runtime_sec"],
            "range_or_notes": (
                f"n_qubo_feasible={enum['n_qubo_feasible_states']}/{n_states}, "
                f"n_x_feasible={enum['n_x_feasible_assignments']}/{2**prov['n_assignment_variables']}, "
                f"feas_gap={enum['feasibility_energy_gap']}"
            ),
        },
        {
            "method_id": "cbc_binary_capacity_constrained",
            "method_label": "CBC Binary Capacity-Constrained ILP",
            "n_qubits": "",
            "n_states": "",
            "qubo_energy": "",
            "original_utility": cbc["cbc_utility"],
            "total_shipped_kg": cbc["cbc_total_shipped_kg"],
            "ngo_overload_kg": 0.0 if cbc["cbc_validation_is_valid"] else "",
            "is_feasible": cbc["cbc_validation_is_valid"],
            "ground_state_prob_shots": "",
            "ground_state_prob_sv": "",
            "feasible_state_prob_shots": "",
            "feasible_state_prob_sv": "",
            "x_feasible_prob_shots": "",
            "ar_top1": 1.0,
            "ar_mean_all_shots": "",
            "ar_best_measured_feasible": 1.0,
            "runtime_sec": cbc_rt,
            "range_or_notes": f"matches_enumeration_ground_state={cbc['matches_enumeration_ground_state']}",
        },
        {
            "method_id": "binary_separable_baseline",
            "method_label": "Binary Separable Exact (No Capacity Constraint)",
            "n_qubits": "",
            "n_states": "",
            "qubo_energy": "",
            "original_utility": sep["utility"],
            "total_shipped_kg": sep["total_shipped_kg"],
            "ngo_overload_kg": sep["ngo_overload_kg"],
            "is_feasible": sep["feasible_under_capacity_model"],
            "ground_state_prob_shots": "",
            "ground_state_prob_sv": "",
            "feasible_state_prob_shots": "",
            "feasible_state_prob_sv": "",
            "x_feasible_prob_shots": "",
            "ar_top1": "",
            "ar_mean_all_shots": "",
            "ar_best_measured_feasible": "",
            "runtime_sec": sep_rt,
            "range_or_notes": (
                f"Crowds {sep_top_ngo} to {sep_top_load:.0f} kg "
                f"(cap={sep_top_cap:.0f} kg, +{sep['ngo_overload_kg']:.0f} kg overload)"
            ),
        },
        {
            "method_id": "insufficient_penalty_diagnostic",
            "method_label": f"Insufficient-Penalty QUBO Diagnostic (P1={diag['P1_exclusivity']}, P2={diag['P2_capacity']})",
            "n_qubits": n_qubits,
            "n_states": n_states,
            "qubo_energy": diag["ground_state_energy"],
            "original_utility": diag["ground_state_original_utility"],
            "total_shipped_kg": diag_shipped,
            "ngo_overload_kg": diag["ngo_overload_kg"],
            "is_feasible": diag["ground_state_feasible"],
            "ground_state_prob_shots": "",
            "ground_state_prob_sv": "",
            "feasible_state_prob_shots": "",
            "feasible_state_prob_sv": "",
            "x_feasible_prob_shots": "",
            "ar_top1": "",
            "ar_mean_all_shots": "",
            "ar_best_measured_feasible": "",
            "runtime_sec": "",
            "range_or_notes": (
                f"P2={diag['P2_capacity']} < max_abs_w_ij={qc['max_abs_w_ij']:.2f} "
                f"yields infeasible ground state (+{diag['ngo_overload_kg']:.0f} kg overload)"
            ),
        },
        {
            "method_id": f"qaoa_p{p1['p_layers']}_seed{p1['seed']}",
            "method_label": f"QAOA p={p1['p_layers']} (seed={p1['seed']}, shots={p1['shots']})",
            "n_qubits": n_qubits,
            "n_states": n_states,
            "qubo_energy": p1["mean_energy_shots"],
            "original_utility": p1["best_measured_feasible_state"]["original_utility"],
            "total_shipped_kg": p1_best_shipped,
            "ngo_overload_kg": 0.0 if p1["best_measured_feasible_state"]["qubo_feasible"] else "",
            "is_feasible": p1["top1_most_probable_state"]["qubo_feasible"],
            "ground_state_prob_shots": p1["ground_state_probability_shots"],
            "ground_state_prob_sv": p1["ground_state_probability_statevector"],
            "feasible_state_prob_shots": p1["feasible_subspace_probability_shots"],
            "feasible_state_prob_sv": p1["feasible_subspace_probability_statevector"],
            "x_feasible_prob_shots": p1["x_feasible_probability_shots"],
            "ar_top1": p1["approximation_ratio_top1"],
            "ar_mean_all_shots": p1["approximation_ratio_mean_all_shots"],
            "ar_best_measured_feasible": p1["approximation_ratio_best_measured_feasible"],
            "runtime_sec": p1["runtime_sec"],
            "range_or_notes": (
                f"top1={p1['top1_most_probable_state']['bitstring_qiskit']} "
                f"(feas={p1['top1_most_probable_state']['qubo_feasible']}, E={p1['top1_most_probable_state']['qubo_energy']:.2f}); "
                f"best_feas_E={p1['best_measured_feasible_state']['qubo_energy']:.2f}, "
                f"best_feas_AR={p1['approximation_ratio_best_measured_feasible']}"
            ),
        },
        {
            "method_id": f"qaoa_p1_seeds_{min(ms_seeds)}_{max(ms_seeds)}_mean_range",
            "method_label": f"QAOA p=1 (seeds {min(ms_seeds)}..{max(ms_seeds)} mean / range)",
            "n_qubits": n_qubits,
            "n_states": n_states,
            "qubo_energy": round(sum(m["mean_energy_shots"] for m in ms) / len(ms), 6),
            "original_utility": round(sum(m["best_measured_feasible_state"]["original_utility"] for m in ms) / len(ms), 6),
            "total_shipped_kg": mean_best_shipped,
            "ngo_overload_kg": 0.0 if ms_all_best_feasible else "",
            "is_feasible": ms_all_top1_feasible,
            "ground_state_prob_shots": ms_sum["mean_ground_state_probability_shots"],
            "ground_state_prob_sv": mean_gs_sv,
            "feasible_state_prob_shots": ms_sum["mean_feasible_subspace_probability_shots"],
            "feasible_state_prob_sv": mean_feas_sv,
            "x_feasible_prob_shots": round(sum(m["x_feasible_probability_shots"] for m in ms) / len(ms), 6),
            "ar_top1": mean_ar_top1,
            "ar_mean_all_shots": ms_sum["mean_ar_all_shots"],
            "ar_best_measured_feasible": mean_ar_best,
            "runtime_sec": mean_rt,
            "range_or_notes": (
                f"top1_feas_any={any(m['top1_most_probable_state']['qubo_feasible'] for m in ms)}; "
                f"gs_prob_shots=[{min(gs_shots_vals)}..{max(gs_shots_vals)}]; "
                f"feas_prob_shots=[{min(feas_shots_vals)}..{max(feas_shots_vals)}]; "
                f"AR_top1=[{min(ar_top1_vals):.4f}..{max(ar_top1_vals):.4f}]; "
                f"AR_all=[{min(ar_all_vals):.4f}..{max(ar_all_vals):.4f}]; "
                f"AR_best_feas=[{min(ar_best_vals):.4f}..{max(ar_best_vals):.4f}]; "
                f"rt=[{min(rt_vals):.4f}..{max(rt_vals):.4f}]s"
            ),
        },
        {
            "method_id": f"qaoa_p{p2['p_layers']}_seed{p2['seed']}",
            "method_label": f"QAOA p={p2['p_layers']} (seed={p2['seed']}, shots={p2['shots']})",
            "n_qubits": n_qubits,
            "n_states": n_states,
            "qubo_energy": p2["mean_energy_shots"],
            "original_utility": p2["best_measured_feasible_state"]["original_utility"],
            "total_shipped_kg": p2_best_shipped,
            "ngo_overload_kg": 0.0 if p2["best_measured_feasible_state"]["qubo_feasible"] else "",
            "is_feasible": p2["top1_most_probable_state"]["qubo_feasible"],
            "ground_state_prob_shots": p2["ground_state_probability_shots"],
            "ground_state_prob_sv": p2["ground_state_probability_statevector"],
            "feasible_state_prob_shots": p2["feasible_subspace_probability_shots"],
            "feasible_state_prob_sv": p2["feasible_subspace_probability_statevector"],
            "x_feasible_prob_shots": p2["x_feasible_probability_shots"],
            "ar_top1": p2["approximation_ratio_top1"],
            "ar_mean_all_shots": p2["approximation_ratio_mean_all_shots"],
            "ar_best_measured_feasible": p2["approximation_ratio_best_measured_feasible"],
            "runtime_sec": p2["runtime_sec"],
            "range_or_notes": (
                f"top1={p2['top1_most_probable_state']['bitstring_qiskit']} "
                f"(x_feas={p2['top1_most_probable_state']['x_feasible']}, qubo_feas={p2['top1_most_probable_state']['qubo_feasible']}, E={p2['top1_most_probable_state']['qubo_energy']:.2f}); "
                f"best_feas_E={p2['best_measured_feasible_state']['qubo_energy']:.2f}; "
                f"feas_prob_shots={p2['feasible_subspace_probability_shots']} (~{p2_feas_vs_uniform:.1f}x uniform)"
            ),
        },
    ]

    with open(out_csv, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in qubo_rows:
            writer.writerow(row)

    print(f"Wrote {len(qubo_rows)} rows -> {out_csv}")
    return qubo_rows


# ---------------------------------------------------------------------------
# 3. Export 04_results_tables.md
# ---------------------------------------------------------------------------

def _render_md_table(headers: List[str], rows: List[List[str]]) -> str:
    def _esc(cell: Any) -> str:
        return str(cell).replace("|", "\\|")

    lines = []
    lines.append("| " + " | ".join(_esc(h) for h in headers) + " |")
    lines.append("| " + " | ".join(["---"] * len(headers)) + " |")
    for row in rows:
        if len(row) != len(headers):
            raise ValueError(f"Markdown row length {len(row)} != header length {len(headers)}")
        lines.append("| " + " | ".join(_esc(c) for c in row) + " |")
    return "\n".join(lines)


def export_markdown_tables(
    baselines_data: Dict[str, Any],
    enriched_rows: List[Dict[str, Any]],
    qubo_data: Dict[str, Any],
    qubo_rows: List[Dict[str, Any]],
) -> Dict[str, int]:
    out_md = os.path.join(_SUMMARY_DIR, "04_results_tables.md")

    prov_b = baselines_data["provenance"]
    raw_results = baselines_data["results"]
    comps = baselines_data["baseline_comparisons"]
    paired = baselines_data["forecast_vs_oracle_evaluations"]

    # Index enriched_rows by (instance, baseline)
    by_ib: Dict[Tuple[str, str], Dict[str, Any]] = {
        (r["instance"], r["baseline"]): r for r in enriched_rows
    }
    raw_by_ib: Dict[Tuple[str, str], Dict[str, Any]] = {
        (r["instance"], r["baseline"]): r for r in raw_results
    }
    comp_by_ib: Dict[Tuple[str, str], Dict[str, Any]] = {
        (c["instance"], c["baseline_b"]): c for c in comps
    }

    instances_order = prov_b["instances_used"]

    # -----------------------------------------------------------------------
    # Table 1: Classical Model Comparison across ALL 15 Instances
    # -----------------------------------------------------------------------
    t1_headers = [
        "Instance",
        "Category / Split",
        "Model / Baseline",
        "ORACLE?",
        "Obj Value",
        "Shipped (kg)",
        "Capped Dem%",
        "Raw Dem%",
        "Sup Util%",
        "Hi-Perish (kg)",
        "Overload (kg)",
        "UWDM PROXY",
        "Dist (km·kg)",
        "RT (s)",
    ]
    t1_rows: List[List[str]] = []

    for inst in instances_order:
        # Select core comparison baselines per instance
        candidates = [
            "lp_fixed_urgency_nominal",
            "lp_weather_full",
            "lp_weather_full_heatwave_forecast",
            "binary_capacity_constrained_nominal",
            "binary_capacity_constrained_weather",
            "binary_capacity_constrained_heatwave_forecast",
            "binary_separable_nominal",
            "greedy_nearest_recipient",
            "greedy_expiry_priority",
        ]
        for b in candidates:
            key = (inst, b)
            if key not in by_ib:
                continue
            r = by_ib[key]
            ora_str = "ORACLE*" if r["is_oracle"] else "No"
            t1_rows.append([
                f"`{inst}`",
                f"{r['category']} ({r['evaluation_split']})",
                f"`{b}`",
                ora_str,
                _fmt_num(r["objective_value"], 2),
                _fmt_num(r["total_shipped_kg"], 1),
                f"{_fmt_num(r['demand_satisfaction_pct'], 1)}%",
                f"{_fmt_num(r['raw_shipped_pct_of_demand'], 1)}%",
                f"{_fmt_num(r['supply_utilization_pct'], 1)}%",
                _fmt_num(r["high_perishable_kg_allocated"], 1),
                _fmt_num(r["ngo_overload_kg"], 1),
                _fmt_num(r["urgency_weighted_mass_PROXY"], 2),
                _fmt_num(r["distance_weighted_allocation_km_kg"], 1),
                _fmt_num(r["runtime_sec"], 4),
            ])

    # -----------------------------------------------------------------------
    # Table 2: Weather Urgency & Transit Ablation across ALL 15 Instances
    # -----------------------------------------------------------------------
    t2_headers = [
        "Instance",
        "Baseline",
        "Weather (spoil, trans)",
        "ORACLE?",
        "LP Obj",
        "Shipped (kg)",
        "Hi-Perish (kg)",
        "All-Perish (kg)",
        "UWDM PROXY",
        "Dist (km·kg)",
        "L1 Δ vs Fixed (kg)",
    ]
    t2_rows: List[List[str]] = []

    for inst in instances_order:
        inst_raws = [r for r in raw_results if r["instance"] == inst and r["baseline"].startswith("lp_")]
        for r in inst_raws:
            b = r["baseline"]
            wp = r.get("weather_params")
            if wp:
                w_str = f"({wp['spoilage_multiplier']:.2f}, {wp['transit_delay_multiplier']:.2f})"
            else:
                w_str = "(1.00, 1.00)"
            ora_str = "ORACLE*" if r["is_oracle"] else "No"
            comp = comp_by_ib.get((inst, b))
            l1_str = _fmt_num(comp["allocation_l1_diff_kg"], 1) if comp else ("0.0" if b == "lp_fixed_urgency_nominal" else "—")
            t2_rows.append([
                f"`{inst}`",
                f"`{b}`",
                w_str,
                ora_str,
                _fmt_num(r["objective_value"], 2),
                _fmt_num(r["total_shipped_kg"], 1),
                _fmt_num(r["high_perishable_kg_allocated"], 1),
                _fmt_num(r["all_perishable_kg_allocated"], 1),
                _fmt_num(r["urgency_weighted_mass_PROXY"], 2),
                _fmt_num(r["distance_weighted_allocation_km_kg"], 1),
                l1_str,
            ])

    # -----------------------------------------------------------------------
    # Table 3: Paired Forecast-vs-Oracle Evaluation under Realized ERA5
    # -----------------------------------------------------------------------
    t3_headers = [
        "Pair ID",
        "Forecast (T, RH, P) -> (spoil, trans)",
        "Realized ERA5* (T, RH, P) -> (spoil, trans)",
        "Policy",
        "ORACLE?",
        "Realized LP Obj",
        "Regret vs Oracle",
        "Gain vs Fixed",
        "Realized UWDM PROXY",
        "Shipped (kg)",
        "L1 Δ vs Fixed (kg)",
        "L1 Δ vs Oracle (kg)",
        "Pair Verdict",
    ]
    t3_rows: List[List[str]] = []

    for pe in paired:
        fw = pe["forecast_weather"]
        ow = pe["realized_oracle_weather"]
        fw_str = f"({fw['temp_c']}°C, {fw['humidity_pct']}%, {fw['rainfall_mm']}mm) -> ({fw['spoilage_multiplier']}, {fw['transit_delay_multiplier']})"
        ow_str = f"({ow['temp_c']}°C, {ow['humidity_pct']}%, {ow['rainfall_mm']}mm) -> ({ow['spoilage_multiplier']}, {ow['transit_delay_multiplier']})"
        for pol in pe["policies_evaluated_under_realized_weather"]:
            ora_str = "ORACLE*" if pol["is_oracle"] else "No"
            t3_rows.append([
                f"`{pe['pair_id']}`",
                fw_str,
                ow_str,
                f"`{pol['policy']}`",
                ora_str,
                _fmt_num(pol["realized_lp_objective"], 2),
                _fmt_num(pol["regret_vs_oracle_lp_obj"], 2),
                f"{pol['gain_vs_fixed_urgency_lp_obj']:+.2f}",
                _fmt_num(pol["realized_urgency_weighted_mass_PROXY"], 2),
                _fmt_num(pol["total_shipped_kg"], 1),
                _fmt_num(pol["allocation_l1_diff_kg_vs_fixed"], 1),
                _fmt_num(pol["allocation_l1_diff_kg_vs_oracle"], 1),
                f"`{pe['verdict']}`",
            ])

    # -----------------------------------------------------------------------
    # Table 4: 13-Qubit Capacity-QUBO & Genuine QAOA Results
    # -----------------------------------------------------------------------
    prov_q = qubo_data["provenance"]
    qc = qubo_data["qubo_construction"]
    enum = qubo_data["enumeration"]
    qaoa = qubo_data["qaoa"]
    p1 = qaoa["p1_seed42"]
    p2 = qaoa["p2_seed42"]
    mv = qc["matrix_and_ising_verification"]

    t4_headers = [
        "Method / Configuration",
        "Qubits / States",
        "QUBO Energy (GS / Mean)",
        "Utility U (Sol / Best Feas)",
        "Shipped (kg)",
        "Overload (kg)",
        "Top-1 / Sol Feas?",
        "GS Prob (shots / sv)",
        "Feas Prob (shots / sv)",
        "AR (top1 / mean_all / best_feas)",
        "RT (s)",
        "Notes / Multi-Seed Range",
    ]
    t4_rows: List[List[str]] = []
    for qr in qubo_rows:
        q_str = f"{qr['n_qubits']} / {qr['n_states']}" if qr["n_qubits"] != "" else "—"
        e_str = _fmt_num(qr["qubo_energy"], 4) if qr["qubo_energy"] != "" else "—"
        u_str = _fmt_num(qr["original_utility"], 4) if qr["original_utility"] != "" else "—"
        s_str = _fmt_num(qr["total_shipped_kg"], 1) if qr["total_shipped_kg"] != "" else "—"
        o_str = _fmt_num(qr["ngo_overload_kg"], 1) if qr["ngo_overload_kg"] != "" else "—"
        f_str = _fmt_bool(qr["is_feasible"]) if qr["is_feasible"] != "" else "—"
        if qr["ground_state_prob_shots"] != "":
            gs_str = f"{qr['ground_state_prob_shots']:.5f} / {qr['ground_state_prob_sv']:.6f}"
        else:
            gs_str = "—"
        if qr["feasible_state_prob_shots"] != "":
            fp_str = f"{qr['feasible_state_prob_shots']:.5f} / {qr['feasible_state_prob_sv']:.6f}"
        else:
            fp_str = "—"
        ar_parts = [
            _fmt_num(qr["ar_top1"], 4) if qr["ar_top1"] != "" else "—",
            _fmt_num(qr["ar_mean_all_shots"], 4) if qr["ar_mean_all_shots"] != "" else "—",
            _fmt_num(qr["ar_best_measured_feasible"], 4) if qr["ar_best_measured_feasible"] != "" else "—",
        ]
        ar_str = " / ".join(ar_parts)
        rt_str = _fmt_num(qr["runtime_sec"], 4) if qr["runtime_sec"] != "" else "—"
        t4_rows.append([
            qr["method_label"],
            q_str,
            e_str,
            u_str,
            s_str,
            o_str,
            f_str,
            gs_str,
            fp_str,
            ar_str,
            rt_str,
            str(qr["range_or_notes"]),
        ])

    # Assemble Markdown document
    md_parts = [
        "# SproutQ SANKET 2026 — Summary Results Tables",
        "",
        "- **Generated programmatically by**: `sanket_2026/scripts/04_export_summary_tables.py`",
        f"- **Classical Baselines Source**: `sanket_2026/results/02_classical_baselines.json` (`run_utc`: `{prov_b['run_utc']}`, `{len(raw_results)}` rows across `{len(instances_order)}` instances)",
        f"- **QUBO Verification Source**: `sanket_2026/results/03_qubo_verification.json` (`run_utc`: `{prov_q['run_utc']}`, Qiskit `{prov_q['qiskit_version']}` / Aer `{prov_q['qiskit_aer_version']}`)",
        "",
        "> **Methodological Notices**:",
        "> 1. **\\*ORACLE runs (`is_oracle=True`)**: Marked `ORACLE*` — use ERA5 reanalysis meteorological values that are **UNAVAILABLE AT DECISION TIME** and serve strictly as post-event hindsight references.",
        "> 2. **`UWDM PROXY` (`urgency_weighted_mass_PROXY`)**: Heuristic priority-weighted mass proxy computed from `classical_solver.calculate_edge_weights(..., weather=policy_or_eval_weather)['urgency']`. It is **NOT** a measurement of avoided food spoilage, CO2 reduction, or completed real-world deliveries.",
        "> 3. **Continuous LP vs Binary Objective Scales**: Continuous LP maximizes `w_demand*kg + w_urgency*urgency*prio*kg - w_cost*0.1*dist*transit*kg` with fractional splitting and vehicle fleet cap against `min(demand, storage_capacity)`; atomic binary models maximize `w_demand*(quantity_kg/100) + w_urgency*urgency*prio - w_cost*0.1*dist*transit` per whole source. Compare shipped kg, capped demand satisfaction, and NGO overload alongside objective values.",
        "",
        f"## Table 1: Classical Model Comparison Across All {len(instances_order)} Instances (Canonical, Cat 2 Pune 4×4 & 12×16 + Delaware 10×10, Cat 3 Synthetic)",
        "",
        _render_md_table(t1_headers, t1_rows),
        "",
        f"_Table 1 row count: {len(t1_rows)} rows. `Capped Dem%` = `sum_j min(demand_j, recv_j) / total_demand * 100`; `Raw Dem%` = `total_shipped_kg / total_demand * 100`; `Overload (kg)` = `sum_j max(0, recv_j - storage_capacity_j)`. Simulated allocations are solver outputs, not completed deliveries._",
        "",
        "## Table 2: Weather Urgency & Transit Friction Ablation (Continuous LP)",
        "",
        _render_md_table(t2_headers, t2_rows),
        "",
        f"_Table 2 row count: {len(t2_rows)} rows. `lp_weather_urgency_only*` holds `transit_delay_multiplier=1.00` fixed so only biological spoilage urgency varies relative to `lp_fixed_urgency_nominal`. `ORACLE*` rows use ERA5 reanalysis unavailable at decision time._",
        "",
        "## Table 3: Paired Forecast-vs-Oracle Evaluation Under Realized ERA5 Weather",
        "",
        _render_md_table(t3_headers, t3_rows),
        "",
        f"_Table 3 row count: {len(t3_rows)} rows across {len(paired)} forecast/oracle pairs. Every candidate policy's allocation is evaluated under the identical realized ERA5 weather weights (`calculate_edge_weights(..., weather=realized_weather)`). `oracle_full` (`ORACLE*`) is unavailable at decision time._",
        "",
        f"## Table 4: {prov_q['n_variables']}-Qubit Capacity-QUBO Exact Enumeration, CBC Agreement & Genuine QAOA (`p={p1['p_layers']}, {p2['p_layers']}`)",
        "",
        f"- **Instance**: `{prov_q['instance_used']}` (`{prov_q['n_sources']}` sources × `{prov_q['n_ngos']}` NGOs, unit=`{prov_q['qubo_unit_kg']} kg`, `P1={prov_q['penalty_P1_exclusivity']}`, `P2={prov_q['penalty_P2_capacity']}` > `max|w_ij|={qc['max_abs_w_ij']}`, `const_offset={qc['constant_offset']}`, Ising `{qc['ising_num_paulis']}` Paulis, Ising offset `{qc['ising_offset']:.4f}`)",
        f"- **Matrix & Ising Verification (`2^{prov_q['n_variables']} = {prov_q['n_states_enumerated']}` states)**: `max_diff_sym_vs_poly={mv['max_diff_sym_vs_poly']:.2e}`, `max_diff_ising_vs_poly={mv['max_diff_ising_vs_poly']:.2e}`, `all_8192_verified_to_1e9={mv['all_8192_verified_to_1e9']}`, manual circuit fidelity vs `QAOAAnsatz` = `{mv['manual_qaoa_vs_qiskit_ansatz_fidelity']}`.",
        f"- **Exact Feasibility Space**: `{enum['n_qubo_feasible_states']}/{prov_q['n_states_enumerated']}` QUBO-feasible states (`{100.0*enum['n_qubo_feasible_states']/prov_q['n_states_enumerated']:.4f}%`), `{enum['n_x_feasible_assignments']}/{2**prov_q['n_assignment_variables']}` assignment-feasible vectors, `ground_E={enum['ground_state_energy']}` (`U={enum['ground_state_original_utility']}`), `worst_feasible_E={enum['worst_feasible_energy']}`, `lowest_infeasible_E={enum['lowest_infeasible_energy']}` (`gap={enum['feasibility_energy_gap']}`).",
        "",
        _render_md_table(t4_headers, t4_rows),
        "",
        f"_Table 4 row count: {len(t4_rows)} rows. For QAOA rows, `QUBO Energy (GS / Mean)` and `Top-1 / Sol Feas?` reflect the full shot distribution / top-1 most frequent bitstring (unfiltered shallow QAOA concentrates probability on infeasible low-slack states), whereas `Utility U`, `Shipped (kg)`, and `Overload (kg)` reflect the best measured QUBO-feasible state. Honest shallow-depth QAOA behavior: `p={p1['p_layers']} (seed={p1['seed']})` ground-state probability = `{p1['ground_state_probability_shots']}` (`sv={p1['ground_state_probability_statevector']}`), `p={p2['p_layers']} (seed={p2['seed']})` ground-state probability = `{p2['ground_state_probability_shots']}` (`sv={p2['ground_state_probability_statevector']}`, `feas_prob={p2['feasible_subspace_probability_shots']}` ~`{p2['feasible_subspace_probability_shots']/(enum['n_qubo_feasible_states']/prov_q['n_states_enumerated']):.1f}x` uniform `{enum['n_qubo_feasible_states']}/{prov_q['n_states_enumerated']}`)._",
        "",
    ]

    with open(out_md, "w", encoding="utf-8") as f:
        f.write("\n".join(md_parts))

    counts = {
        "table1_rows": len(t1_rows),
        "table2_rows": len(t2_rows),
        "table3_rows": len(t3_rows),
        "table4_rows": len(t4_rows),
    }
    print(f"Wrote Markdown tables -> {out_md} ({counts})")
    return counts


def main():
    with open(_BASELINES_JSON, "r", encoding="utf-8") as f:
        baselines_data = json.load(f)
    with open(_QUBO_JSON, "r", encoding="utf-8") as f:
        qubo_data = json.load(f)

    demands = _load_instance_demands(baselines_data["provenance"]["instances_used"])
    enriched_rows = export_classical_csv(baselines_data, demands)
    qubo_rows = export_qubo_csv(qubo_data, baselines_data)
    counts = export_markdown_tables(baselines_data, enriched_rows, qubo_data, qubo_rows)
    return counts


if __name__ == "__main__":
    main()
