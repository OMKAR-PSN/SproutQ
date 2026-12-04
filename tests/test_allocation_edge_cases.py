"""
SproutQ Allocation Reliability & Edge Case Test Suite.

Verifies:
1. No compatible NGO (all categories mismatch).
2. Insufficient recipient capacity (total supply exceeds total NGO capacity).
3. Batch too large for every recipient (source kg > any single NGO capacity).
4. Zero supply or demand.
5. Negative assignment rewards (transport cost exceeds demand/urgency rewards).
6. Missing or stale weather handling.
7. Expired food handling (expiry_hours <= 0 rejected/excluded).
8. Unavailable quantum dependencies (honest error reporting, no fake fallbacks).
9. Independent validator detects infeasible/violating assignments.
10. Model consistency: Continuous LP vs Binary Baseline vs Binary Capacity-Constrained.
"""

import pytest
import os
import sys

_src_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src"))
if _src_dir not in sys.path:
    sys.path.insert(0, _src_dir)

import classical_solver
import quantum_solver
import validator
import weather_service


def test_no_compatible_ngo():
    """Edge Case: Source category is produce, but NGO only accepts dairy."""
    instance = {
        "sources": [{
            "id": "S1", "category": "produce", "quantity_kg": 100.0,
            "expiry_hours": 24.0, "lat": 18.52, "lon": 73.85
        }],
        "ngos": [{
            "id": "N1", "accepted_categories": ["dairy"], "demand_kg": 100.0,
            "storage_capacity_kg": 100.0, "priority": 1, "lat": 18.53, "lon": 73.86
        }]
    }

    # 1. Continuous LP
    res_cont = classical_solver.solve(instance)
    assert res_cont["status"] == "Infeasible"
    assert len(res_cont["assignments"]) == 0
    assert not res_cont["validation"]["is_valid"]

    # 2. Binary baseline
    res_base = classical_solver.solve_binary_separable_exact(instance)
    assert len(res_base["assignments"]) == 0

    # 3. Binary capacity-constrained
    res_cap = classical_solver.solve_binary_capacity_constrained(instance)
    assert res_cap["status"] == "Infeasible"
    assert len(res_cap["assignments"]) == 0


def test_insufficient_recipient_capacity():
    """Edge Case: Total supply is 300 kg, but total NGO capacity is only 100 kg."""
    instance = {
        "sources": [
            {"id": "S1", "category": "produce", "quantity_kg": 150.0, "expiry_hours": 24.0, "lat": 18.52, "lon": 73.85},
            {"id": "S2", "category": "produce", "quantity_kg": 150.0, "expiry_hours": 24.0, "lat": 18.52, "lon": 73.85},
        ],
        "ngos": [
            {"id": "N1", "accepted_categories": ["produce"], "demand_kg": 100.0, "storage_capacity_kg": 100.0, "priority": 1, "lat": 18.53, "lon": 73.86}
        ]
    }

    # Continuous LP: splits and ships at most 100 kg total
    res_cont = classical_solver.solve(instance)
    assert res_cont["status"] == "Optimal"
    assert res_cont["total_shipped_kg"] <= 100.0001
    assert res_cont["validation"]["is_valid"]

    # Binary capacity-constrained: cannot allocate both S1 and S2 (150 > 100), can allocate at most 0 batches
    res_cap = classical_solver.solve_binary_capacity_constrained(instance)
    assert res_cap["total_shipped_kg"] == 0.0  # neither batch fits in 100 kg capacity

    # Binary baseline (separable): ignores capacity and would allocate both to N1
    res_base = classical_solver.solve_binary_separable_exact(instance)
    assert len(res_base["validation"]["warnings"]) > 0
    assert "exceeds storage capacity" in res_base["validation"]["warnings"][0]


