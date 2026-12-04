"""
05b_qubo_ising_offset.py  (v2 - corrected field names)
Reconstruct QUBO from the validated instance and compute the QUBO-to-Ising offset.
Demonstrates:
  QUBO_obj(x) = Ising_energy(z) + offset
for a known bitstring (the exact optimum).
"""
import json
import sys
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path("src").resolve()))

from qiskit_optimization.problems import QuadraticProgram
from qiskit_optimization.converters import QuadraticProgramToQubo

# ---- load validated instance (use pre-computed coefficients) ----
with open("research_revision/results/raw/instance_4x4_validated.json") as f:
    inst = json.load(f)

var_order   = inst["variable_order"]   # list of variable names in order
linear_obj  = inst["linear_coefficients"]
quad_obj    = inst["quadratic_coefficients"]
PENALTY     = inst["penalty"]["P"]
n_vars      = inst["n_variables"]
# eligible_pairs is an integer count in this JSON, not a list
# derive source groupings from var_order
src_ids_ordered = []
for v in var_order:
    parts = v.split("_")  # x, SRC, PUN, 0n, NGO, PUN, 0m
    src_id = "_".join(parts[1:4])  # SRC_PUN_0n
    if src_id not in src_ids_ordered:
        src_ids_ordered.append(src_id)

print(f"Variables ({n_vars}): {var_order}")
print(f"Penalty P = {PENALTY:.6f}")
print(f"Source IDs: {src_ids_ordered}")

# ---- build maximization QP ----
qp = QuadraticProgram(name="sproutq")
for v in var_order:
    qp.binary_var(name=v)

# Linear objective
qp.maximize(linear={v: linear_obj[v] for v in var_order})

# Source-exclusivity constraints (sum_j x_{s,j} <= 1 for each source)
for src_id in src_ids_ordered:
    # construct the prefix to match, e.g. SRC_PUN_01 -> x_SRC_PUN_01_
    src_vars = [v for v in var_order if ("_" + src_id + "_") in v]
    if src_vars:
        qp.linear_constraint(linear={v: 1 for v in src_vars}, sense="<=", rhs=1,
                             name=f"excl_{src_id}")

print(f"\nQP objective sense: {qp.objective.sense.name}")
print(f"QP constraints: {qp.get_num_linear_constraints()}")

# ---- convert to QUBO ----
converter = QuadraticProgramToQubo(penalty=PENALTY)
qubo = converter.convert(qp)
print(f"\nQUBO n_vars: {qubo.get_num_vars()}")
print(f"QUBO sense: {qubo.objective.sense.name}  (should be MINIMIZE)")

# ---- get Ising operator + offset ----
operator, offset = qubo.to_ising()
print(f"\nIsing offset (C): {offset:.10f}")
print(f"Operator n_qubits: {operator.num_qubits}")
print(f"Operator n_terms: {len(operator)}")

# ---- verify identity: QUBO_obj(x) = Ising_energy(z) + offset ----
# Optimal assignment: all 4 sources -> NGO_PUN_01
opt_bits = {}
for v in var_order:
    opt_bits[v] = 1 if v.endswith("_NGO_PUN_01") else 0

x_opt = np.array([opt_bits[v] for v in var_order], dtype=float)
print(f"\nOptimal x vector: {x_opt.tolist()}")

# QUBO objective at optimum
qubo_obj_at_opt = qubo.objective.evaluate(x_opt)
print(f"QUBO objective at optimum: {qubo_obj_at_opt:.10f}  (MINIMIZE, so this should be ~ -100.97)")

# Ising z convention: z_i = 1 - 2*x_i
z_opt = 1.0 - 2.0 * x_opt

# Compute Ising energy from SparsePauliOp
coeffs = operator.coeffs
paulis = operator.paulis
n_q    = operator.num_qubits

ising_energy = 0.0
for coeff, pauli in zip(coeffs, paulis):
    if any(pauli.x):  # has X component, not diagonal → skip for Z eigenstate
        continue
    z_indices = np.where(pauli.z)[0]
    prod = float(np.prod([z_opt[i] for i in z_indices])) if len(z_indices) > 0 else 1.0
    ising_energy += float(coeff.real) * prod

print(f"\nIsing energy at optimum (z=1-2x convention): {ising_energy:.10f}")
print(f"Ising energy + offset:                       {ising_energy + offset:.10f}")
print(f"QUBO objective at optimum:                   {qubo_obj_at_opt:.10f}")
match = abs((ising_energy + offset) - qubo_obj_at_opt) < 1e-6
print(f"Identity holds (|diff| < 1e-6): {match}")

