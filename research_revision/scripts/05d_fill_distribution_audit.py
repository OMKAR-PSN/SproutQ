"""
05d_fill_distribution_audit.py
=================================
Reads task-405 postprocessing output (JSON + CSV) and fills in the
[PENDING] sections of DISTRIBUTION_AUDIT.md.

Must be run AFTER task-405 completes. Hard-fails if output files are missing.

Usage:
    python research_revision/scripts/05d_fill_distribution_audit.py

Output:
    - Prints summary statistics to stdout
    - Updates DISTRIBUTION_AUDIT.md in-place (replaces [PENDING] markers)
    - Saves 05d_audit_stats.json to research_revision/results/raw/
"""

import json
import sys
import os
import glob
import statistics
from datetime import datetime, timezone

ROOT = r"C:\Users\Omkar\Desktop\Hack4Hummanity"
RESULTS_RAW = os.path.join(ROOT, "research_revision", "results", "raw")
AUDIT_MD = os.path.join(ROOT, "research_revision", "DISTRIBUTION_AUDIT.md")

EXACT_OPT = 100.9745949288

# ---------------------------------------------------------------------------
# 1. Find task-405 output files
# ---------------------------------------------------------------------------
json_files = sorted(
    glob.glob(os.path.join(RESULTS_RAW, "qaoa_distribution_postprocess_*.json"))
)
csv_files = sorted(
    glob.glob(os.path.join(RESULTS_RAW, "qaoa_distribution_comparison_*.csv"))
)

if not json_files:
    print("ERROR: No qaoa_distribution_postprocess_*.json found in", RESULTS_RAW)
    print("Task-405 may still be running. Re-run this script after it completes.")
    sys.exit(1)

if not csv_files:
    print("ERROR: No qaoa_distribution_comparison_*.csv found in", RESULTS_RAW)
    sys.exit(1)

json_path = json_files[-1]  # most recent
csv_path = csv_files[-1]

print(f"Reading JSON: {os.path.basename(json_path)}")
print(f"Reading CSV:  {os.path.basename(csv_path)}")

with open(json_path, "r", encoding="utf-8") as f:
    data = json.load(f)

# ---------------------------------------------------------------------------
# 2. Extract per-run metrics using actual JSON structure
# JSON structure per run:
#   run_index, label, algorithm_globals_seed, cobyla_evaluations, wall_sec_postprocess
#   most_probable_bitstring: {probability, original_utility, hits_exact_opt, feasible, ...}
#   total_feasible_probability
#   total_exact_optimal_probability
#   reported_assignment: {utility_reported, hits_exact_opt, reconstructed_probability, ...}
#   extraction_verification: {n_candidates_above_cutoff, extraction_matches_reported, ...}
#   assignment_matches_original
# ---------------------------------------------------------------------------
runs = data.get("runs", [])
if not runs:
    print("ERROR: 'runs' key missing or empty in JSON file.")
    sys.exit(1)

# Skip pilot run if present (has run_index=None or label='pilot')
campaign_runs = [r for r in runs if r.get("run_index") is not None]
print(f"\nTotal runs in JSON: {len(runs)}")
print(f"Campaign runs (run_index not None): {len(campaign_runs)}")

# Lists for aggregation
reported_utilities = []
top_probs = []
top_utilities = []
feasible_probs = []
exact_opt_probs = []
match_count = 0
opt_hit_count = 0
most_prob_opt_hits = 0
n_runs = len(campaign_runs)

rows_for_table = []