def test_batch_too_large_for_every_recipient():
    """Edge Case: Source batch is 500 kg, but NGOs have capacity 100 kg and 200 kg."""
    instance = {
        "sources": [
            {"id": "S1", "category": "produce", "quantity_kg": 500.0, "expiry_hours": 24.0, "lat": 18.52, "lon": 73.85}
        ],
        "ngos": [
            {"id": "N1", "accepted_categories": ["produce"], "demand_kg": 100.0, "storage_capacity_kg": 100.0, "priority": 1, "lat": 18.53, "lon": 73.86},
            {"id": "N2", "accepted_categories": ["produce"], "demand_kg": 200.0, "storage_capacity_kg": 200.0, "priority": 1, "lat": 18.54, "lon": 73.87},
        ]
    }

    # Continuous LP can split across N1 and N2 (up to vehicle/storage limits)
    res_cont = classical_solver.solve(instance)
    assert res_cont["status"] == "Optimal"
    assert res_cont["total_shipped_kg"] <= 300.0001
    assert res_cont["validation"]["is_valid"]

    # Binary capacity-constrained: 500 kg cannot fit in N1 (100) or N2 (200), so 0 batches assigned
    res_cap = classical_solver.solve_binary_capacity_constrained(instance)
    assert res_cap["status"] == "Optimal"
    assert len(res_cap["assignments"]) == 0
    assert res_cap["total_shipped_kg"] == 0.0


def test_zero_supply_or_demand():
    """Edge Case: Source has 0 kg, or NGO has 0 demand."""
    instance = {
        "sources": [
            {"id": "S1", "category": "produce", "quantity_kg": 0.0, "expiry_hours": 24.0, "lat": 18.52, "lon": 73.85}
        ],
        "ngos": [
            {"id": "N1", "accepted_categories": ["produce"], "demand_kg": 0.0, "storage_capacity_kg": 100.0, "priority": 1, "lat": 18.53, "lon": 73.86}
        ]
    }

    res_cont = classical_solver.solve(instance)
    assert res_cont["total_shipped_kg"] == 0.0

    res_base = classical_solver.solve_binary_separable_exact(instance)
    assert res_base["total_shipped_kg"] == 0.0

    res_cap = classical_solver.solve_binary_capacity_constrained(instance)
    assert res_cap["total_shipped_kg"] == 0.0


def test_expired_food_rejection():
    """Safety Gate: Donation with expiry_hours <= 0 must be rejected/excluded."""
    instance = {
        "sources": [
            {"id": "S_EXPIRED", "category": "cooked_meals", "quantity_kg": 50.0, "expiry_hours": -1.5, "lat": 18.52, "lon": 73.85},
            {"id": "S_FRESH", "category": "cooked_meals", "quantity_kg": 50.0, "expiry_hours": 6.0, "lat": 18.52, "lon": 73.85},
        ],
        "ngos": [
            {"id": "N1", "accepted_categories": ["cooked_meals"], "demand_kg": 100.0, "storage_capacity_kg": 100.0, "priority": 1, "lat": 18.53, "lon": 73.86}
        ]
    }

    res_cont = classical_solver.solve(instance)
    assigned_sources = [a["source"] for a in res_cont["assignments"]]
    assert "S_EXPIRED" not in assigned_sources
    assert "S_FRESH" in assigned_sources

    # Check validator directly flags expired donation if someone tries to allocate it
    bad_allocation = [{"source": "S_EXPIRED", "ngo": "N1", "kg": 50.0}]
    val = validator.validate_allocation(instance, bad_allocation, model_type="continuous")
    assert not val["is_valid"]
    assert any("Expired donation" in v for v in val["violations"])
    assert any("CRITICAL SAFETY VIOLATION" in s for s in val["safety_flags"])


def test_negative_assignment_rewards():
    """Edge Case: Distance is 500 km, so cost heavily exceeds demand/urgency rewards."""
    instance = {
        "sources": [
            {"id": "S1", "category": "canned_goods", "quantity_kg": 1.0, "expiry_hours": 100.0, "lat": 18.52, "lon": 73.85}
        ],
        "ngos": [
            # 500 km away (approx Mumbai/Goa)
            {"id": "N_FAR", "accepted_categories": ["canned_goods"], "demand_kg": 100.0, "storage_capacity_kg": 100.0, "priority": 1, "lat": 14.50, "lon": 73.85}
        ]
    }

    # Binary baseline will leave unassigned rather than accept negative reward
    res_base = classical_solver.solve_binary_separable_exact(instance)
    assert len(res_base["assignments"]) == 0
    assert res_base["objective_value"] == 0.0

    # Binary capacity will also leave unassigned
    res_cap = classical_solver.solve_binary_capacity_constrained(instance)
    assert len(res_cap["assignments"]) == 0
    assert res_cap["objective_value"] == 0.0


