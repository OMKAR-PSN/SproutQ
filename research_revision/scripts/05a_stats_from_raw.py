"""
05a_stats_from_raw.py  (v2 - correct field names)
Compute full-precision statistics from the 20-seed campaign raw JSON.
"""
import json
import statistics
from pathlib import Path

RAW_JSON = Path("research_revision/results/raw/qaoa_20seeds_20261105T111128Z.json")
EXACT_OPT = 100.974595
HIT_TOL = 0.001

with open(RAW_JSON) as f:
    data = json.load(f)

runs = data["runs"]
print(f"Total runs: {len(runs)}")
print()

records = []
for r in runs:
    hit = abs(r["reeval_obj"] - EXACT_OPT) < HIT_TOL
    records.append({
        "run": r["run_index"],
        "seed": r["algorithm_globals_seed"],
        "feasible": r["feasible"],
        "obj": r["reeval_obj"],
        "gap": r["optimality_gap_pct"],
        "evals": r["cobyla_evaluations"],
        "wall": r["wall_sec"],
        "hit": hit,
        "initial_point": r.get("initial_point", []),
    })

# print table header
print("Run  Seed  Feasible          Obj     Gap%  Evals        Wall(s)  Hit")
print("-" * 72)
for rec in records:
    hit_str = "YES" if rec["hit"] else "no "
    print(
        f"{rec['run']:>3}  {rec['seed']:>5}  {str(rec['feasible']):>8}"
        f"  {rec['obj']:>12.6f}  {rec['gap']:>7.4f}  {rec['evals']:>5}"
        f"  {rec['wall']:>13.3f}  {hit_str}"
    )

print()

objs   = [r["obj"]   for r in records]
gaps   = [r["gap"]   for r in records]
evs    = [r["evals"] for r in records]
walls  = [r["wall"]  for r in records]

def stats_line(lst, label, fmt):
    mn  = statistics.mean(lst)
    sd  = statistics.stdev(lst)
    med = statistics.median(lst)
    lo  = min(lst)
    hi  = max(lst)
    print(f"  {label}: mean={mn:{fmt}}, stdev={sd:{fmt}}, median={med:{fmt}}, min={lo:{fmt}}, max={hi:{fmt}}")
    return dict(mean=mn, stdev=sd, median=med, min=lo, max=hi)

print("=== ALL 20 RUNS ===")
s_obj   = stats_line(objs,  "Obj (utility)", ".6f")
s_gap   = stats_line(gaps,  "Gap %        ", ".4f")
s_evals = stats_line(evs,   "COBYLA evals ", ".2f")
s_wall  = stats_line(walls, "Wall time (s)", ".3f")
n_hits  = sum(1 for r in records if r["hit"])
n_infeas = sum(1 for r in records if not r["feasible"])
print(f"  Feasible: 20/20   Exact-optimum hits: {n_hits}/20   Infeasible: {n_infeas}/20")

print()
print("=== EXCLUDING RUN_INDEX 11 (anomalous wall time) ===")
rec11 = next((r for r in records if r["run"] == 11), None)
if rec11:
    print(f"  Run 11 wall_sec: {rec11['wall']:.3f} s, seed={rec11['seed']}, evals={rec11['evals']}, obj={rec11['obj']:.6f}")
    walls_excl = [r["wall"] for r in records if r["run"] != 11]
    s_wall_excl = stats_line(walls_excl, "Wall (excl 11)", ".3f")
    print(f"  User check ~154.35 s: computed mean = {statistics.mean(walls_excl):.3f} s")
else:
    print("  Run 11 not found")
    s_wall_excl = None

print()
print("=== ALL WALL TIMES (individual) ===")
for rec in records:
    marker = " <-- anomalous" if rec["run"] == 11 else ""
    print(f"  run {rec['run']:>2}: {rec['wall']:>10.3f} s{marker}")

out = {
    "source_file": str(RAW_JSON),
    "exact_optimum": EXACT_OPT,
    "hit_tolerance": HIT_TOL,
    "n_runs": 20,
    "n_feasible": 20 - n_infeas,
    "n_hits": n_hits,
    "n_infeasible": n_infeas,
    "all_20": {"obj": s_obj, "gap": s_gap, "evals": s_evals, "wall": s_wall},
    "excl_run11_wall": s_wall_excl,
    "per_run": records,
}
out_path = Path("research_revision/results/raw/qaoa_20seeds_statistics.json")
with open(out_path, "w") as f:
    json.dump(out, f, indent=2)
print(f"\nSaved: {out_path}")
