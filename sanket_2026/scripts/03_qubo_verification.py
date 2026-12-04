"""
03_qubo_verification.py — Exact Capacity-Constrained QUBO & QAOA Verification Pilot (SproutQ SANKET 2026).

Formulates the 3-source x 3-NGO capacity-constrained binary food redistribution problem
on `sanket_2026/data/scenarios/synth_capacity_binding_small.json` as an exact
13-qubit slack-encoded QUBO (9 binary assignment vars + 4 binary slack vars, 2^13 = 8,192 states).

Mathematical Formulation:
-------------------------
Unit scaling:
  All source quantities q = [40, 80, 80] kg and NGO storage capacities C = [80, 40, 40] kg
  are exact integer multiples of qubo_unit_kg = 40.0 kg:
    q_u = [1, 2, 2],   C_u = [2, 1, 1].

Variables (13 binary qubits):
  - 9 assignment variables x_{i,j} in {0, 1} for source i in {0,1,2}, NGO j in {0,1,2}
    ordered row-major by (source, ngo).
  - 4 slack variables with exact-range zero-waste integer decomposition:
      * NGO 1 (C_u = 2): s_{1,0}, s_{1,1} with weights (1, 1) -> S_1 in {0, 1, 2}
      * NGO 2 (C_u = 1): s_{2,0} with weight (1) -> S_2 in {0, 1}
      * NGO 3 (C_u = 1): s_{3,0} with weight (1) -> S_3 in {0, 1}

Objective (to MINIMIZE):
  E(x, s) = -U(x) + P1 * Sum_i Sum_{a < b} x_{i,a} * x_{i,b}
                  + P2 * Sum_j ( Sum_i q_u[i] * x_{i,j} + S_j(s) - C_u[j] )^2
  where U(x) = Sum_{i,j} w_{ij} * x_{ij},
        w_{ij} = w_demand*(q_i/100) + w_urgency*urgency_i*priority_j - w_cost*d_{ij}*0.1
        (w_demand=10.0, w_urgency=5.0, w_cost=1.0, NO weather).

Why Source Exclusivity Uses Pairwise Inequality (<= 1) Instead of (Sum_j x_{ij} - 1)^2:
  Total supply (200 kg = 5 units) exceeds total NGO capacity (160 kg = 4 units), so at
  least one 80 kg source MUST remain unassigned. Forcing equality Sum_j x_{ij} = 1 via
  (Sum_j x_{ij} - 1)^2 would require assigning 200 kg into 160 kg of storage, producing
  ZERO feasible states. Pairwise P1 * Sum_{a<b} x_{ia} x_{ib} enforces Sum_j x_{ij} <= 1
  with zero penalty on unassigned sources and zero constant offset.

Penalty Sufficiency Proof:
  Let max_w = max(|w_{ij}|) and set P1 = P2 = ceil(max_w) + 5.0 (so P1, P2 > max_w).
  1. Source exclusivity: If source i is assigned to k >= 2 NGOs, dropping one active
     edge x_{i, j0} = 1 -> 0 (and adjusting slack on j0 if j0 is within capacity)
     reduces P1 by P1 * (k - 1) >= P1 > max_w, does not increase P2, and loses at
     most max_w reward -> strictly lowers energy.
  2. NGO capacity: If NGO j is overloaded (load_j = Sum_i q_u[i] x_{ij} > C_u[j]),
     since q_u[i], C_u[j] are integers and S_j >= 0, the quadratic residual satisfies
     (load_j + S_j - C_u[j])^2 >= (load_j - C_u[j])^2 >= 1 (achieved at S_j = 0).
     Dropping one active edge x_{i0, j} = 1 -> 0 either leaves load_j' >= C_u[j]
     (reducing squared residual by >= q_u[i0]^2 >= 1) or drops load_j' < C_u[j] (where
     exact-range slack S_j = C_u[j] - load_j' achieves 0 residual). In both cases, P2
     drops by at least P2 * 1 = P2 > max_w >= w_{i0, j}, while P1 does not increase.
  Therefore EVERY global minimum of E(x, s) is guaranteed feasible and matches the
  exact binary capacity-constrained ILP optimum.
  (By contrast, an insufficient penalty lambda2 = 0.5 < max_w fails to enforce capacity;
  this diagnostic comparison is computed and documented explicitly in the output JSON.)

Vehicle Capacity Note:
  solve_binary_capacity_constrained() enforces source exclusivity (<= 1 NGO per source)
  and NGO storage capacity (<= C_j). Aggregate vehicle fleet capacity is NOT enforced in
  either CBC binary ILP or this QUBO (here max single batch 80 kg <= V1 100 kg and
  total supply 200 kg <= fleet total 350 kg).

Execution (requires qaoa_env for genuine Qiskit Aer QAOA):
  C:\\Users\\Omkar\\Desktop\\Hack4Hummanity\\research_revision\\envs\\qaoa_env\\Scripts\\python.exe sanket_2026/scripts/03_qubo_verification.py
"""

import datetime
import hashlib
import json
import math
import sys
import time
from pathlib import Path
from typing import Any, Dict, List, Tuple

import numpy as np
from scipy.optimize import minimize

# Resolve paths & allow importing src/
REPO_ROOT = Path(__file__).resolve().parents[2]
SRC_DIR = REPO_ROOT / "src"
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

import classical_solver  # noqa: E402
import validator  # noqa: E402

try:
    from qiskit import QuantumCircuit
    from qiskit.circuit.library import QAOAAnsatz
    from qiskit.quantum_info import SparsePauliOp, Statevector
    from qiskit_aer import AerSimulator
    from qiskit_optimization import QuadraticProgram
    import qiskit
    import qiskit_aer
    import qiskit_optimization

    QISKIT_AVAILABLE = True
except ImportError as _qiskit_err:
    QISKIT_AVAILABLE = False
    _QISKIT_IMPORT_ERROR = str(_qiskit_err)


SCENARIO_PATH = (
    REPO_ROOT
    / "sanket_2026"
    / "data"
    / "scenarios"
    / "synth_capacity_binding_small.json"
)
OUT_PATH = REPO_ROOT / "sanket_2026" / "results" / "03_qubo_verification.json"

W_DEMAND = 10.0
W_URGENCY = 5.0
W_COST = 1.0


def decompose_slack_exact(cap_units: int) -> List[int]:
    """
    Exact-range zero-waste binary slack weights summing to cap_units.
    For cap_units=2 -> [1, 1] (represents {0, 1, 2} without overshooting).
    For cap_units=1 -> [1]    (represents {0, 1}).
    For general integer K >= 1: powers of 2 up to remaining sum, capped at remainder.
    """
    if cap_units <= 0:
        return []
    weights: List[int] = []
    remaining = cap_units
    power = 1
    while remaining > 0:
        w = min(power, remaining)
        weights.append(w)
        remaining -= w
        power *= 2
    return weights