def test_missing_or_stale_weather():
    """Robustness: Solvers handle weather=None gracefully without crash."""
    instance = classical_solver.load_instance("data/instance_4x4.json")
    res_no_weather = classical_solver.solve(instance, weather=None)
    assert res_no_weather["status"] == "Optimal"
    assert res_no_weather["validation"]["is_valid"]

    res_cap = classical_solver.solve_binary_capacity_constrained(instance, weather=None)
    assert res_cap["status"] == "Optimal"
    assert res_cap["validation"]["is_valid"]


def test_validator_detects_violations():
    """Validator independently catches capacity, supply, and exclusivity breaches."""
    instance = {
        "sources": [
            {"id": "S1", "category": "produce", "quantity_kg": 100.0, "expiry_hours": 24.0, "lat": 18.52, "lon": 73.85}
        ],
        "ngos": [
            {"id": "N1", "accepted_categories": ["produce"], "demand_kg": 50.0, "storage_capacity_kg": 50.0, "priority": 1, "lat": 18.53, "lon": 73.86},
            {"id": "N2", "accepted_categories": ["produce"], "demand_kg": 50.0, "storage_capacity_kg": 50.0, "priority": 1, "lat": 18.54, "lon": 73.87},
        ]
    }

    # Breach 1: Negative kg
    bad_alloc1 = [{"source": "S1", "ngo": "N1", "kg": -10.0}]
    v1 = validator.validate_allocation(instance, bad_alloc1, model_type="continuous")
    assert not v1["is_valid"]
    assert any("Negative shipment" in msg for msg in v1["violations"])

    # Breach 2: Over-supply (shipping 150 kg from 100 kg source)
    bad_alloc2 = [{"source": "S1", "ngo": "N1", "kg": 75.0}, {"source": "S1", "ngo": "N2", "kg": 75.0}]
    v2 = validator.validate_allocation(instance, bad_alloc2, model_type="continuous")
    assert not v2["is_valid"]
    assert any("Source supply exceeded" in msg for msg in v2["violations"])

    # Breach 3: Binary exclusivity violation (same source assigned to both N1 and N2)
    bad_alloc3 = [{"source": "S1", "ngo": "N1"}, {"source": "S1", "ngo": "N2"}]
    v3 = validator.validate_allocation(instance, bad_alloc3, model_type="binary_capacity")
    assert not v3["is_valid"]
    assert any("Binary exclusivity violated" in msg for msg in v3["violations"])


def test_qaoa_clean_failure_without_qiskit(monkeypatch):
    """Enforces no mock/random fake fallback: QAOA fails cleanly when Qiskit is unavailable."""
    monkeypatch.setattr(quantum_solver, "_QISKIT_AVAILABLE", False)
    qp = quantum_solver.QuadraticProgram("dummy")
    qp.binary_var("x_0")
    qp.maximize(linear={"x_0": 1.0})

    with pytest.raises(RuntimeError) as exc_info:
        quantum_solver.solve_qaoa(qp)
    assert "Qiskit 0.45.3 is not installed" in str(exc_info.value)