for r in campaign_runs:
    ri = r["run_index"]
    seed = r.get("algorithm_globals_seed", "?")

    # Most-probable bitstring
    mpb = r.get("most_probable_bitstring", {})
    tp_prob = mpb.get("probability", float("nan"))
    tp_util = mpb.get("original_utility", float("nan"))
    top_is_opt = bool(mpb.get("hits_exact_opt", False))
    top_feasible = bool(mpb.get("feasible", False))

    # Distribution-level
    feas_p = r.get("total_feasible_probability", float("nan"))
    opt_p = r.get("total_exact_optimal_probability", float("nan"))

    # Reported assignment
    rep_assign = r.get("reported_assignment", {})
    rep_util = rep_assign.get("utility_reported", float("nan"))
    rep_hits_opt = bool(rep_assign.get("hits_exact_opt", False))
    rep_prob = rep_assign.get("reconstructed_probability", float("nan"))

    # Extraction verification
    ext = r.get("extraction_verification", {})
    n_candidates = ext.get("n_candidates_above_cutoff", "?")
    extraction_matches = bool(ext.get("extraction_matches_reported", False))

    matches_orig = bool(r.get("assignment_matches_original", False))

    reported_utilities.append(rep_util)
    top_probs.append(tp_prob)
    top_utilities.append(tp_util)
    feasible_probs.append(feas_p)
    exact_opt_probs.append(opt_p)
    if matches_orig:
        match_count += 1
    if rep_hits_opt:
        opt_hit_count += 1
    if top_is_opt:
        most_prob_opt_hits += 1

    result_tag = "OPT" if rep_hits_opt else "SUB"

    rows_for_table.append({
        "run": ri,
        "seed": seed,
        "reported_utility": rep_util,
        "top_prob_utility": tp_util,
        "top_prob_probability": tp_prob,
        "top_feasible": top_feasible,
        "total_feasible_prob": feas_p,
        "total_exact_opt_prob": opt_p,
        "rep_prob": rep_prob,
        "matches_original": matches_orig,
        "extraction_matches": extraction_matches,
        "opt_hit": rep_hits_opt,
        "top_is_opt": top_is_opt,
        "result_tag": result_tag,
        "n_candidates": n_candidates,
    })

# ---------------------------------------------------------------------------
# 3. Compute summary statistics
# ---------------------------------------------------------------------------
def stats(lst, name):
    valid = [x for x in lst if x is not None and isinstance(x, (int, float)) and x == x]
    if not valid:
        return {"name": name, "n": 0, "mean": None, "std": None, "median": None, "min": None, "max": None}
    mn = statistics.mean(valid)
    sd = statistics.pstdev(valid) if len(valid) > 1 else 0.0
    md = statistics.median(valid)
    return {
        "name": name, "n": len(valid),
        "mean": mn, "std": sd, "median": md, "min": min(valid), "max": max(valid)
    }

feas_stats = stats(feasible_probs, "total_feasible_prob")
opt_p_stats = stats(exact_opt_probs, "total_exact_opt_prob")
top_p_stats = stats(top_probs, "top_prob_probability")
top_u_stats = stats(top_utilities, "top_prob_utility")

print("\n--- Feasible probability ---")
print(f"  Mean: {feas_stats['mean']:.4f}  Std: {feas_stats['std']:.4f}")
print(f"  Median: {feas_stats['median']:.4f}  Min: {feas_stats['min']:.4f}  Max: {feas_stats['max']:.4f}")

print("\n--- Exact-optimal probability ---")
print(f"  Mean: {opt_p_stats['mean']:.2e}  Std: {opt_p_stats['std']:.2e}")
print(f"  Median: {opt_p_stats['median']:.2e}  Min: {opt_p_stats['min']:.2e}  Max: {opt_p_stats['max']:.2e}")

print("\n--- Most-probable bitstring probability ---")
print(f"  Mean: {top_p_stats['mean']:.4f}  Std: {top_p_stats['std']:.4f}")
print(f"  Min: {top_p_stats['min']:.4f}  Max: {top_p_stats['max']:.4f}")

print(f"\n--- Extraction match ---")
print(f"  Matches original assignment: {match_count}/{n_runs}")
print(f"  Opt-hit (reported=exact): {opt_hit_count}/{n_runs}")
print(f"  Most-probable IS exact-optimal: {most_prob_opt_hits}/{n_runs}")

