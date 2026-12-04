"""
API & Backend Handler Test Suite for SproutQ Platform.

1. In-process Backend Handler Tests:
   Verifies backend solver execution handlers directly:
   - Classical continuous LP handler (_run_classical_solver)
   - Binary capacity-constrained handler (_run_classical_solver)
   - Baseline separable binary handler (_run_classical_solver)
   - Quantum solver unavailable handling (_run_quantum_solver)
   - Solver comparison handler (_run_comparison)
   - Instance validation error handling

2. HTTP Network Integration Test:
   Tests real HTTP requests to the FastAPI ASGI application when permitted
   by the OS environment. If loopback networking / socketpair is restricted
   (e.g., Windows sandbox), marks HTTP integration explicitly as unverified.
"""

import os
import sys
import socket
import pytest

_src_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src"))
if _src_dir not in sys.path:
    sys.path.insert(0, _src_dir)

import api
import classical_solver
import validator


# ---------------------------------------------------------------------------
# 1. In-Process Backend Handler Tests (Accurately Labeled)
# ---------------------------------------------------------------------------
def test_backend_handler_classical_solver_selection():
    """Handler Test: Verifies solver selection across continuous, capacity-constrained, and baseline models."""
    inst = classical_solver.load_instance("data/instance_4x4.json")

    # Continuous LP
    res_cont = api._run_classical_solver(inst, weather=None, model_type="continuous")
    assert res_cont["status"] == "Optimal"
    assert res_cont["validation"]["is_valid"] is True
    assert res_cont["total_shipped_kg"] > 0

    # Capacity-constrained binary
    res_cap = api._run_classical_solver(inst, weather=None, model_type="binary_capacity")
    assert res_cap["status"] == "Optimal"
    assert res_cap["validation"]["is_valid"] is True

    # Baseline separable binary
    res_base = api._run_classical_solver(inst, weather=None, model_type="binary_baseline")
    assert res_base["status"] == "Optimal"
    assert res_base["objective_value"] == 100.9746


def test_backend_handler_quantum_unavailable_handling():
    """Handler Test: Quantum solver reports honest UNAVAILABLE_NO_QISKIT without mock fallbacks."""
    inst = classical_solver.load_instance("data/instance_4x4.json")
    res_q = api._run_quantum_solver(inst, reps=2, weather=None)
    assert res_q["status"] == "UNAVAILABLE_NO_QISKIT"
    assert res_q["is_qaoa"] is False
    assert res_q["objective_value"] is None
    assert "Qiskit" in res_q["error"]


def test_backend_handler_comparison_flow():
    """Handler Test: End-to-end multi-solver comparison handler."""
    inst = classical_solver.load_instance("data/instance_4x4.json")
    res_comp = api._run_comparison(inst, weather=None)
    assert "comparison" in res_comp
    assert res_comp["comparison"]["exact_optimum"] == 100.9746
    assert res_comp["classical_ilp"]["status"] == "Optimal"


def test_backend_handler_validation_error_on_invalid_instance():
    """Handler Test: Validator catches and rejects malformed/negative inputs."""
    invalid_inst = {
        "sources": [{"id": "S1", "category": "produce", "quantity_kg": -50.0, "expiry_hours": -1.0, "lat": 18.5, "lon": 73.8}],
        "ngos": [],
    }
    val_res = validator.validate_allocation(
        invalid_inst,
        [{"source": "S1", "ngo": "N1", "kg": 50.0}],
        model_type="continuous"
    )
    assert val_res["is_valid"] is False
    assert len(val_res["violations"]) > 0


# ---------------------------------------------------------------------------
# 2. HTTP Network Integration Test
# ---------------------------------------------------------------------------
def test_real_http_requests_integration():
    """HTTP Integration Test: Tests an actual running localhost server over HTTP."""
    if os.environ.get("VERIFY_LIVE_HTTP") != "1":
        pytest.skip(
            "HTTP integration unverified: loopback socket networking restricted in sandboxed environment "
            "(set VERIFY_LIVE_HTTP=1 in an unsandboxed environment to execute)."
        )

    import json
    from urllib.request import urlopen
    with urlopen(os.environ.get("LIVE_API_URL", "http://127.0.0.1:8000") + "/health", timeout=10) as res:
        assert res.status == 200
        assert json.load(res)["status"] == "ok"
