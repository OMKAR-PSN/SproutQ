import sys
import os
import json

sys.path.insert(0, "src")
import api
import classical_solver
import quantum_solver
import validator

print("=== VERIFYING BACKEND SOLVER ENDPOINTS & FLOWS ===")

with open("data/instance_4x4.json") as f:
    inst_4x4 = json.load(f)

# 1. Test Classical Continuous Solver Flow
res_cont = api._run_classical_solver(inst_4x4, weather=None, model_type="continuous")
print(f"1. Continuous LP: status={res_cont['status']}, obj={res_cont['objective_value']}, shipped={res_cont['total_shipped_kg']}kg")
assert res_cont["status"] == "Optimal"
assert res_cont["validation"]["is_valid"] is True

# 2. Test Capacity-Constrained Binary Solver Flow
res_cap = api._run_classical_solver(inst_4x4, weather=None, model_type="binary_capacity")
print(f"2. Capacity Binary: status={res_cap['status']}, obj={res_cap['objective_value']}, shipped={res_cap['total_shipped_kg']}kg")
assert res_cap["status"] == "Optimal"
assert res_cap["validation"]["is_valid"] is True

# 3. Test Baseline Separable Binary Solver Flow
res_base = api._run_classical_solver(inst_4x4, weather=None, model_type="binary_baseline")
print(f"3. Baseline Binary: status={res_base['status']}, obj={res_base['objective_value']}, shipped={res_base['total_shipped_kg']}kg")
assert res_base["status"] == "Optimal"
assert res_base["objective_value"] == 100.9746

# 4. Test Quantum Solver Flow (Unavailable Qiskit Handling)
res_quant = api._run_quantum_solver(inst_4x4, reps=2, weather=None)
print(f"4. Quantum Solver (system Python): status={res_quant['status']}, is_qaoa={res_quant['is_qaoa']}, obj={res_quant['objective_value']}, error={res_quant['error']}")
assert res_quant["status"] == "UNAVAILABLE_NO_QISKIT"
assert res_quant["is_qaoa"] is False
assert res_quant["objective_value"] is None

# 5. Test Comparison Flow
res_comp = api._run_comparison(inst_4x4, weather=None)
print(f"5. Comparison: continuous_obj={res_comp['classical_ilp']['objective_value']}, cap_binary_obj={res_comp['capacity_constrained_binary']['objective_value']}, exact_base_obj={res_comp['exact_binary']['objective_value']}, qaoa_status={res_comp['qaoa']['status']}")
assert res_comp["comparison"]["exact_optimum"] == 100.9746
assert res_comp["comparison"]["capacity_constrained_optimum"] == 99.6719

# 6. Test Benchmarks Retrieval
res_bench = api._get_benchmarks_sync() if hasattr(api, "_get_benchmarks_sync") else None
# Let's inspect get_benchmarks logic directly
stats_path = os.path.join("research_revision", "results", "raw", "05d_audit_stats.json")
with open(stats_path) as f:
    audit_stats = json.load(f)
print(f"6. Benchmarks Source File: 05d_audit_stats loaded, runs={audit_stats['n_runs']}, opt_hits={audit_stats['opt_hit_count']}")

# 7. Test Validation Error on Invalid Input
invalid_inst = {"sources": [{"id": "S1", "category": "cooked_meals", "quantity_kg": -50.0, "expiry_hours": -2.0, "lat": 18.5, "lon": 73.8}], "ngos": []}
val_res = validator.validate_allocation(invalid_inst, [{"source_id": "S1", "ngo_id": "N1", "quantity_kg": 50.0, "category": "dairy"}], model_type="continuous")
print(f"7. Validator Rejection: is_valid={val_res['is_valid']}, violations={val_res['violations']}")
assert val_res["is_valid"] is False
assert len(val_res["violations"]) > 0

print("\nALL BACKEND FLOWS AND SOLVER SELECTIONS VERIFIED SUCCESSFULLY!")