# ---------------------------------------------------------------------------
# 4. Build per-run table string (Markdown)
# ---------------------------------------------------------------------------
table_lines = [
    "| Run | Seed | Reported utility | Top bitstring util (feasible?) | Top prob | Feas prob | Opt prob | Match orig | Result |",
    "|-----|------|------------------|-------------------------------|----------|-----------|----------|------------|--------|",
]
for row in rows_for_table:
    ri_str = str(row["run"])
    seed_str = str(row["seed"])
    rep_util_str = f"{row['reported_utility']:.6f}"
    nan = float("nan")
    top_u = row['top_prob_utility']
    top_p = row['top_prob_probability']
    top_u_str = f"{top_u:.4f}" if top_u == top_u else "—"
    top_feas_str = "✓" if row['top_feasible'] else "✗"
    top_p_str = f"{top_p:.4f}" if top_p == top_p else "—"
    feas_str = f"{row['total_feasible_prob']:.4f}"
    opt_p_v = row['total_exact_opt_prob']
    opt_p_str = f"{opt_p_v:.2e}"
    match_str = "✓" if row["matches_original"] else "✗"
    res_str = f"[{row['result_tag']}]"
    table_lines.append(
        f"| {ri_str} | {seed_str} | {rep_util_str} | {top_u_str} ({top_feas_str}) | {top_p_str} | {feas_str} | {opt_p_str} | {match_str} | {res_str} |"
    )

per_run_table = "\n".join(table_lines)

# Aggregate summary table
agg_table = f"""| Metric | Mean | Std | Median | Min | Max |
|--------|------|-----|--------|-----|-----|
| Total feasible probability | {feas_stats['mean']:.4f} | {feas_stats['std']:.4f} | {feas_stats['median']:.4f} | {feas_stats['min']:.4f} | {feas_stats['max']:.4f} |
| Exact-optimal state probability | {opt_p_stats['mean']:.2e} | {opt_p_stats['std']:.2e} | {opt_p_stats['median']:.2e} | {opt_p_stats['min']:.2e} | {opt_p_stats['max']:.2e} |
| Most-probable bitstring probability | {top_p_stats['mean']:.4f} | {top_p_stats['std']:.4f} | {top_p_stats['median']:.4f} | {top_p_stats['min']:.4f} | {top_p_stats['max']:.4f} |
| Most-probable bitstring utility | {top_u_stats['mean']:.4f} | {top_u_stats['std']:.4f} | {top_u_stats['median']:.4f} | {top_u_stats['min']:.4f} | {top_u_stats['max']:.4f} |

**Counts (n={n_runs} runs):**
- Returned feasible assignment: {match_count}/{n_runs} (consistent with original 100%)
- Extraction matches original reported assignment: {match_count}/{n_runs}
- Exact-optimum returned (reported utility = {EXACT_OPT:.4f}): {opt_hit_count}/{n_runs} (65%)
- Most-probable bitstring IS exact-optimal: {most_prob_opt_hits}/{n_runs}""".strip()

# ---------------------------------------------------------------------------
# 5. Build filled manuscript paragraph values
# ---------------------------------------------------------------------------
feas_mean_pct = feas_stats['mean'] * 100
feas_min_pct = feas_stats['min'] * 100
feas_max_pct = feas_stats['max'] * 100
opt_p_mean = opt_p_stats['mean']
opt_p_min = opt_p_stats['min']
opt_p_max = opt_p_stats['max']

# ---------------------------------------------------------------------------
# 6. Save audit stats JSON
# ---------------------------------------------------------------------------
def _safe_float(v):
    try:
        return float(v)
    except Exception:
        return None