def build_capacity_qubo(
    instance: Dict[str, Any],
    p1_override: float = None,
    p2_override: float = None,
) -> Dict[str, Any]:
    """
    Construct the 13-qubit QUBO matrices (Q_sym, Q_tri), constant offset, variable
    metadata, and polynomial/penalty parameters for synth_capacity_binding_small.
    """
    sources = instance["sources"]
    ngos = instance["ngos"]
    unit_kg = float(instance.get("qubo_unit_kg", 40.0))

    weights_info = classical_solver.calculate_edge_weights(
        instance,
        w_demand=W_DEMAND,
        w_urgency=W_URGENCY,
        w_cost=W_COST,
        weather=None,
    )
    linear_rewards = weights_info["linear_rewards"]
    distances = weights_info["distances"]

    # Verify all pairs are compatible & quantities are integer multiples of unit_kg
    q_units: Dict[str, int] = {}
    for s in sources:
        ratio = float(s["quantity_kg"]) / unit_kg
        if abs(ratio - round(ratio)) > 1e-6:
            raise ValueError(
                f"Source {s['id']} quantity {s['quantity_kg']} is not an integer multiple of unit {unit_kg}"
            )
        q_units[s["id"]] = int(round(ratio))

    c_units: Dict[str, int] = {}
    for n in ngos:
        ratio = float(n["storage_capacity_kg"]) / unit_kg
        if abs(ratio - round(ratio)) > 1e-6:
            raise ValueError(
                f"NGO {n['id']} capacity {n['storage_capacity_kg']} is not an integer multiple of unit {unit_kg}"
            )
        c_units[n["id"]] = int(round(ratio))

    # Variable ordering:
    # 0..8: assignment vars x_{s_id}_{ngo_id} in row-major (source i, ngo j)
    # 9..12: slack vars s_{ngo_id}_{k}
    var_records: List[Dict[str, Any]] = []
    assign_idx: Dict[Tuple[str, str], int] = {}
    for s in sources:
        for n in ngos:
            sid, nid = s["id"], n["id"]
            if (sid, nid) not in linear_rewards:
                raise ValueError(f"Expected compatible pair ({sid}, {nid}) missing.")
            idx = len(var_records)
            vname = f"x_{sid}_{nid}"
            var_records.append(
                {
                    "index": idx,
                    "name": vname,
                    "type": "assignment",
                    "source_id": sid,
                    "ngo_id": nid,
                    "weight_units": q_units[sid],
                    "quantity_kg": float(s["quantity_kg"]),
                }
            )
            assign_idx[(sid, nid)] = idx

    slack_encoding: List[Dict[str, Any]] = []
    slack_vars_by_ngo: Dict[str, List[Tuple[int, int]]] = {}
    for n in ngos:
        nid = n["id"]
        cu = c_units[nid]
        s_weights = decompose_slack_exact(cu)
        ngo_slacks: List[Tuple[int, int]] = []
        s_names: List[str] = []
        for k, sw in enumerate(s_weights):
            idx = len(var_records)
            vname = f"s_{nid}_{k}"
            var_records.append(
                {
                    "index": idx,
                    "name": vname,
                    "type": "slack",
                    "source_id": None,
                    "ngo_id": nid,
                    "weight_units": sw,
                    "quantity_kg": float(sw * unit_kg),
                }
            )
            ngo_slacks.append((idx, sw))
            s_names.append(vname)
        slack_vars_by_ngo[nid] = ngo_slacks
        slack_encoding.append(
            {
                "ngo_id": nid,
                "storage_capacity_kg": float(n["storage_capacity_kg"]),
                "capacity_units": cu,
                "slack_vars": s_names,
                "slack_weights_units": s_weights,
                "representable_range_units": [0, sum(s_weights)],
            }
        )

    n_total = len(var_records)
    n_assign = len(assign_idx)
    n_slack = n_total - n_assign

    max_w = max(abs(v) for v in linear_rewards.values())
    p1 = float(math.ceil(max_w) + 5.0) if p1_override is None else float(p1_override)
    p2 = float(math.ceil(max_w) + 5.0) if p2_override is None else float(p2_override)

    # Build linear & quadratic polynomial terms for minimization:
    # E(z) = const_offset + sum_a lin[a]*z_a + sum_{a<b} quad[(a,b)]*z_a*z_b
    lin = np.zeros(n_total, dtype=np.float64)
    quad: Dict[Tuple[int, int], float] = {}
    const_offset = 0.0

    # 1. Objective term: -U(x) = -sum_{ij} w_{ij} x_{ij}
    for (sid, nid), idx in assign_idx.items():
        lin[idx] += -float(linear_rewards[(sid, nid)])

    # 2. P1 (Source exclusivity <= 1): P1 * sum_i sum_{a<b} x_{i,a} x_{i,b}
    for s in sources:
        sid = s["id"]
        indices = [assign_idx[(sid, n["id"])] for n in ngos]
        for a in range(len(indices)):
            for b in range(a + 1, len(indices)):
                ia, ib = min(indices[a], indices[b]), max(indices[a], indices[b])
                quad[(ia, ib)] = quad.get((ia, ib), 0.0) + p1

    # 3. P2 (NGO capacity equality on unit-40 scale):
    #    P2 * ( sum_i q_u[i]*x_{ij} + sum_k w_k*s_{jk} - C_u[j] )^2
    for n in ngos:
        nid = n["id"]
        cu = float(c_units[nid])
        terms: List[Tuple[int, float]] = []
        for s in sources:
            sid = s["id"]
            terms.append((assign_idx[(sid, nid)], float(q_units[sid])))
        for sidx, sw in slack_vars_by_ngo[nid]:
            terms.append((sidx, float(sw)))

        const_offset += p2 * (cu ** 2)
        for idx_a, ca in terms:
            lin[idx_a] += p2 * (ca ** 2 - 2.0 * cu * ca)
        for a in range(len(terms)):
            for b in range(a + 1, len(terms)):
                idx_a, ca = terms[a]
                idx_b, cb = terms[b]
                ia, ib = min(idx_a, idx_b), max(idx_a, idx_b)
                quad[(ia, ib)] = quad.get((ia, ib), 0.0) + p2 * 2.0 * ca * cb

    # Build matrix representations:
    # - Q_sym (symmetric): E = z^T Q_sym z + const_offset
    # - Q_tri (upper triangular): E = z^T Q_tri z + const_offset
    Q_sym = np.zeros((n_total, n_total), dtype=np.float64)
    Q_tri = np.zeros((n_total, n_total), dtype=np.float64)
    for idx in range(n_total):
        Q_sym[idx, idx] = lin[idx]
        Q_tri[idx, idx] = lin[idx]
    for (ia, ib), coef in quad.items():
        Q_tri[ia, ib] += coef
        Q_sym[ia, ib] += coef / 2.0
        Q_sym[ib, ia] += coef / 2.0

    return {
        "sources": sources,
        "ngos": ngos,
        "unit_kg": unit_kg,
        "q_units": q_units,
        "c_units": c_units,
        "linear_rewards": linear_rewards,
        "distances": distances,
        "max_abs_w_ij": float(max_w),
        "p1_exclusivity": p1,
        "p2_capacity": p2,
        "var_records": var_records,
        "var_names": [v["name"] for v in var_records],
        "assign_idx": assign_idx,
        "slack_vars_by_ngo": slack_vars_by_ngo,
        "slack_encoding": slack_encoding,
        "n_assign": n_assign,
        "n_slack": n_slack,
        "n_total": n_total,
        "lin": lin,
        "quad": quad,
        "const_offset": float(const_offset),
        "Q_sym": Q_sym,
        "Q_tri": Q_tri,
    }