def test_validator_rejects_nan_and_inf_inputs_and_allocations():
    """Regression Test: Validator rejects NaN and Infinity in inputs and allocations."""
    # 1. NaN in source quantity
    nan_source_instance = {
        "sources": [{"id": "S1", "category": "produce", "quantity_kg": float("nan"), "expiry_hours": 24.0, "lat": 18.52, "lon": 73.85}],
        "ngos": [{"id": "N1", "accepted_categories": ["produce"], "demand_kg": 100.0, "storage_capacity_kg": 100.0, "priority": 1, "lat": 18.53, "lon": 73.86}]
    }
    v_nan_src = validator.validate_allocation(nan_source_instance, [{"source": "S1", "ngo": "N1", "kg": 50.0}])
    assert not v_nan_src["is_valid"]
    assert any("quantity_kg is NaN or Infinity" in err for err in v_nan_src["violations"])

    # 2. Infinity in NGO demand
    inf_ngo_instance = {
        "sources": [{"id": "S1", "category": "produce", "quantity_kg": 100.0, "expiry_hours": 24.0, "lat": 18.52, "lon": 73.85}],
        "ngos": [{"id": "N1", "accepted_categories": ["produce"], "demand_kg": float("inf"), "storage_capacity_kg": 100.0, "priority": 1, "lat": 18.53, "lon": 73.86}]
    }
    v_inf_ngo = validator.validate_allocation(inf_ngo_instance, [{"source": "S1", "ngo": "N1", "kg": 50.0}])
    assert not v_inf_ngo["is_valid"]
    assert any("demand_kg is NaN or Infinity" in err for err in v_inf_ngo["violations"])

    # 3. NaN in allocation kg
    clean_instance = {
        "sources": [{"id": "S1", "category": "produce", "quantity_kg": 100.0, "expiry_hours": 24.0, "lat": 18.52, "lon": 73.85}],
        "ngos": [{"id": "N1", "accepted_categories": ["produce"], "demand_kg": 100.0, "storage_capacity_kg": 100.0, "priority": 1, "lat": 18.53, "lon": 73.86}]
    }
    v_nan_alloc = validator.validate_allocation(clean_instance, [{"source": "S1", "ngo": "N1", "kg": float("nan")}])
    assert not v_nan_alloc["is_valid"]
    assert any("NaN or Inf kg value" in err for err in v_nan_alloc["violations"])

    # 4. Infinity in allocation indicator dict
    v_inf_dict = validator.validate_allocation(clean_instance, {"x_S1_N1": float("inf")}, model_type="binary_baseline")
    assert not v_inf_dict["is_valid"]
    assert any("NaN or Infinity value" in err for err in v_inf_dict["violations"])


def test_validator_rejects_fractional_binary_indicators():
    """Regression Test: Validator rejects fractional and out-of-bounds binary indicators (-1, 2, 0.45)."""
    instance = {
        "sources": [{"id": "S1", "category": "produce", "quantity_kg": 100.0, "expiry_hours": 24.0, "lat": 18.52, "lon": 73.85}],
        "ngos": [{"id": "N1", "accepted_categories": ["produce"], "demand_kg": 100.0, "storage_capacity_kg": 100.0, "priority": 1, "lat": 18.53, "lon": 73.86}]
    }

    # Dict format with fractional 0.45
    v_frac_dict = validator.validate_allocation(
        instance,
        {"x_S1_N1": 0.45},
        model_type="binary_capacity"
    )
    assert not v_frac_dict["is_valid"]
    assert any("Binary indicator out of bounds" in err for err in v_frac_dict["violations"])

    # Dict format with out-of-bounds -1 and 2
    v_neg_dict = validator.validate_allocation(instance, {"x_S1_N1": -1}, model_type="binary_baseline")
    assert not v_neg_dict["is_valid"]
    assert any("Binary indicator out of bounds" in err for err in v_neg_dict["violations"])

    v_two_dict = validator.validate_allocation(instance, {"x_S1_N1": 2}, model_type="binary_capacity")
    assert not v_two_dict["is_valid"]
    assert any("Binary indicator out of bounds" in err for err in v_two_dict["violations"])

    # List item format with fractional indicator 0.7
    v_frac_list = validator.validate_allocation(
        instance,
        [{"source": "S1", "ngo": "N1", "kg": 100.0, "indicator": 0.7}],
        model_type="binary_baseline"
    )
    assert not v_frac_list["is_valid"]
    assert any("Binary indicator out of bounds" in err for err in v_frac_list["violations"])

    # List item format with -1 and 2
    v_neg_list = validator.validate_allocation(
        instance,
        [{"source": "S1", "ngo": "N1", "kg": 0.0, "indicator": -1}],
        model_type="binary_capacity"
    )
    assert not v_neg_list["is_valid"]
    assert any("Binary indicator out of bounds" in err for err in v_neg_list["violations"])

    v_two_list = validator.validate_allocation(
        instance,
        [{"source": "S1", "ngo": "N1", "kg": 100.0, "indicator": 2}],
        model_type="binary_capacity"
    )
    assert not v_two_list["is_valid"]
    assert any("Binary indicator out of bounds" in err for err in v_two_list["violations"])


