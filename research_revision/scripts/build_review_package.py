import os
import sys
import json
import hashlib
import zipfile
import datetime
from pathlib import Path

REPO_ROOT = Path(r"C:\Users\Omkar\Desktop\Hack4Hummanity")

# All files to package (59 files total)
PACKAGE_FILES = [
    # Top-level documentation & core reports
    "SYSTEM_INVENTORY.md",
    "REVIEWER_RESPONSE_EVIDENCE.md",
    "QAOA_RESULTS_SUMMARY.md",
    "PRIORITIZED_IMPROVEMENT_PLAN.md",
    "README.md",
    "MANIFEST.md",
    # Audit documentation
    "research_revision/DISTRIBUTION_AUDIT.md",
    "research_revision/EXTRACTION_AND_STATISTICS_AUDIT.md",
    "research_revision/QAOA_PROVENANCE.md",
    # Core system source code
    "src/classical_solver.py",
    "src/quantum_solver.py",
    "src/validator.py",
    "src/weather_service.py",
    "src/generate_data.py",
    "src/compare.py",
    "src/api.py",
    # Frontend assets for integration verification
    "frontend/package.json",
    "frontend/src/App.jsx",
    "frontend/src/utils/api.js",
    "frontend/src/screens/SolveScreen.jsx",
    "frontend/src/screens/BenchmarkScreen.jsx",
    "frontend/src/context/AppContext.jsx",
    # Research scripts
    "research_revision/scripts/05c_postprocess_distribution.py",
    "research_revision/scripts/06_reviewer_evaluations.py",
    "research_revision/scripts/07_qaoa_bounded_investigation.py",
    "research_revision/scripts/08_check_qubo_polynomial.py",
    "research_revision/scripts/00_setup_check.py",
    "research_revision/scripts/01_validate_instance.py",
    "research_revision/scripts/02_qaoa_pilot.py",
    "research_revision/scripts/03_qaoa_20seeds.py",
    # Experimental raw outputs & verified audit statistics
    "research_revision/results/raw/reviewer_evaluations.json",
    "research_revision/results/raw/qaoa_investigation.json",
    "research_revision/results/raw/penalty_polynomial_audit.json",
    "research_revision/results/raw/05d_audit_stats.json",
    "research_revision/results/raw/qaoa_20seeds_20261105T111128Z.json",
    "research_revision/results/raw/qaoa_20seeds_20261105T111128Z.csv",
    "research_revision/results/raw/qaoa_20seeds_statistics.json",
    "research_revision/results/raw/qaoa_distribution_comparison_20261106T064738Z.csv",
    "research_revision/results/raw/qaoa_distribution_postprocess_20261106T064738Z.json",
    "research_revision/results/raw/qaoa_pilot_20261105T060155Z.json",
    "research_revision/results/raw/qaoa_pilot_distribution_postprocess_20261106T062109Z.json",
    "research_revision/results/raw/qubo_ising_offset.json",
    # Input instances evaluated in benchmarks & weather ablation
    "data/instance_4x4.json",
    "data/instance_bottleneck.json",
    "data/instance_6x4.json",
    "data/instance_8x6.json",
    "data/instance_8x8.json",
    "data/instance_16x16.json",
    "data/instance_25x15.json",
    "data/instance_50x30.json",
    "data/instance_100x50.json",
    # Archived original instances for historical comparison
    "research_revision/data/original/instance_4x4.json",
    "research_revision/data/original/instance_25x15.json",
    # Regression & integration tests
    "tests/test_allocation_edge_cases.py",
    "tests/test_api_integration.py",
    "tests/test_backend_sync.py",
    "test_backend_sync.py",
    # Test logs & reproduction traces
    "tests/pytest_output.txt",
    "tests/backend_sync_output.txt",
]

def compute_raw_sha256(filepath: Path) -> str:
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()