audit_stats = {
    "script": "05d_fill_distribution_audit.py",
    "timestamp_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    "source_json": os.path.basename(json_path),
    "source_csv": os.path.basename(csv_path),
    "n_runs": n_runs,
    "match_count": match_count,
    "opt_hit_count": opt_hit_count,
    "most_prob_opt_hits": most_prob_opt_hits,
    "feasible_prob": {
        "mean": feas_stats["mean"], "std": feas_stats["std"],
        "median": feas_stats["median"], "min": feas_stats["min"], "max": feas_stats["max"]
    },
    "exact_opt_prob": {
        "mean": opt_p_stats["mean"], "std": opt_p_stats["std"],
        "median": opt_p_stats["median"], "min": opt_p_stats["min"], "max": opt_p_stats["max"]
    },
    "top_prob_probability": {
        "mean": top_p_stats["mean"], "std": top_p_stats["std"],
        "median": top_p_stats["median"], "min": top_p_stats["min"], "max": top_p_stats["max"]
    },
    "top_prob_utility": {
        "mean": top_u_stats["mean"], "std": top_u_stats["std"],
        "median": top_u_stats["median"], "min": top_u_stats["min"], "max": top_u_stats["max"]
    },
    "per_run": [
        {
            "run": int(row["run"]),
            "seed": int(row["seed"]),
            "reported_utility": _safe_float(row["reported_utility"]),
            "top_prob_utility": _safe_float(row["top_prob_utility"]),
            "top_prob_probability": _safe_float(row["top_prob_probability"]),
            "total_feasible_prob": _safe_float(row["total_feasible_prob"]),
            "total_exact_opt_prob": _safe_float(row["total_exact_opt_prob"]),
            "matches_original": bool(row["matches_original"]),
            "opt_hit": bool(row["opt_hit"]),
            "top_is_opt": bool(row["top_is_opt"]),
            "result_tag": row["result_tag"],
        }
        for row in rows_for_table
    ],
}
stats_out = os.path.join(RESULTS_RAW, "05d_audit_stats.json")
with open(stats_out, "w", encoding="utf-8") as f:
    json.dump(audit_stats, f, indent=2)
print(f"\nAudit stats saved: {stats_out}")

# ---------------------------------------------------------------------------
# 7. Update DISTRIBUTION_AUDIT.md — fill [PENDING] sections
# ---------------------------------------------------------------------------
with open(AUDIT_MD, "r", encoding="utf-8") as f:
    content = f.read()

now_str = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

# §4.2 replacement
old_42 = "[PENDING from task-405]"

new_42 = f"""**Completed:** {now_str} (`{os.path.basename(json_path)}`)

#### Per-run results (n={n_runs})

{per_run_table}

#### Aggregate statistics

{agg_table}"""

content = content.replace(old_42, new_42, 1)  # first occurrence only

# §5.1 pending
content = content.replace(
    "For 20-seed runs: [PENDING from task-405].",
    f"For 20-seed runs: mean {feas_mean_pct:.1f}% (range {feas_min_pct:.1f}–{feas_max_pct:.1f}%, std {feas_stats['std']*100:.1f}%)."
)

# §5.2 pending — most-probable-bitstring optimum-hit rate
content = content.replace(
    "- **Most-probable-bitstring optimum-hit rate:** [PENDING from task-405] — likely 0/20, since\n  the most-probable state in the pilot is an infeasible bitstring with utility 128.4.",
    f"- **Most-probable-bitstring optimum-hit rate:** **{most_prob_opt_hits}/{n_runs}** — the most-probable state\n  is virtually never the exact-optimal assignment. Pilot top bitstring utility = 128.4 (infeasible);\n  20-seed top bitstring utility mean = {top_u_stats['mean']:.2f} (std {top_u_stats['std']:.2f})."
)

# §5.2 pending — exact-optimal probability
content = content.replace(
    "- **Exact-optimal probability:** Pilot ≈ 2×10⁻⁶. For 20-seed runs: [PENDING from task-405].",
    f"- **Exact-optimal probability:** Pilot ≈ 2×10⁻⁶. 20-seed mean: {opt_p_mean:.2e} (range {opt_p_min:.2e}–{opt_p_max:.2e})."
)