def test_validator_enforces_indicator_quantity_consistency():
    """Regression Test: Validator rejects inconsistent indicator and kilogram allocations."""
    instance = {
        "sources": [{"id": "S1", "category": "produce", "quantity_kg": 100.0, "expiry_hours": 24.0, "lat": 18.52, "lon": 73.85}],
        "ngos": [{"id": "N1", "accepted_categories": ["produce"], "demand_kg": 100.0, "storage_capacity_kg": 100.0, "priority": 1, "lat": 18.53, "lon": 73.86}]
    }

    # Case 1: indicator is 0, but kg > 0
    v_zero_with_kg = validator.validate_allocation(
        instance,
        [{"source": "S1", "ngo": "N1", "kg": 50.0, "indicator": 0}],
        model_type="binary_capacity"
    )
    assert not v_zero_with_kg["is_valid"]
    assert any("Indicator-quantity inconsistency" in err for err in v_zero_with_kg["violations"])

    # Case 2: indicator is 1, but kg is 0
    v_one_with_zero_kg = validator.validate_allocation(
        instance,
        [{"source": "S1", "ngo": "N1", "kg": 0.0, "indicator": 1}],
        model_type="binary_capacity"
    )
    assert not v_one_with_zero_kg["is_valid"]
    assert any("Indicator-quantity inconsistency" in err for err in v_one_with_zero_kg["violations"])

    # Case 3: indicator is 1, but kg is partial (40 kg out of 100 kg)
    v_one_with_partial_kg = validator.validate_allocation(
        instance,
        [{"source": "S1", "ngo": "N1", "kg": 40.0, "indicator": 1}],
        model_type="binary_capacity"
    )
    assert not v_one_with_partial_kg["is_valid"]
    assert any("Indicator-quantity inconsistency" in err for err in v_one_with_partial_kg["violations"])

    # Case 4: indicator is 1 with full 100 kg passes
    v_valid_one = validator.validate_allocation(
        instance,
        [{"source": "S1", "ngo": "N1", "kg": 100.0, "indicator": 1}],
        model_type="binary_capacity"
    )
    assert v_valid_one["is_valid"]

    # Case 5: indicator is 0 with 0 kg passes
    v_valid_zero = validator.validate_allocation(
        instance,
        [{"source": "S1", "ngo": "N1", "kg": 0.0, "indicator": 0}],
        model_type="binary_capacity"
    )
    assert v_valid_zero["is_valid"]


def test_validator_enforces_whole_source_atomic_batches():
    """Regression Test: Binary model must assign entire source quantity (no partial batch splitting)."""
    instance = {
        "sources": [{"id": "S1", "category": "produce", "quantity_kg": 100.0, "expiry_hours": 24.0, "lat": 18.52, "lon": 73.85}],
        "ngos": [{"id": "N1", "accepted_categories": ["produce"], "demand_kg": 100.0, "storage_capacity_kg": 100.0, "priority": 1, "lat": 18.53, "lon": 73.86}]
    }

    # Assigning 40 kg when source has 100 kg violates atomic batching in binary models
    partial_alloc = [{"source": "S1", "ngo": "N1", "kg": 40.0}]
    v = validator.validate_allocation(instance, partial_alloc, model_type="binary_capacity")
    assert not v["is_valid"]
    assert any("Non-whole atomic batch" in err for err in v["violations"])

    # Whole batch (100.0 kg) passes
    whole_alloc = [{"source": "S1", "ngo": "N1", "kg": 100.0}]
    v_ok = validator.validate_allocation(instance, whole_alloc, model_type="binary_capacity")
    assert v_ok["is_valid"]


def test_validation_before_rounding_unrounded_precision():
    """Regression Test: Solvers pass unrounded float allocations to validator and validate cleanly."""
    instance = classical_solver.load_instance("data/instance_4x4.json")
    
    # Continuous solver
    res_cont = classical_solver.solve(instance)
    assert res_cont["status"] == "Optimal"
    assert res_cont["validation"]["is_valid"]
    assert res_cont["validation"]["feasibility_status"] == "FEASIBLE"

    # Binary baseline
    res_base = classical_solver.solve_binary_separable_exact(instance)
    assert res_base["status"] == "Optimal"
    assert res_base["validation"]["is_valid"]

    # Binary capacity-constrained
    res_cap = classical_solver.solve_binary_capacity_constrained(instance)
    assert res_cap["status"] == "Optimal"
    assert res_cap["validation"]["is_valid"]