def compute_lf_sha256(filepath: Path) -> str:
    raw = filepath.read_bytes()
    lf_bytes = raw.replace(b"\r\n", b"\n")
    return hashlib.sha256(lf_bytes).hexdigest()

def compute_canonical_sha256(filepath: Path) -> str:
    with open(filepath, "r", encoding="utf-8") as f:
        d = json.load(f)
    canon_bytes = json.dumps(d, sort_keys=True).encode("utf-8")
    return hashlib.sha256(canon_bytes).hexdigest()

# First, compute hashes of all packaged files (excluding MANIFEST.md itself)
file_stats = {}
for rel_path in PACKAGE_FILES:
    if rel_path == "MANIFEST.md":
        continue
    p = REPO_ROOT / rel_path
    if not p.exists():
        raise FileNotFoundError(f"Missing required package file: {rel_path}")
    file_stats[rel_path] = {
        "size": p.stat().st_size,
        "sha256": compute_raw_sha256(p),
    }

# Build MANIFEST.md
now_iso = datetime.datetime.now(datetime.timezone.utc).isoformat()

manifest_lines = [
    "# SproutQ Independent Review Package: Manifest & Verification Record",
    "",
    f"**Generated:** {now_iso}",
    "**Target Package:** `SproutQ_review_package.zip`",
    f"**Total Contained Files:** {len(PACKAGE_FILES)}",
    "",
    "---",
    "",
    "## 1. Environment & Generating Tooling",
    "",
    "| Component | Installed / Generating Version | Purpose / Role |",
    "| :--- | :--- | :--- |",
    "| **System Python** | Python 3.13.7 (win32) | Web service, FastAPI backend, PuLP LP solver, Pytest suite |",
    "| **Research Environment** | Python 3.11.6 (`research_revision/envs/qaoa_env`) | Isolated Qiskit QAOA execution & statevector distribution evaluation |",
    "| **Qiskit** | 0.45.3 | Quantum circuit construction & QAOA parameter evaluation |",
    "| **qiskit-aer** | 0.13.3 | Classical Aer simulator backend |",
    "| **qiskit-algorithms** | 0.2.2 | QAOA, COBYLA optimizer, MinimumEigenOptimizer primitives |",
    "| **qiskit-optimization** | 0.6.1 | QuadraticProgram, QuadraticProgramToQubo conversion |",
    "| **PuLP** | 2.8.0 (qaoa_env) / 3.3.2 (system) | Classical Linear Programming (Continuous LP) & Branch-and-Cut (CBC MILP) |",
    "| **Coin-or CBC** | 2.10.x | Bound solver for exact capacity-constrained integer programs |",
    "| **NumPy** | 1.26.4 | Exact brute-force verification and vector matrix operations |",
    "| **Pytest** | 9.0.1 | Allocation edge case validation & API integration test suite |",
    "",
    "---",
    "",
    "## 2. Reproduction Commands",
    "",
    "### A. Run Allocation Edge Case & Validator Regression Tests",
    "```bash",
    "python -m pytest tests/test_allocation_edge_cases.py -v",
    "```",
    "",
    "### B. Run API-Level Integration Tests (Handler Selection & Explicit Unverified Skip)",
    "```bash",
    "python -m pytest tests/test_api_integration.py -v",
    "```",
    "",
    "### C. Run Full Test Suite (19 Passed, 1 Skipped)",
    "```bash",
    "python -m pytest tests/ -v",
    "```",
    "",
    "### D. Run Backend Synchronous Solver & Flow Verification",
    "```bash",
    "python test_backend_sync.py",
    "```",
    "",
    "### E. Run Weather Urgency Ablation & Classical LP Scaling Benchmarks",
    "```bash",
    "python research_revision/scripts/06_reviewer_evaluations.py",
    "```",
    "",
    "### F. Run QUBO / Ising Polynomial Audit & Penalty Double-Counting Proof",
    "```bash",
    "research_revision/envs/qaoa_env/Scripts/python.exe research_revision/scripts/08_check_qubo_polynomial.py",
    "```",
    "",
    "### G. Run Deterministic Distribution Postprocessing",
    "```bash",
    "research_revision/envs/qaoa_env/Scripts/python.exe research_revision/scripts/05c_postprocess_distribution.py",
    "```",
    "",
    "---",
    "",
    "## 3. Package File Registry & Cryptographic Hashes (SHA-256)",
    "",
    "*(Note: MANIFEST.md's self-hash is intentionally omitted from this table to avoid circular reference).* ",
    "",
    "| Package Path | File Size (Bytes) | SHA-256 Checksum | Description / Role |",
    "| :--- | :--- | :--- | :--- |",
    "| `MANIFEST.md` | [Package Manifest] | [Self-hash omitted to avoid circularity] | Independent verification manifest |",
]

