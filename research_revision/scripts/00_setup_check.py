"""
00_setup_check.py — Verify the research venv has the required packages
and that genuine QAOA imports succeed BEFORE running any experiment.

Run from repository root with the research venv active:
    python research_revision/scripts/00_setup_check.py

Exits with code 1 on any missing import or version mismatch.
"""
import sys
import importlib
import hashlib
import json
from pathlib import Path

REQUIRED = {
    "qiskit":               "0.45.3",
    "qiskit_aer":           "0.13.3",
    "qiskit_algorithms":    "0.2.2",
    "qiskit_optimization":  "0.6.1",
    "numpy":                None,  # any <2 is fine
    "scipy":                None,
}

print("=" * 60)
print("SproutQ Research Environment Check")
print("=" * 60)
print(f"Python {sys.version}")
print(f"Executable: {sys.executable}")
print()

failures = []

for mod, expected_version in REQUIRED.items():
    try:
        m = importlib.import_module(mod)
        ver = getattr(m, "__version__", "unknown")
        ok = (expected_version is None) or (ver == expected_version)
        status = "OK" if ok else f"VERSION MISMATCH (expected {expected_version})"
        print(f"  {'OK  ' if ok else 'WARN'} {mod}=={ver}  {'' if ok else status}")
        if not ok:
            failures.append(f"{mod}: got {ver}, expected {expected_version}")
    except ImportError as e:
        print(f"  FAIL {mod}: {e}")
        failures.append(str(e))

print()

# Verify the specific classes used in the research runner can be imported
critical_imports = [
    ("qiskit.primitives",                   "Sampler"),
    ("qiskit_algorithms",                   "QAOA"),
    ("qiskit_algorithms.optimizers",        "COBYLA"),
    ("qiskit_optimization.algorithms",      "MinimumEigenOptimizer"),
    ("qiskit_optimization.converters",      "QuadraticProgramToQubo"),
    ("qiskit_optimization",                 "QuadraticProgram"),
]

print("Critical class imports:")
for modname, clsname in critical_imports:
    try:
        mod = importlib.import_module(modname)
        cls = getattr(mod, clsname)
        print(f"  OK   {modname}.{clsname}")
    except Exception as e:
        print(f"  FAIL {modname}.{clsname}: {e}")
        failures.append(f"{modname}.{clsname}: {e}")

print()

# Verify the instance file exists
instance_path = Path("data/instance_4x4.json")
if not instance_path.exists():
    instance_path = Path("research_revision/data/original/instance_4x4.json")
if instance_path.exists():
    data = instance_path.read_bytes()
    sha = hashlib.sha256(data).hexdigest()
    print(f"Instance file: {instance_path}")
    print(f"  SHA-256: {sha}")
else:
    failures.append("instance_4x4.json not found in data/ or research_revision/data/original/")
    print("  FAIL: instance_4x4.json not found")

print()

if failures:
    print("SETUP CHECK FAILED — do not proceed with experiments:")
    for f in failures:
        print(f"  - {f}")
    sys.exit(1)
else:
    print("All checks passed. Proceed to experiment scripts.")
    sys.exit(0)