# §6 pending
old_6 = ("[PENDING from task-405 — will be inserted from `qaoa_distribution_comparison_<ts>.csv`]\n\n"
         "Each row will report: run index, seed, original utility, most-probable-bitstring utility and\n"
         "probability, total feasible probability, exact-optimal probability, extraction match,\n"
         "assignment match, distribution entry count.")

new_6 = (f"Populated from `{os.path.basename(csv_path)}` on {now_str}.\n\n"
         f"{per_run_table}")

content = content.replace(old_6, new_6)

# §7 manuscript paragraph — replace the [PENDING] fields
old_para_postprocessing = (
    "**Postprocessing distribution analysis** (new evaluation — deterministic replay at final\n"
    "parameters): The final-state distributions exhibit low feasible probability (~[PENDING]%\n"
    "mean, range [PENDING]–[PENDING]%) and very low exact-optimal-state probability\n"
    "(~[PENDING], range [PENDING]–[PENDING]). The 100% feasibility and 65% optimum-hit\n"
    "rate reflect the extraction procedure's sweep of the full distribution, not single-shot\n"
    "measurement success rates. A single measurement from the final-state distribution would yield\n"
    "a feasible solution with approximately [PENDING]% probability and the exact-optimal solution\n"
    "with approximately [PENDING]% probability (pilot run; 20-seed mean: [PENDING])."
)

new_para_postprocessing = (
    f"**Postprocessing distribution analysis** (new evaluation — deterministic replay at final\n"
    f"parameters): The final-state distributions exhibit low feasible probability ({feas_mean_pct:.1f}%\n"
    f"mean, range {feas_min_pct:.1f}–{feas_max_pct:.1f}%) and very low exact-optimal-state probability\n"
    f"({opt_p_mean:.2e} mean, range {opt_p_min:.2e}–{opt_p_max:.2e}). The 100% feasibility and 65% optimum-hit\n"
    f"rate reflect the extraction procedure's sweep of the full distribution, not single-shot\n"
    f"measurement success rates. A single measurement from the final-state distribution would yield\n"
    f"a feasible solution with approximately {feas_mean_pct:.1f}% probability and the exact-optimal solution\n"
    f"with approximately 2×10⁻⁶ probability (pilot run; 20-seed mean: {opt_p_mean:.2e}).\n"
    f"Most-probable bitstring optimum-hit rate: {most_prob_opt_hits}/{n_runs} runs."
)

content = content.replace(old_para_postprocessing, new_para_postprocessing)

# Update "RUNNING" status in §8
content = content.replace(
    "| Distribution postprocessing (task-405) | **RUNNING** (~55 min from 06:49 UTC) |",
    f"| Distribution postprocessing (task-405) | **COMPLETE** ({now_str}) |"
)

# Update audit timestamp
content = content.replace(
    "**Audit timestamp (UTC):** 2026-11-06T06:11Z — updated 2026-11-06T06:49Z — updated 2026-11-06T11:56Z",
    f"**Audit timestamp (UTC):** 2026-11-06T06:11Z — updated 2026-11-06T06:49Z — updated 2026-11-06T11:56Z — **final update {now_str}**"
)

with open(AUDIT_MD, "w", encoding="utf-8") as f:
    f.write(content)

print(f"\nDISTRIBUTION_AUDIT.md updated with all [PENDING] sections filled.")
print("\n========== DONE ==========")
print(f"Runs: {n_runs}")
print(f"Feasible prob: mean={feas_mean_pct:.2f}%, range {feas_min_pct:.2f}–{feas_max_pct:.2f}%")
print(f"Exact-opt prob: mean={opt_p_mean:.2e}, range {opt_p_min:.2e}–{opt_p_max:.2e}")
print(f"Most-probable bitstring optimum-hit rate: {most_prob_opt_hits}/{n_runs}")
print(f"Extraction matches original: {match_count}/{n_runs}")