def test_validator_indicator_zero_with_omitted_kg_represents_zero_allocation():
    """Regression Test: indicator=0 with omitted kg must represent zero allocation, not full batch or error."""
    instance = {
        "sources": [
            {"id": "S1", "category": "produce", "quantity_kg": 100.0, "expiry_hours": 24.0, "lat": 18.52, "lon": 73.85},
            {"id": "S2", "category": "produce", "quantity_kg": 50.0, "expiry_hours": 24.0, "lat": 18.52, "lon": 73.85},
        ],
        "ngos": [
            {"id": "N1", "accepted_categories": ["produce"], "demand_kg": 100.0, "storage_capacity_kg": 100.0, "priority": 1, "lat": 18.53, "lon": 73.86}
        ]
    }

    # Case 1: S1 has indicator=0 with kg omitted (0 kg); S2 has indicator=1 with kg omitted (50 kg)
    alloc = [
        {"source": "S1", "ngo": "N1", "indicator": 0},
        {"source": "S2", "ngo": "N1", "indicator": 1},
    ]
    val = validator.validate_allocation(instance, alloc, model_type="binary_capacity")
    assert val["is_valid"], f"Expected valid, got violations: {val['violations']}"
    assert val["metrics"]["total_allocated_kg"] == 50.0
    assert val["metrics"]["num_shipments"] == 1
    assert val["metrics"]["ngo_load_kg"]["N1"] == 50.0

    # Case 2: All indicators 0 with kg omitted
    alloc_zero = [
        {"source": "S1", "ngo": "N1", "indicator": 0},
        {"source": "S2", "ngo": "N1", "indicator": 0},
    ]
    val_zero = validator.validate_allocation(instance, alloc_zero, model_type="binary_capacity")
    assert val_zero["is_valid"], f"Expected valid, got violations: {val_zero['violations']}"
    assert val_zero["metrics"]["total_allocated_kg"] == 0.0
    assert val_zero["metrics"]["num_shipments"] == 0

    # Case 3: Multiple zero indicators for same source does NOT violate binary exclusivity
    alloc_multi_zero = [
        {"source": "S1", "ngo": "N1", "indicator": 0},
        {"source": "S1", "ngo": "N1", "indicator": 0},
    ]
    val_multi = validator.validate_allocation(instance, alloc_multi_zero, model_type="binary_capacity")
    assert val_multi["is_valid"], f"Expected valid, got violations: {val_multi['violations']}"
    assert val_multi["metrics"]["total_allocated_kg"] == 0.0


def test_validator_rejects_negative_quantities_and_invalid_coordinates():
    """Regression Test: Validator rejects negative capacities/supplies and out-of-range lat/lon."""
    bad_src = {
        "sources": [{"id": "S1", "category": "produce", "quantity_kg": -10.0, "expiry_hours": 12.0, "lat": 95.0, "lon": 73.8}],
        "ngos": [{"id": "N1", "accepted_categories": ["produce"], "demand_kg": -5.0, "storage_capacity_kg": -20.0, "priority": 1, "lat": 18.5, "lon": 190.0}]
    }
    res = validator.validate_allocation(bad_src, [], model_type="continuous")
    assert not res["is_valid"]
    assert any("negative quantity_kg" in v for v in res["violations"])
    assert any("negative demand_kg" in v for v in res["violations"])
    assert any("negative storage_capacity_kg" in v for v in res["violations"])
    assert any("latitude" in v for v in res["violations"])
    assert any("longitude" in v for v in res["violations"])


def test_build_qubo_handles_none_expiry_safely():
    """Regression Test: build_qubo defaults expiry_hours=None to 24h without TypeError."""
    inst = {
        "sources": [{"id": "S1", "category": "produce", "quantity_kg": 40.0, "expiry_hours": None, "lat": 18.52, "lon": 73.85}],
        "ngos": [{"id": "N1", "accepted_categories": ["produce"], "demand_kg": 50.0, "storage_capacity_kg": 50.0, "priority": 2, "lat": 18.53, "lon": 73.86}]
    }
    qp, var_names = quantum_solver.build_qubo(inst)
    assert qp.get_num_binary_vars() == 1
    assert ("S1", "N1") in var_names




