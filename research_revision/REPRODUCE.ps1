# Reproduction Commands — SproutQ QAOA Research Experiment
# Windows PowerShell, run from the repository root.
# Assumes Python 3.11 is installed at the path shown.
# Do NOT activate the application environment first.

# ============================================================
# Step 0: One-time — Create and populate the research venv
# ============================================================

$PYTHON311 = "C:\Users\Omkar\AppData\Local\Programs\Python\Python311\python.exe"
$VENV      = "C:\Users\Omkar\Desktop\Hack4Hummanity\research_revision\envs\qaoa_env"
$REPO      = "C:\Users\Omkar\Desktop\Hack4Hummanity"

# Create venv (Python 3.11, compatible with qiskit==0.45.3)
& $PYTHON311 -m venv $VENV

# Install pinned packages (requires network)
& "$VENV\Scripts\pip.exe" install -r "$REPO\research_revision\envs\requirements_qaoa.txt"

# ============================================================
# Step 1: Verify setup (from repo root)
# ============================================================
Set-Location $REPO
& "$VENV\Scripts\python.exe" research_revision/scripts/00_setup_check.py

# ============================================================
# Step 2: Validate instance and exact reference
# ============================================================
# Note: this script uses only numpy/stdlib — also works with system python
& "$VENV\Scripts\python.exe" research_revision/scripts/01_validate_instance.py

# ============================================================
# Step 3: QAOA pilot (single run, seed=42)
# ============================================================
& "$VENV\Scripts\python.exe" research_revision/scripts/02_qaoa_pilot.py

# ============================================================
# Step 4: 20-seed QAOA experiment
# ============================================================
& "$VENV\Scripts\python.exe" research_revision/scripts/03_qaoa_20seeds.py

# ============================================================
# Step 5: LP validation
# ============================================================
# Note: also works with system python if pulp is installed there
& "$VENV\Scripts\python.exe" research_revision/scripts/04_validate_lp.py

# ============================================================
# Results location
# ============================================================
# All outputs: research_revision/results/raw/
# - instance_4x4_validated.json   (instance hash + exact optimum)
# - qaoa_pilot_<timestamp>.json   (pilot run, full trace)
# - qaoa_20seeds_<timestamp>.json (20-seed results)
# - qaoa_20seeds_<timestamp>.csv  (per-run summary)
# - lp_validated_<timestamp>.json (LP with full-precision allocations)

# ============================================================
# Notes
# ============================================================
# - Scripts 02 and 03 hard-fail if Qiskit is not importable.
# - Scripts 02 and 03 do NOT import from src/quantum_solver.py.
# - Timing uses time.monotonic() exclusively.
# - Primary QAOA extraction: most-probable bitstring (result.x from MinimumEigenOptimizer).
# - Any best-feasible diagnostic search is separately labelled in output.
# - COBYLA maxiter controls maximum function evaluations (scipy maxfun parameter).
# - Statevector Sampler: exact amplitudes, no shot noise.