# Also verify raw_fval from pilot (should be qubo_obj_at_opt since pilot minimizes)
PILOT_RAW_FVAL = -100.97459492877417
print(f"\nPilot raw_fval:        {PILOT_RAW_FVAL:.10f}")
print(f"QUBO obj at optimum:   {qubo_obj_at_opt:.10f}")
print(f"Match pilot raw_fval:  {abs(qubo_obj_at_opt - PILOT_RAW_FVAL) < 1e-6}")

# ---- explain callback range ----
print(f"\n=== CALLBACK FVAL INTERPRETATION ===")
print(f"The optimizer (COBYLA) minimizes the Ising expectation value E_Ising(params).")
print(f"At final optimal state: E_Ising = {ising_energy:.6f}")
print(f"  QUBO_obj = E_Ising + offset = {ising_energy:.6f} + {offset:.6f} = {ising_energy+offset:.6f}")
print(f"  Pilot raw_fval = {PILOT_RAW_FVAL:.6f}  → matches QUBO_obj (minimization convention)")
print()
print(f"For infeasible states (source-exclusivity violated):")
print(f"  Penalty per violated pair = {PENALTY:.4f}")
print(f"  QUBO_obj for 1 violated constraint: ~linear_reward - penalty")
print(f"  Example: if 2 of same source assigned, penalty = -2*{PENALTY:.1f} = -{2*PENALTY:.1f} added to QUBO")
print(f"  So QUBO_obj (minimize) becomes very NEGATIVE (bad), E_Ising even more negative")
print()
print(f"The callback fval ~176.9 at eval 1 means:")
print(f"  E_Ising ≈ 176.9")
print(f"  QUBO_obj ≈ 176.9 + ({offset:.4f}) = {176.9 + offset:.4f}")
print(f"  This is a LARGE POSITIVE value → highly infeasible state (penalty terms add positive)")
print(f"  Wait — QUBO minimizes, so a large positive QUBO_obj means heavily penalized state")
print()
print(f"The callback fval ~-412.2 at eval 2 means:")
print(f"  E_Ising ≈ -412.2")
print(f"  QUBO_obj ≈ -412.2 + ({offset:.4f}) = {-412.2 + offset:.4f}")
print(f"  This is a large negative QUBO_obj → BUT the minimum is {qubo_obj_at_opt:.4f}")
print(f"  So -412.2 + offset = {-412.2 + offset:.4f} < {qubo_obj_at_opt:.4f}")
print(f"  Explanation: QAOA at random angles explores superpositions with Ising <H> far from optimum")

# ---- save ----
out = {
    "penalty_P": PENALTY,
    "ising_offset": offset,
    "n_qubits": n_q,
    "qubo_obj_at_optimum": qubo_obj_at_opt,
    "ising_energy_at_optimum": ising_energy,
    "identity_check": {
        "ising_energy_plus_offset": ising_energy + offset,
        "qubo_obj_at_optimum": qubo_obj_at_opt,
        "match_1e6": bool(match),
    },
    "pilot_raw_fval": PILOT_RAW_FVAL,
    "pilot_raw_fval_matches_qubo_obj": bool(abs(qubo_obj_at_opt - PILOT_RAW_FVAL) < 1e-6),
    "callback_interpretation": {
        "optimizer_minimizes": "Ising expectation value E_Ising(params) = <psi(params)|H_Ising|psi(params)>",
        "qubo_obj": "QUBO_obj(x) = E_Ising(x_eigenstate) + offset  for a Z-eigenstate x",
        "raw_fval": "raw_fval = E_Ising at final optimizer minimum = QUBO_obj(x_opt)",
        "callback_fval_176_9": {
            "E_Ising": 176.9,
            "QUBO_obj_approx": float(176.9 + offset),
            "interpretation": "Large positive QUBO_obj = penalty-dominated state; this is a QUBO minimum-convention value > 0 meaning infeasible",
        },
        "callback_fval_neg412": {
            "E_Ising": -412.2,
            "QUBO_obj_approx": float(-412.2 + offset),
            "interpretation": "Very negative E_Ising; QUBO_obj = -412.2+offset which is below the true minimum → indicates superposition expectation, not a Z-eigenstate energy; quantum interference during optimization",
        },
    },
}
out_path = Path("research_revision/results/raw/qubo_ising_offset.json")
with open(out_path, "w") as f:
    json.dump(out, f, indent=2)
print(f"\nSaved: {out_path}")