for rel_path in PACKAGE_FILES:
    if rel_path == "MANIFEST.md":
        continue
    st = file_stats[rel_path]
    manifest_lines.append(f"| `{rel_path}` | {st['size']:,} | `{st['sha256']}` | Verified review asset |")

manifest_lines.extend([
    "",
    "---",
    "",
    "## 4. Input Provenance, Hash Disambiguation & Vehicle Capacities",
    "",
    "To eliminate ambiguity across operating systems, git configurations, and serializations, this table distinguishes:",
    "1. **Raw On-Disk SHA-256:** Byte-for-byte hash on the local filesystem (includes CRLF newlines on Windows).",
    "2. **LF-Normalized SHA-256:** Hash with newlines normalized to UNIX standard (`\\n`), matching Git object/Linux environments.",
    "3. **Canonical-JSON SHA-256:** Hash of the minified, key-sorted JSON structure (invariant to formatting and whitespace).",
    "",
    "| Input File | Raw On-Disk SHA-256 (CRLF) | LF-Normalized SHA-256 (UNIX) | Canonical JSON SHA-256 | Vehicle Capacities | Total Supply / Demand | Experiments Depending on This Input |",
    "| :--- | :--- | :--- | :--- | :--- | :--- | :--- |",
    f"| `data/instance_4x4.json` (frozen) | `{file_stats['data/instance_4x4.json']['sha256']}` | `{compute_lf_sha256(REPO_ROOT / 'data/instance_4x4.json')}` | `{compute_canonical_sha256(REPO_ROOT / 'data/instance_4x4.json')}` | [100, 250] kg | Supply: 535.0 kg<br>Demand: 570.0 kg | Core application solver, API endpoints, LP Scaling 4x4 benchmark, Weather Ablation Case A (unconstrained). |",
    f"| `research_revision/data/original/instance_4x4.json` | `{file_stats['research_revision/data/original/instance_4x4.json']['sha256']}` | `{compute_lf_sha256(REPO_ROOT / 'research_revision/data/original/instance_4x4.json')}` | `{compute_canonical_sha256(REPO_ROOT / 'research_revision/data/original/instance_4x4.json')}` | [100, 150] kg | Supply: 535.0 kg<br>Demand: 570.0 kg | Historical QAOA 20-seed campaign and distribution postprocessing (05c, 07). *Note: Vehicle capacities do not enter the binary QUBO/QAOA model.* |",
    f"| `data/instance_bottleneck.json` | `{file_stats['data/instance_bottleneck.json']['sha256']}` | `{compute_lf_sha256(REPO_ROOT / 'data/instance_bottleneck.json')}` | `{compute_canonical_sha256(REPO_ROOT / 'data/instance_bottleneck.json')}` | [150.0] kg | Supply: 200.0 kg<br>Demand: 100.0 kg<br>Capacity: 100.0 kg | Weather Urgency Ablation Case B (capacity bottleneck: perishable cooked meals vs shelf-stable canned goods). |",
    f"| `data/instance_25x15.json` | `{file_stats['data/instance_25x15.json']['sha256']}` | `{compute_lf_sha256(REPO_ROOT / 'data/instance_25x15.json')}` | `{compute_canonical_sha256(REPO_ROOT / 'data/instance_25x15.json')}` | [100, 250, 100, 100, 150, 100, 100, 250] kg | Supply: 3,015.8 kg<br>Demand: 1,820.0 kg | Classical LP scaling benchmark (ships 1,820.0 kg, 100% demand satisfaction). |",
    f"| `research_revision/data/original/instance_25x15.json` | `{file_stats['research_revision/data/original/instance_25x15.json']['sha256']}` | `{compute_lf_sha256(REPO_ROOT / 'research_revision/data/original/instance_25x15.json')}` | `{compute_canonical_sha256(REPO_ROOT / 'research_revision/data/original/instance_25x15.json')}` | [250, 250, 150, 150, 100, 250, 250, 250] kg | Supply: 3,135.9 kg<br>Demand: 1,188.8 kg | Historical preliminary LP record (ships 1,045.9 kg, 88.0% demand satisfaction). |",
    "",
    "---",
    "",
    "## 5. Disclosures, Provenance Clarifications & Limitations",
    "",
    "1. **QAOA Distribution Reconstruction Reruns Optimization:** The distribution postprocessing script (`05c_postprocess_distribution.py`) **reruns the optimization** from deterministic seeds (`algorithm_globals.random_seed = seed`) using recorded parameters. It is **not** a direct evaluation of saved original final angles, because full floating-point precision angles were not logged in the historical 20-run log files. Reconstructed statevectors and distribution statistics reflect re-executed optimizations under identical configuration.",
    "2. **Quantum Execution is Classical Simulation:** All QAOA results were obtained via classical statevector simulation (`qiskit.primitives.Sampler` on CPU), not on physical quantum processing units (QPUs).",
    "3. **Capacity-Constrained Binary Model was Solved Classically:** The capacity-constrained binary allocation model was evaluated **strictly via classical branch-and-cut MILP** (`classical_solver.solve_binary_capacity_constrained`), not on QAOA. Encoding recipient capacity constraints into QUBO requires ~32 slack qubits, which exceeds classical statevector simulation capabilities (>20 qubits).",
    "4. **Weather Prioritization is a Planning Heuristic:** The thermal urgency multiplier ($S_m = 2.0125$) is an optimization heuristic in the linear objective; it illustrates algorithmic re-prioritization under thermal decay in the constructed capacity bottleneck scenario and does **not** represent measured laboratory food-waste reduction. On the unconstrained 4×4 instance, network capacity accommodates all source supplies across viable edges without inter-recipient competition, so all available food is dispatched identically under both policies; this is an instance-specific geometric property and not a general principle.",
    "5. **HTTP Solver/Frontend Integration Remains Explicitly Unverified:** In the Windows sandbox environment, loopback socket binding (`socket.socketpair()`) is restricted. While backend solver logic, routing handlers, and validation have been verified in-process, end-to-end HTTP solver/frontend integration remains explicitly unverified.",
    "",
])

manifest_content = "\n".join(manifest_lines) + "\n"
manifest_path = REPO_ROOT / "MANIFEST.md"
with open(manifest_path, "w", encoding="utf-8") as f:
    f.write(manifest_content)

print("MANIFEST.md generated without circular self-hash.")

# Now build SproutQ_review_package.zip
zip_path = REPO_ROOT / "SproutQ_review_package.zip"
with zipfile.ZipFile(zip_path, "w", zipfile.ZIP_DEFLATED) as zf:
    for rel_path in PACKAGE_FILES:
        p = REPO_ROOT / rel_path
        zf.write(p, arcname=rel_path)

print(f"SproutQ_review_package.zip created successfully: {zip_path.stat().st_size:,} bytes, {len(PACKAGE_FILES)} files.")