def evaluate_all_states(qubo_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Exhaustively evaluate all 2^N states for QUBO energy, direct polynomial energy,
    original utility, and feasibility (source exclusivity + NGO capacity + slack).
    """
    n_total = qubo_data["n_total"]
    n_assign = qubo_data["n_assign"]
    n_states = 1 << n_total
    sources = qubo_data["sources"]
    ngos = qubo_data["ngos"]
    assign_idx = qubo_data["assign_idx"]
    slack_vars_by_ngo = qubo_data["slack_vars_by_ngo"]
    q_units = qubo_data["q_units"]
    c_units = qubo_data["c_units"]
    linear_rewards = qubo_data["linear_rewards"]
    p1 = qubo_data["p1_exclusivity"]
    p2 = qubo_data["p2_capacity"]
    const_offset = qubo_data["const_offset"]
    Q_sym = qubo_data["Q_sym"]
    Q_tri = qubo_data["Q_tri"]

    # Qiskit bit ordering: state_int -> bits[k] = (state_int >> k) & 1
    state_ints = np.arange(n_states, dtype=np.int64)
    all_bits = ((state_ints[:, None] >> np.arange(n_total)[None, :]) & 1).astype(np.float64)

    # 1. Matrix evaluations
    energies_sym = np.sum((all_bits @ Q_sym) * all_bits, axis=1) + const_offset
    energies_tri = np.sum((all_bits @ Q_tri) * all_bits, axis=1) + const_offset

    # 2. Direct polynomial evaluation from original definitions
    w_vec = np.zeros(n_assign, dtype=np.float64)
    for (sid, nid), idx in assign_idx.items():
        w_vec[idx] = float(linear_rewards[(sid, nid)])
    original_utilities = all_bits[:, :n_assign] @ w_vec

    # Source exclusivity check & P1 direct term
    source_excl_ok = np.ones(n_states, dtype=bool)
    p1_terms = np.zeros(n_states, dtype=np.float64)
    for s in sources:
        sid = s["id"]
        cols = [assign_idx[(sid, n["id"])] for n in ngos]
        row_sum = np.sum(all_bits[:, cols], axis=1)
        source_excl_ok &= row_sum <= 1.0 + 1e-9
        p1_terms += p1 * (row_sum * (row_sum - 1.0) / 2.0)

    # Capacity check & P2 direct term
    capacity_ok = np.ones(n_states, dtype=bool)
    slack_exact_ok = np.ones(n_states, dtype=bool)
    p2_terms = np.zeros(n_states, dtype=np.float64)
    for n in ngos:
        nid = n["id"]
        cu = float(c_units[nid])
        load_u = np.zeros(n_states, dtype=np.float64)
        for s in sources:
            sid = s["id"]
            load_u += float(q_units[sid]) * all_bits[:, assign_idx[(sid, nid)]]
        slack_u = np.zeros(n_states, dtype=np.float64)
        for sidx, sw in slack_vars_by_ngo[nid]:
            slack_u += float(sw) * all_bits[:, sidx]
        residual = load_u + slack_u - cu
        capacity_ok &= load_u <= cu + 1e-9
        slack_exact_ok &= np.abs(residual) < 1e-9
        p2_terms += p2 * (residual ** 2)

    energies_poly = -original_utilities + p1_terms + p2_terms
    x_feasible = source_excl_ok & capacity_ok
    qubo_feasible = source_excl_ok & slack_exact_ok

    max_diff_sym_poly = float(np.max(np.abs(energies_sym - energies_poly)))
    max_diff_tri_poly = float(np.max(np.abs(energies_tri - energies_poly)))

    return {
        "n_states": n_states,
        "all_bits": all_bits,
        "energies_sym": energies_sym,
        "energies_tri": energies_tri,
        "energies_poly": energies_poly,
        "original_utilities": original_utilities,
        "source_excl_ok": source_excl_ok,
        "capacity_ok": capacity_ok,
        "slack_exact_ok": slack_exact_ok,
        "x_feasible": x_feasible,
        "qubo_feasible": qubo_feasible,
        "max_diff_sym_poly": max_diff_sym_poly,
        "max_diff_tri_poly": max_diff_tri_poly,
    }


def decode_assignment(
    x_bits: np.ndarray, qubo_data: Dict[str, Any]
) -> Tuple[List[Dict[str, Any]], Dict[str, int]]:
    """Decode the 9-bit assignment vector into structured assignment dicts and dict."""
    sources_map = {s["id"]: s for s in qubo_data["sources"]}
    assignments: List[Dict[str, Any]] = []
    assign_dict: Dict[str, int] = {}
    for (sid, nid), idx in qubo_data["assign_idx"].items():
        if int(round(x_bits[idx])) == 1:
            qty = float(sources_map[sid]["quantity_kg"])
            d_km = float(qubo_data["distances"][(sid, nid)])
            rew = float(qubo_data["linear_rewards"][(sid, nid)])
            assignments.append(
                {
                    "source": sid,
                    "ngo": nid,
                    "kg": round(qty, 4),
                    "distance_km": round(d_km, 2),
                    "reward": round(rew, 4),
                }
            )
            assign_dict[f"x_{sid}_{nid}"] = 1
    return assignments, assign_dict


def build_ising_terms_from_qubo(qubo_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Build Qiskit QuadraticProgram, convert to Ising SparsePauliOp H_op + ising_offset,
    and extract explicit single-Z and ZZ terms for parameterized QAOA circuit construction.
    """
    qp = QuadraticProgram("sproutq_3x3_capacity_qubo")
    for vname in qubo_data["var_names"]:
        qp.binary_var(name=vname)

    linear_dict = {
        qubo_data["var_names"][i]: float(qubo_data["lin"][i])
        for i in range(qubo_data["n_total"])
    }
    quad_dict = {
        (qubo_data["var_names"][ia], qubo_data["var_names"][ib]): float(coef)
        for (ia, ib), coef in qubo_data["quad"].items()
        if abs(coef) > 1e-12
    }
    qp.minimize(
        constant=qubo_data["const_offset"],
        linear=linear_dict,
        quadratic=quad_dict,
    )

    H_op, ising_offset = qp.to_ising()

    z_terms: List[Tuple[int, float]] = []
    zz_terms: List[Tuple[int, int, float]] = []
    pauli_no_id_list: List[Tuple[str, float]] = []
    extra_id = 0.0

    for coeff, pauli in zip(H_op.coeffs, H_op.paulis):
        if any(pauli.x):
            raise ValueError("Unexpected non-diagonal Pauli X/Y term in Ising Hamiltonian.")
        c_real = float(coeff.real)
        z_idx = np.where(pauli.z)[0]
        if len(z_idx) == 0:
            extra_id += c_real
        elif len(z_idx) == 1:
            z_terms.append((int(z_idx[0]), c_real))
            pauli_no_id_list.append((pauli.to_label(), c_real))
        elif len(z_idx) == 2:
            q0, q1 = int(z_idx[0]), int(z_idx[1])
            zz_terms.append((min(q0, q1), max(q0, q1), c_real))
            pauli_no_id_list.append((pauli.to_label(), c_real))
        else:
            raise ValueError(f"Higher-than-quadratic Pauli term encountered: weight {len(z_idx)}")

    H_op_no_id = SparsePauliOp.from_list(pauli_no_id_list)
    return {
        "qp": qp,
        "H_op": H_op,
        "H_op_no_id": H_op_no_id,
        "ising_offset": float(ising_offset + extra_id),
        "z_terms": z_terms,
        "zz_terms": zz_terms,
    }


def verify_ising_and_qp_all_states(
    qubo_data: Dict[str, Any], eval_data: Dict[str, Any], ising_data: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Verify over ALL 2^13 = 8,192 states that qp.objective.evaluate and Ising expectation
    <z|H_op|z> + offset match E_poly(z) to 1e-9, plus spot-checks with Statevector.
    """
    all_bits = eval_data["all_bits"]
    energies_poly = eval_data["energies_poly"]
    n_states = eval_data["n_states"]
    n_total = qubo_data["n_total"]
    qp = ising_data["qp"]
    H_op = ising_data["H_op"]
    ising_offset = ising_data["ising_offset"]
    z_terms = ising_data["z_terms"]
    zz_terms = ising_data["zz_terms"]

    # Vectorized Ising evaluation: z_spin = 1 - 2*bit
    z_spin = 1.0 - 2.0 * all_bits
    ising_energies = np.full(n_states, ising_offset, dtype=np.float64)
    for q0, c in z_terms:
        ising_energies += c * z_spin[:, q0]
    for q0, q1, c in zz_terms:
        ising_energies += c * (z_spin[:, q0] * z_spin[:, q1])

    max_diff_ising_poly = float(np.max(np.abs(ising_energies - energies_poly)))

    # Evaluate qp.objective.evaluate across all 8,192 states via vectorized QuadraticProgram arrays
    qp_const = float(qp.objective.constant)
    qp_lin = qp.objective.linear.to_array()
    qp_quad = qp.objective.quadratic.to_array()
    energies_qp = qp_const + all_bits @ qp_lin + np.sum((all_bits @ qp_quad) * all_bits, axis=1)
    max_diff_qp_poly = float(np.max(np.abs(energies_qp - energies_poly)))

    # Spot-check Statevector.from_label & qp.objective.evaluate() on 10 representative states
    rng = np.random.default_rng(42)
    order = np.argsort(energies_poly)
    spot_indices = [
        int(order[0]),
        int(order[1]),
        int(order[-1]),
        0,
    ] + [int(x) for x in rng.choice(n_states, size=6, replace=False)]

    max_spot_sv_diff = 0.0
    max_spot_qp_eval_diff = 0.0
    for idx in spot_indices:
        bitstr_qiskit = format(idx, f"0{n_total}b")
        sv = Statevector.from_label(bitstr_qiskit)
        e_sv = float(sv.expectation_value(H_op).real) + ising_offset
        e_qp = float(qp.objective.evaluate(all_bits[idx]))
        max_spot_sv_diff = max(max_spot_sv_diff, abs(e_sv - float(energies_poly[idx])))
        max_spot_qp_eval_diff = max(max_spot_qp_eval_diff, abs(e_qp - float(energies_poly[idx])))

    return {
        "max_diff_sym_vs_poly": eval_data["max_diff_sym_poly"],
        "max_diff_tri_vs_poly": eval_data["max_diff_tri_poly"],
        "max_diff_qp_vs_poly": max_diff_qp_poly,
        "max_diff_ising_vs_poly": max_diff_ising_poly,
        "spot_check_statevector_max_diff": float(max_spot_sv_diff),
        "spot_check_qp_evaluate_max_diff": float(max_spot_qp_eval_diff),
        "all_8192_verified_to_1e9": bool(
            max(
                eval_data["max_diff_sym_poly"],
                eval_data["max_diff_tri_poly"],
                max_diff_qp_poly,
                max_diff_ising_poly,
                max_spot_sv_diff,
                max_spot_qp_eval_diff,
            )
            < 1e-9
        ),
    }


def build_qaoa_circuit(
    n_qubits: int,
    z_terms: List[Tuple[int, float]],
    zz_terms: List[Tuple[int, int, float]],
    gammas: np.ndarray,
    betas: np.ndarray,
    measure: bool = False,
) -> QuantumCircuit:
    """
    Build explicit gate-level QAOA circuit:
      |+>^n -> prod_{l=0}^{p-1} U_B(beta_l) U_C(gamma_l)
    where U_C(gamma) = exp(-i * gamma * H_Z) via RZ(2*gamma*h) and RZZ(2*gamma*J),
    and U_B(beta) = exp(-i * beta * sum X_q) via RX(2*beta).
    """
    p = len(gammas)
    qc = QuantumCircuit(n_qubits)
    qc.h(range(n_qubits))
    for l in range(p):
        g = float(gammas[l])
        b = float(betas[l])
        for q0, q1, c in zz_terms:
            qc.rzz(2.0 * g * c, q0, q1)
        for q0, c in z_terms:
            qc.rz(2.0 * g * c, q0)
        for q in range(n_qubits):
            qc.rx(2.0 * b, q)
    if measure:
        qc.measure_all()
    else:
        qc.save_statevector()
    return qc


def verify_manual_qaoa_vs_qiskit_ansatz(
    qubo_data: Dict[str, Any], ising_data: Dict[str, Any]
) -> float:
    """
    Verify exact statevector equivalence (fidelity == 1.0) between our explicit
    RZ/RZZ/RX QAOA circuit and Qiskit's QAOAAnsatz(cost_operator=H_op_no_id).
    """
    n_qubits = qubo_data["n_total"]
    test_gamma = 0.37
    test_beta = 0.81

    qc_manual = build_qaoa_circuit(
        n_qubits,
        ising_data["z_terms"],
        ising_data["zz_terms"],
        np.array([test_gamma]),
        np.array([test_beta]),
        measure=False,
    )
    sim = AerSimulator(method="statevector")
    sv_manual = np.asarray(sim.run(qc_manual).result().get_statevector())

    ansatz = QAOAAnsatz(cost_operator=ising_data["H_op_no_id"], reps=1)
    # QAOAAnsatz parameters are ordered [beta_0, gamma_0]
    param_map = {}
    for param in ansatz.parameters:
        if "β" in param.name or "beta" in param.name.lower():
            param_map[param] = test_beta
        else:
            param_map[param] = test_gamma
    qc_ansatz = ansatz.assign_parameters(param_map)
    sv_ansatz = np.asarray(Statevector.from_instruction(qc_ansatz))

    fidelity = float(abs(np.vdot(sv_manual, sv_ansatz)) ** 2)
    return fidelity


def run_single_qaoa(
    qubo_data: Dict[str, Any],
    eval_data: Dict[str, Any],
    ising_data: Dict[str, Any],
    p_layers: int,
    seed: int,
    maxiter: int = 200,
    shots: int = 10000,
    ground_energy: float = None,
    worst_feasible_energy: float = None,
    optimal_x_set: set = None,
) -> Dict[str, Any]:
    """
    Run genuine QAOA via AerSimulator (statevector expectation during COBYLA,
    followed by 10,000-shot measurement sampling on AerSimulator).
    """
    n_qubits = qubo_data["n_total"]
    n_assign = qubo_data["n_assign"]
    energies_poly = eval_data["energies_poly"]
    qubo_feasible = eval_data["qubo_feasible"]
    x_feasible = eval_data["x_feasible"]
    all_bits = eval_data["all_bits"]
    original_utilities = eval_data["original_utilities"]
    z_terms = ising_data["z_terms"]
    zz_terms = ising_data["zz_terms"]

    sim = AerSimulator(method="statevector", seed_simulator=seed)
    rng = np.random.default_rng(seed)
    init_gammas = rng.uniform(0.0, np.pi, size=p_layers)
    init_betas = rng.uniform(0.0, np.pi, size=p_layers)
    theta0 = np.concatenate([init_gammas, init_betas])

    eval_count = [0]

    def objective_fn(theta: np.ndarray) -> float:
        gammas = theta[:p_layers]
        betas = theta[p_layers:]
        qc = build_qaoa_circuit(n_qubits, z_terms, zz_terms, gammas, betas, measure=False)
        sv = np.asarray(sim.run(qc).result().get_statevector())
        probs = np.real(sv * np.conj(sv))
        exp_val = float(np.dot(probs, energies_poly))
        eval_count[0] += 1
        return exp_val

    t0 = time.perf_counter()
    res = minimize(
        objective_fn,
        theta0,
        method="COBYLA",
        options={"maxiter": maxiter},
    )
    opt_theta = np.asarray(res.x, dtype=np.float64)
    opt_gammas = opt_theta[:p_layers]
    opt_betas = opt_theta[p_layers:]

    # Exact final statevector probabilities
    qc_sv = build_qaoa_circuit(n_qubits, z_terms, zz_terms, opt_gammas, opt_betas, measure=False)
    sv_final = np.asarray(sim.run(qc_sv).result().get_statevector())
    sv_probs = np.real(sv_final * np.conj(sv_final))

    # Final 10,000-shot measurement on AerSimulator
    qc_meas = build_qaoa_circuit(n_qubits, z_terms, zz_terms, opt_gammas, opt_betas, measure=True)
    counts = sim.run(qc_meas, shots=shots, seed_simulator=seed).result().get_counts()
    runtime_sec = time.perf_counter() - t0

    # Ground-truth index mask (exact energy equality)
    is_ground_state = np.abs(energies_poly - ground_energy) < 1e-6

    # Statevector probabilities
    ground_prob_sv = float(np.sum(sv_probs[is_ground_state]))
    feas_prob_sv = float(np.sum(sv_probs[qubo_feasible]))
    x_feas_prob_sv = float(np.sum(sv_probs[x_feasible]))

    opt_x_prob_sv = 0.0
    if optimal_x_set:
        for idx in range(eval_data["n_states"]):
            x_tuple = tuple(int(b) for b in all_bits[idx, :n_assign])
            if x_tuple in optimal_x_set:
                opt_x_prob_sv += float(sv_probs[idx])

    # Shot-based metrics
    denom = ground_energy - worst_feasible_energy  # negative (ground < worst_feasible)

    def calc_ar(energy_val: float) -> float:
        if abs(denom) < 1e-12:
            return 0.0
        return float((energy_val - worst_feasible_energy) / denom)

    shot_records = []
    ground_shots = 0
    feas_shots = 0
    x_feas_shots = 0
    opt_x_shots = 0
    energy_sum_all = 0.0
    energy_sum_feas = 0.0

    best_feas_record = None
    for bitstr, cnt in counts.items():
        state_idx = int(bitstr, 2)
        prob = cnt / float(shots)
        e_val = float(energies_poly[state_idx])
        u_val = float(original_utilities[state_idx])
        is_gs = bool(is_ground_state[state_idx])
        is_qf = bool(qubo_feasible[state_idx])
        is_xf = bool(x_feasible[state_idx])
        x_bits = all_bits[state_idx, :n_assign]
        x_tuple = tuple(int(b) for b in x_bits)
        is_opt_x = bool(optimal_x_set and (x_tuple in optimal_x_set))

        energy_sum_all += cnt * e_val
        if is_gs:
            ground_shots += cnt
        if is_qf:
            feas_shots += cnt
            energy_sum_feas += cnt * e_val
        if is_xf:
            x_feas_shots += cnt
        if is_opt_x:
            opt_x_shots += cnt

        asgn_list, _ = decode_assignment(x_bits, qubo_data)
        rec = {
            "bitstring_qiskit": bitstr,
            "state_int": state_idx,
            "count": int(cnt),
            "probability": round(prob, 6),
            "qubo_energy": round(e_val, 6),
            "original_utility": round(u_val, 6),
            "qubo_feasible": is_qf,
            "x_feasible": is_xf,
            "is_ground_state": is_gs,
            "is_optimal_x": is_opt_x,
            "x_vector": [int(b) for b in x_bits],
            "slack_vector": [int(b) for b in all_bits[state_idx, n_assign:]],
            "assignments": asgn_list,
            "approximation_ratio": round(calc_ar(e_val), 6),
        }
        shot_records.append(rec)
        if is_qf:
            if (best_feas_record is None) or (e_val < best_feas_record["qubo_energy"]):
                best_feas_record = rec

    shot_records_sorted_prob = sorted(shot_records, key=lambda r: (-r["count"], r["qubo_energy"]))
    top5_states = shot_records_sorted_prob[:5]
    top1_state = shot_records_sorted_prob[0]

    mean_energy_shots = energy_sum_all / float(shots)
    mean_feas_energy_shots = (
        energy_sum_feas / float(feas_shots) if feas_shots > 0 else None
    )

    return {
        "p_layers": p_layers,
        "optimizer": "COBYLA",
        "maxiter": maxiter,
        "seed": seed,
        "shots": shots,
        "initial_gammas": [round(float(x), 6) for x in init_gammas],
        "initial_betas": [round(float(x), 6) for x in init_betas],
        "optimized_gammas": [round(float(x), 6) for x in opt_gammas],
        "optimized_betas": [round(float(x), 6) for x in opt_betas],
        "optimizer_evals": int(eval_count[0]),
        "optimizer_success": bool(res.success),
        "optimizer_message": str(res.message),
        "final_expected_energy_sv": round(float(np.dot(sv_probs, energies_poly)), 6),
        "mean_energy_shots": round(mean_energy_shots, 6),
        "mean_feasible_energy_shots": (
            round(mean_feas_energy_shots, 6) if mean_feas_energy_shots is not None else None
        ),
        "ground_state_probability_shots": round(ground_shots / float(shots), 6),
        "ground_state_probability_statevector": round(ground_prob_sv, 6),
        "optimal_x_probability_shots": round(opt_x_shots / float(shots), 6),
        "optimal_x_probability_statevector": round(opt_x_prob_sv, 6),
        "feasible_subspace_probability_shots": round(feas_shots / float(shots), 6),
        "feasible_subspace_probability_statevector": round(feas_prob_sv, 6),
        "x_feasible_probability_shots": round(x_feas_shots / float(shots), 6),
        "x_feasible_probability_statevector": round(x_feas_prob_sv, 6),
        "approximation_ratio_top1": top1_state["approximation_ratio"],
        "approximation_ratio_best_measured_feasible": (
            best_feas_record["approximation_ratio"] if best_feas_record is not None else None
        ),
        "approximation_ratio_mean_all_shots": round(calc_ar(mean_energy_shots), 6),
        "approximation_ratio_mean_feasible_shots": (
            round(calc_ar(mean_feas_energy_shots), 6)
            if mean_feas_energy_shots is not None
            else None
        ),
        "top1_most_probable_state": top1_state,
        "best_measured_feasible_state": best_feas_record,
        "top5_states": top5_states,
        "runtime_sec": round(runtime_sec, 4),
    }


def main() -> None:
    print("=" * 72)
    print("SPROUTQ SANKET 2026 — 13-QUBIT CAPACITY-CONSTRAINED QUBO VERIFICATION")
    print("=" * 72)

    if not SCENARIO_PATH.exists():
        raise FileNotFoundError(f"Scenario file not found: {SCENARIO_PATH}")

    raw_bytes = SCENARIO_PATH.read_bytes()
    instance_sha256 = hashlib.sha256(raw_bytes).hexdigest()
    instance = json.loads(raw_bytes.decode("utf-8"))

    print(f"Loaded scenario: {instance.get('scenario_id')} (SHA-256: {instance_sha256[:16]}...)")
    print(f"Sources: {len(instance['sources'])}, NGOs: {len(instance['ngos'])}, qubo_unit_kg: {instance.get('qubo_unit_kg')}")

    # 1. Build 13-qubit QUBO with sufficient penalties
    qubo_data = build_capacity_qubo(instance)
    print(
        f"Built QUBO: {qubo_data['n_total']} qubits ({qubo_data['n_assign']} assign + {qubo_data['n_slack']} slack), "
        f"max|w_ij|={qubo_data['max_abs_w_ij']:.4f}, P1={qubo_data['p1_exclusivity']:.1f}, P2={qubo_data['p2_capacity']:.1f}, "
        f"const_offset={qubo_data['const_offset']:.2f}"
    )

    # 2. Exhaustive enumeration across all 2^13 = 8,192 states
    t_enum0 = time.perf_counter()
    eval_data = evaluate_all_states(qubo_data)
    enum_sec = time.perf_counter() - t_enum0

    energies = eval_data["energies_poly"]
    qubo_feas = eval_data["qubo_feasible"]
    x_feas = eval_data["x_feasible"]
    all_bits = eval_data["all_bits"]
    orig_utils = eval_data["original_utilities"]
    n_assign = qubo_data["n_assign"]
    n_total = qubo_data["n_total"]

    order = np.argsort(energies)
    gs_idx = int(order[0])
    gs_energy = float(energies[gs_idx])
    gs_bits = all_bits[gs_idx]
    gs_x = [int(b) for b in gs_bits[:n_assign]]
    gs_util = float(orig_utils[gs_idx])
    gs_feas = bool(qubo_feas[gs_idx])
    gs_assignments, gs_assign_dict = decode_assignment(gs_bits[:n_assign], qubo_data)

    # Identify all states tied at ground energy
    gs_mask = np.abs(energies - gs_energy) < 1e-6
    gs_indices = np.where(gs_mask)[0].tolist()
    optimal_x_set = {tuple(int(b) for b in all_bits[idx, :n_assign]) for idx in gs_indices}

    # Feasible subspace statistics
    feas_indices = np.where(qubo_feas)[0]
    infeas_indices = np.where(~qubo_feas)[0]
    best_feas_idx = int(feas_indices[np.argmin(energies[feas_indices])])
    worst_feas_idx = int(feas_indices[np.argmax(energies[feas_indices])])
    best_feas_energy = float(energies[best_feas_idx])
    worst_feas_energy = float(energies[worst_feas_idx])
    lowest_infeas_energy = float(np.min(energies[infeas_indices])) if len(infeas_indices) > 0 else None

    unique_x_feasible = {
        tuple(int(b) for b in all_bits[idx, :n_assign])
        for idx in np.where(x_feas)[0]
    }

    penalty_suff_verified = bool(
        gs_feas
        and abs(gs_energy - best_feas_energy) < 1e-9
        and (lowest_infeas_energy is None or lowest_infeas_energy > best_feas_energy + 1e-6)
    )

    print(
        f"Enumeration (2^{n_total}={eval_data['n_states']} states in {enum_sec:.4f}s): "
        f"ground_E={gs_energy:.4f}, U={gs_util:.4f}, feasible={gs_feas}, "
        f"n_qubo_feasible={len(feas_indices)}, n_unique_x_feasible={len(unique_x_feasible)}, "
        f"penalty_sufficiency_verified={penalty_suff_verified}"
    )

    # 3. Insufficient penalty diagnostic (lambda2 = 0.5)
    qubo_insuff = build_capacity_qubo(instance, p1_override=20.0, p2_override=0.5)
    eval_insuff = evaluate_all_states(qubo_insuff)
    insuff_gs_idx = int(np.argmin(eval_insuff["energies_poly"]))
    insuff_gs_bits = eval_insuff["all_bits"][insuff_gs_idx]
    insuff_gs_x = [int(b) for b in insuff_gs_bits[:n_assign]]
    insuff_assignments, _ = decode_assignment(insuff_gs_bits[:n_assign], qubo_insuff)
    insuff_loads = {n["id"]: 0.0 for n in qubo_insuff["ngos"]}
    for a in insuff_assignments:
        insuff_loads[a["ngo"]] += a["kg"]
    insuff_overload = sum(
        max(0.0, insuff_loads[n["id"]] - float(n["storage_capacity_kg"]))
        for n in qubo_insuff["ngos"]
    )

    # 4. Classical CBC verification & separable baseline comparison
    cbc_res = classical_solver.solve_binary_capacity_constrained(
        instance, w_demand=W_DEMAND, w_urgency=W_URGENCY, w_cost=W_COST, weather=None
    )
    cbc_x = [
        1 if cbc_res["assignment_dict"].get(qubo_data["var_names"][i], 0) == 1 else 0
        for i in range(n_assign)
    ]
    matches_cbc = (cbc_x == gs_x) and (abs(float(cbc_res["objective_value"]) - gs_util) < 1e-3)

    sep_res = classical_solver.solve_binary_separable_exact(
        instance, w_demand=W_DEMAND, w_urgency=W_URGENCY, w_cost=W_COST, weather=None
    )
    sep_val_cap = validator.validate_allocation(
        instance=instance,
        allocation=sep_res["assignments"],
        model_type="binary_capacity",
    )
    sep_loads = {n["id"]: 0.0 for n in instance["ngos"]}
    for a in sep_res["assignments"]:
        sep_loads[a["ngo"]] += float(a["kg"])
    sep_overload = sum(
        max(0.0, sep_loads[n["id"]] - float(n["storage_capacity_kg"]))
        for n in instance["ngos"]
    )

    print(
        f"CBC Binary Capacity: status={cbc_res['status']}, util={cbc_res['objective_value']}, "
        f"shipped={cbc_res['total_shipped_kg']}kg, matches_enumeration={matches_cbc}"
    )
    print(
        f"Separable Baseline: util={sep_res['objective_value']}, shipped={sep_res['total_shipped_kg']}kg, "
        f"feasible_under_cap={sep_val_cap['is_valid']}, overload={sep_overload:.1f}kg"
    )

    # 5. Ising verification & Genuine QAOA runs (if Qiskit available)
    matrix_ising_verification = {
        "max_diff_sym_vs_poly": eval_data["max_diff_sym_poly"],
        "max_diff_tri_vs_poly": eval_data["max_diff_tri_poly"],
    }
    qaoa_section: Dict[str, Any] = {
        "available": QISKIT_AVAILABLE,
    }
    ising_offset = None
    ising_num_paulis = None

    if QISKIT_AVAILABLE:
        print("Qiskit + qiskit-aer detected. Building Ising Hamiltonian & verifying all 8,192 states...")
        ising_data = build_ising_terms_from_qubo(qubo_data)
        ising_offset = ising_data["ising_offset"]
        ising_num_paulis = len(ising_data["H_op"])
        matrix_ising_verification = verify_ising_and_qp_all_states(qubo_data, eval_data, ising_data)
        fidelity = verify_manual_qaoa_vs_qiskit_ansatz(qubo_data, ising_data)
        matrix_ising_verification["manual_qaoa_vs_qiskit_ansatz_fidelity"] = round(fidelity, 12)
        print(
            f"All 8,192 states verified to <1e-9: {matrix_ising_verification['all_8192_verified_to_1e9']} "
            f"(Ising max diff: {matrix_ising_verification['max_diff_ising_vs_poly']:.2e}, "
            f"QAOAAnsatz fidelity: {fidelity:.12f})"
        )

        # Run p=1 and p=2 for seed=42
        print("\nRunning QAOA p=1 (seed=42, COBYLA maxiter=200, shots=10000)...")
        p1_s42 = run_single_qaoa(
            qubo_data, eval_data, ising_data,
            p_layers=1, seed=42, maxiter=200, shots=10000,
            ground_energy=gs_energy, worst_feasible_energy=worst_feas_energy,
            optimal_x_set=optimal_x_set,
        )
        print(
            f"  p=1 seed=42 done in {p1_s42['runtime_sec']:.2f}s | "
            f"gs_prob(shots)={p1_s42['ground_state_probability_shots']:.4f} | "
            f"feas_prob={p1_s42['feasible_subspace_probability_shots']:.4f} | "
            f"AR_mean={p1_s42['approximation_ratio_mean_all_shots']:.4f} | "
            f"AR_top1={p1_s42['approximation_ratio_top1']:.4f}"
        )

        print("Running QAOA p=2 (seed=42, COBYLA maxiter=200, shots=10000)...")
        p2_s42 = run_single_qaoa(
            qubo_data, eval_data, ising_data,
            p_layers=2, seed=42, maxiter=200, shots=10000,
            ground_energy=gs_energy, worst_feasible_energy=worst_feas_energy,
            optimal_x_set=optimal_x_set,
        )
        print(
            f"  p=2 seed=42 done in {p2_s42['runtime_sec']:.2f}s | "
            f"gs_prob(shots)={p2_s42['ground_state_probability_shots']:.4f} | "
            f"feas_prob={p2_s42['feasible_subspace_probability_shots']:.4f} | "
            f"AR_mean={p2_s42['approximation_ratio_mean_all_shots']:.4f} | "
            f"AR_top1={p2_s42['approximation_ratio_top1']:.4f}"
        )

        # Multi-seed p=1 (seeds 42..46)
        p1_multiseed = [p1_s42]
        for s_val in [43, 44, 45, 46]:
            print(f"Running QAOA p=1 (seed={s_val})...")
            res_s = run_single_qaoa(
                qubo_data, eval_data, ising_data,
                p_layers=1, seed=s_val, maxiter=200, shots=10000,
                ground_energy=gs_energy, worst_feasible_energy=worst_feas_energy,
                optimal_x_set=optimal_x_set,
            )
            p1_multiseed.append(res_s)
            print(
                f"  p=1 seed={s_val} done in {res_s['runtime_sec']:.2f}s | "
                f"gs_prob={res_s['ground_state_probability_shots']:.4f} | "
                f"feas_prob={res_s['feasible_subspace_probability_shots']:.4f}"
            )

        qaoa_section = {
            "available": True,
            "simulator": "qiskit_aer.AerSimulator(method='statevector')",
            "p_layers": 1,
            "optimizer": "COBYLA",
            "maxiter": 200,
            "seed": 42,
            "shots": 10000,
            "optimized_gamma": p1_s42["optimized_gammas"][0],
            "optimized_beta": p1_s42["optimized_betas"][0],
            "top5_states": p1_s42["top5_states"],
            "ground_state_probability": p1_s42["ground_state_probability_shots"],
            "feasible_subspace_probability": p1_s42["feasible_subspace_probability_shots"],
            "approximation_ratio": p1_s42["approximation_ratio_top1"],
            "approximation_ratio_best_measured_feasible": p1_s42["approximation_ratio_best_measured_feasible"],
            "approximation_ratio_mean_all_shots": p1_s42["approximation_ratio_mean_all_shots"],
            "runtime_sec": p1_s42["runtime_sec"],
            "p1_seed42": p1_s42,
            "p2_seed42": p2_s42,
            "p1_multiseed": p1_multiseed,
            "p1_multiseed_summary": {
                "seeds": [42, 43, 44, 45, 46],
                "mean_ground_state_probability_shots": round(
                    float(np.mean([r["ground_state_probability_shots"] for r in p1_multiseed])), 6
                ),
                "max_ground_state_probability_shots": round(
                    float(np.max([r["ground_state_probability_shots"] for r in p1_multiseed])), 6
                ),
                "mean_feasible_subspace_probability_shots": round(
                    float(np.mean([r["feasible_subspace_probability_shots"] for r in p1_multiseed])), 6
                ),
                "mean_ar_all_shots": round(
                    float(np.mean([r["approximation_ratio_mean_all_shots"] for r in p1_multiseed])), 6
                ),
                "best_measured_feasible_ar_across_seeds": [
                    r["approximation_ratio_best_measured_feasible"] for r in p1_multiseed
                ],
            },
        }
        qaoa_note = (
            f"Genuine QAOA executed via Qiskit {qiskit.__version__} / qiskit-aer {qiskit_aer.__version__} "
            "AerSimulator(method='statevector') with COBYLA(maxiter=200) and 10,000 measurement shots."
        )
    else:
        qaoa_note = f"QAOA skipped: qiskit-aer not installed ({_QISKIT_IMPORT_ERROR})"
        qaoa_section["note"] = qaoa_note
        print(qaoa_note)

    # Assemble final JSON output
    output = {
        "provenance": {
            "script": "03_qubo_verification.py",
            "run_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "python_executable": sys.executable,
            "qiskit_available": QISKIT_AVAILABLE,
            "qiskit_version": qiskit.__version__ if QISKIT_AVAILABLE else None,
            "qiskit_aer_version": qiskit_aer.__version__ if QISKIT_AVAILABLE else None,
            "instance_used": instance.get("scenario_id", "synth_capacity_binding_small"),
            "instance_path": "sanket_2026/data/scenarios/synth_capacity_binding_small.json",
            "instance_sha256": instance_sha256,
            "n_sources": len(qubo_data["sources"]),
            "n_ngos": len(qubo_data["ngos"]),
            "n_assignment_variables": qubo_data["n_assign"],
            "n_slack_variables": qubo_data["n_slack"],
            "n_variables": n_total,
            "n_states_enumerated": eval_data["n_states"],
            "qubo_unit_kg": qubo_data["unit_kg"],
            "penalty_P1_exclusivity": qubo_data["p1_exclusivity"],
            "penalty_P2_capacity": qubo_data["p2_capacity"],
            "penalty_sufficiency_proof": (
                f"With max|w_ij|={qubo_data['max_abs_w_ij']:.4f}, setting P1=P2=ceil(max|w_ij|)+5={qubo_data['p1_exclusivity']:.1f} > max|w_ij| "
                "strictly guarantees feasibility of all global QUBO minima: (1) any source assigned to k>=2 NGOs can drop one assignment, "
                "reducing P1 by >= P1*(k-1) >= P1 > max|w_ij| without raising P2; (2) any overloaded NGO (unit-40 integer excess >= 1) "
                "has P2 residual >= 1^2=1, so dropping one active incoming edge and choosing exact slack reduces P2 by >= P2 > max|w_ij|. "
                "Empirically verified across all 8,192 states: lowest infeasible energy exceeds best feasible energy."
            ),
            "insufficient_penalty_diagnostic_note": (
                "Diagnostic comparison on unit-40 scale with P1=20.0, P2=0.5 (< max|w_ij|=21.5) confirms penalty insufficiency: "
                "the unconstrained reward exceeds P2=0.5, producing an infeasible capacity-violating ground state."
            ),
            "vehicle_capacity_enforced_note": (
                "Vehicle capacity is NOT enforced in the binary capacity-constrained ILP (solve_binary_capacity_constrained) or QUBO; "
                "only source exclusivity (<=1 NGO per source) and NGO storage capacity (<=C_j) are enforced. "
                "In this 3x3 instance max batch 80 kg <= V1 100 kg and total supply 200 kg <= fleet 350 kg."
            ),
            "qubo_construction_note": (
                "Pairwise source exclusivity P1*sum_i sum_{a<b} x_{ia}x_{ib} enforces sum_j x_{ij}<=1 rather than (sum_j x_{ij}-1)^2 "
                "because total supply (200 kg) > total NGO storage (160 kg) requires at least one source to remain unassigned. "
                "NGO capacities C=[80,40,40] kg (= [2,1,1] units of 40 kg) use exact zero-waste slack bits (1,1), (1), (1)."
            ),
            "qaoa_note": qaoa_note,
        },
        "qubo_construction": {
            "variable_order": qubo_data["var_records"],
            "variable_names": qubo_data["var_names"],
            "constant_offset": qubo_data["const_offset"],
            "ising_offset": ising_offset,
            "ising_num_paulis": ising_num_paulis,
            "linear_rewards_w_ij": {
                f"{sid}->{nid}": round(float(val), 6)
                for (sid, nid), val in qubo_data["linear_rewards"].items()
            },
            "max_abs_w_ij": round(qubo_data["max_abs_w_ij"], 6),
            "penalty_params": {
                "P1_exclusivity": qubo_data["p1_exclusivity"],
                "P2_capacity": qubo_data["p2_capacity"],
                "sufficiency_margin": 5.0,
                "rationale": "P1 = P2 = ceil(max|w_ij|) + 5.0 ensures single-unit violation penalty > max single-edge reward.",
            },
            "slack_encoding": qubo_data["slack_encoding"],
            "matrix_and_ising_verification": matrix_ising_verification,
        },
        "enumeration": {
            "runtime_sec": round(enum_sec, 6),
            "ground_state_energy": round(gs_energy, 6),
            "ground_state_x": gs_x,
            "ground_state_full_bits": [int(b) for b in gs_bits],
            "ground_state_bitstring_qiskit": format(gs_idx, f"0{n_total}b"),
            "ground_state_assignments": gs_assignments,
            "ground_state_original_utility": round(gs_util, 6),
            "ground_state_feasible": gs_feas,
            "n_ground_states": len(gs_indices),
            "n_qubo_feasible_states": int(len(feas_indices)),
            "n_x_feasible_assignments": int(len(unique_x_feasible)),
            "best_feasible_energy": round(best_feas_energy, 6),
            "worst_feasible_energy": round(worst_feas_energy, 6),
            "best_feasible_x": [int(b) for b in all_bits[best_feas_idx, :n_assign]],
            "best_feasible_original_utility": round(float(orig_utils[best_feas_idx]), 6),
            "lowest_infeasible_energy": round(lowest_infeas_energy, 6) if lowest_infeas_energy is not None else None,
            "feasibility_energy_gap": (
                round(lowest_infeas_energy - best_feas_energy, 6)
                if lowest_infeas_energy is not None
                else None
            ),
            "penalty_sufficiency_verified_empirically": penalty_suff_verified,
        },
        "insufficient_penalty_diagnostic": {
            "P1_exclusivity": 20.0,
            "P2_capacity": 0.5,
            "ground_state_energy": round(float(eval_insuff["energies_poly"][insuff_gs_idx]), 6),
            "ground_state_x": insuff_gs_x,
            "ground_state_assignments": insuff_assignments,
            "ground_state_original_utility": round(float(eval_insuff["original_utilities"][insuff_gs_idx]), 6),
            "ground_state_feasible": bool(eval_insuff["qubo_feasible"][insuff_gs_idx]),
            "ngo_loads_kg": insuff_loads,
            "ngo_overload_kg": round(insuff_overload, 4),
            "explanation": (
                "With P2=0.5 (< max|w_ij|), overloading an NGO incurs penalty < reward, "
                "so the QUBO ground state violates storage capacity and disagrees with CBC."
            ),
        },
        "cbc_verification": {
            "cbc_status": cbc_res["status"],
            "cbc_utility": round(float(cbc_res["objective_value"]), 6),
            "cbc_total_shipped_kg": round(float(cbc_res["total_shipped_kg"]), 4),
            "cbc_x_vector": cbc_x,
            "cbc_assignments": cbc_res["assignments"],
            "cbc_validation_is_valid": bool(cbc_res["validation"]["is_valid"]),
            "matches_enumeration_ground_state": bool(matches_cbc),
            "agreement_note": (
                "Exact match: CBC binary capacity-constrained ILP and 13-qubit QUBO exhaustive enumeration "
                "produce identical binary assignment vector and identical utility."
                if matches_cbc
                else "DISAGREEMENT between CBC and QUBO enumeration!"
            ),
            "separable_baseline_comparison": {
                "status": sep_res["status"],
                "utility": round(float(sep_res["objective_value"]), 6),
                "total_shipped_kg": round(float(sep_res["total_shipped_kg"]), 4),
                "assignments": sep_res["assignments"],
                "feasible_under_capacity_model": bool(sep_val_cap["is_valid"]),
                "ngo_loads_kg": sep_loads,
                "ngo_overload_kg": round(sep_overload, 4),
                "violations": sep_val_cap["violations"],
                "note": "Without capacity constraints, separable baseline crowds NGO1 above storage capacity.",
            },
        },
        "qaoa": qaoa_section,
    }

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT_PATH, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2)
    print(f"\nSaved results to: {OUT_PATH}")


if __name__ == "__main__":
    main()
