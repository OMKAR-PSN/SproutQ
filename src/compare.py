"""
Runs all three solvers on the SAME small instance and prints a comparison
table. This is the core "quantum vs classical" evidence for your demo/judging.

  1. Classical ILP (continuous kg-splitting)   -- classical_solver.py
  2. Exact binary brute force (ground truth)    -- quantum_solver.py
  3. QAOA (simulated quantum)                   -- quantum_solver.py

Note: (1) and (2)/(3) solve slightly different problem formulations
(continuous split vs. binary one-NGO-per-source) -- see quantum_solver.py
docstring for why. The important comparison is (2) vs (3): does QAOA
recover the true optimum of the SAME QUBO, and how does its runtime scale.
"""
import json
import sys
import os

_src_dir = os.path.dirname(os.path.abspath(__file__))
if _src_dir not in sys.path:
    sys.path.insert(0, _src_dir)

from classical_solver import load_instance, solve as solve_classical
from quantum_solver import build_qubo, solve_qaoa, solve_exact_binary, decode_result


def _resolve_instance_path(path=None):
    if path and os.path.exists(path):
        return path
    candidates = [
        path,
        os.path.join(_src_dir, "..", "data", "instance_4x4.json"),
        os.path.join("data", "instance_4x4.json"),
        os.path.join("..", "data", "instance_4x4.json"),
    ]
    for c in candidates:
        if c and os.path.exists(c):
            return c
    return path or "data/instance_4x4.json"


def run(instance_path=None, weather=None):
    resolved_path = _resolve_instance_path(instance_path)
    inst = load_instance(resolved_path)

    print("=" * 60)
    print("1. CLASSICAL ILP (continuous kg allocation, PuLP/CBC)")
    print("=" * 60)
    classical_result = solve_classical(inst, weather=weather)
    print(f"Status: {classical_result['status']}")
    print(f"Objective: {classical_result['objective_value']}")
    print(f"Runtime: {classical_result['runtime_sec']}s")
    print(f"Demand satisfaction: {classical_result['demand_satisfaction_pct']}%")
    print(f"Assignments: {len(classical_result['assignments'])} shipments")

    print()
    print("=" * 60)
    print("2. EXACT BINARY (brute force ground truth for the QUBO)")
    print("=" * 60)
    qp, var_names = build_qubo(inst, weather=weather)
    n_qubits = qp.get_num_binary_vars()
    print(f"Qubits required: {n_qubits}")
    exact = solve_exact_binary(qp)
    print(f"Objective: {exact['objective_value']}")
    print(f"Runtime: {exact['runtime_sec']}s")

    print()
    print("=" * 60)
    print("3. QAOA (simulated quantum optimization, Qiskit)")
    print("=" * 60)
    qaoa_result, qaoa_runtime = solve_qaoa(qp)
    qaoa_assignments = decode_result(qaoa_result, var_names, inst)
    # Qiskit MinimumEigenOptimizer flips the sign for maximize problems
    qaoa_true_value = -qaoa_result.fval if qaoa_result.fval < 0 else qaoa_result.fval
    
    print(f"Objective: {qaoa_true_value:.2f}")
    print(f"Runtime: {qaoa_runtime:.2f}s")
    print(f"Assignments: {qaoa_assignments}")

    gap = 100 * (exact['objective_value'] - qaoa_true_value) / abs(exact['objective_value']) \
        if exact['objective_value'] else 0

    print()
    print("=" * 60)
    print("SUMMARY")
    print("=" * 60)
    summary = {
        "n_qubits": n_qubits,
        "exact_optimum": exact['objective_value'],
        "qaoa_result": round(qaoa_true_value, 2),
        "optimality_gap_pct": round(gap, 2),
        "exact_runtime_sec": exact['runtime_sec'],
        "qaoa_runtime_sec": round(qaoa_runtime, 4),
        "classical_ilp_runtime_sec": classical_result['runtime_sec'],
    }
    print(json.dumps(summary, indent=2))
    return summary


if __name__ == "__main__":
    path = sys.argv[1] if len(sys.argv) > 1 else None
    run(path)

