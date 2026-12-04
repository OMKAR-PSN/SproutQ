"""
05_build_sanket_review_archive.py — SproutQ SANKET 2026
========================================================
Assemble the standalone, license-audited SANKET 2026 peer-review archive:
  - Generates `sanket_2026/SANKET_2026_MANIFEST.md` (with self-hash omitted to
    prevent circularity; verified raw SHA-256 for every other packaged file plus
    LF-normalized and canonical-JSON digests for core scenarios and results).
  - Writes `sanket_2026_review_package.zip` at the repository root containing
    both root `SANKET_2026_MANIFEST.md` and `sanket_2026/SANKET_2026_MANIFEST.md`.
  - Preserves historical files (`SproutQ_IEEE_Research_Paper.docx`,
    `SproutQ_review_package.zip`, `MANIFEST.md`, `tests/pytest_output.txt`,
    `tests/backend_sync_output.txt`, `src/`, `data/`, `research_revision/`)
    strictly unmodified and does NOT rerun experiment scripts.
  - Excludes `research_revision/envs/qaoa_env/`, `__pycache__/`, `.git/`,
    `node_modules/`, `.env`, `*.docx`, `SproutQ_review_package.zip`, `MANIFEST.md`,
    and the 8 third-party `*_rows.json` dumps whose Socrata metadata specifies
    `SEE_TERMS_OF_USE` or `licenseId=None` (retaining them locally on disk with
    documented source URLs, byte counts, and SHA-256 checksums for external fetch).
"""

from __future__ import annotations

import datetime
import hashlib
import json
import zipfile
from pathlib import Path
from typing import Dict, List

REPO_ROOT = Path(__file__).resolve().parents[2]
MANIFEST_REL = "sanket_2026/SANKET_2026_MANIFEST.md"
MANIFEST_ROOT_ARC = "SANKET_2026_MANIFEST.md"
ARCHIVE_PATH = REPO_ROOT / "sanket_2026_review_package.zip"

# Third-party Socrata row dumps omitted from redistribution (metadata lacks an explicit
# open SPDX identifier or states SEE_TERMS_OF_USE). Preserved locally & documented below.
EXCLUDED_RAW_CANDIDATE_ROWS: Dict[str, Dict[str, str]] = {
    "sanket_2026/raw_data/candidates/de_drmh_cny3_rows.json": {
        "license_meta": "licenseId=None (Delaware FirstMap / data.delaware.gov)",
        "url": "https://data.delaware.gov/resource/drmh-cny3.json?$limit=2000",
    },
    "sanket_2026/raw_data/candidates/de_ykhe_m9et_rows.json": {
        "license_meta": "licenseId=None (Delaware FirstMap / data.delaware.gov)",
        "url": "https://data.delaware.gov/resource/ykhe-m9et.json?$limit=2000",
    },
    "sanket_2026/raw_data/candidates/de_wbsg_xczp_rows.json": {
        "license_meta": "licenseId=None (Delaware FirstMap / data.delaware.gov)",
        "url": "https://data.delaware.gov/resource/wbsg-xczp.json?$limit=1000",
    },
    "sanket_2026/raw_data/candidates/de_6jxt_rimh_rows.json": {
        "license_meta": "licenseId=None (Delaware FirstMap / data.delaware.gov)",
        "url": "https://data.delaware.gov/resource/6jxt-rimh.json?$limit=1000",
    },
    "sanket_2026/raw_data/candidates/de_n977_zz2f_rows.json": {
        "license_meta": "licenseId=None (Delaware FirstMap / data.delaware.gov)",
        "url": "https://data.delaware.gov/resource/n977-zz2f.json?$limit=1000",
    },
    "sanket_2026/raw_data/candidates/nyc_4kc9_zrs2_rows.json": {
        "license_meta": "licenseId=None (NYC Open Data Terms of Use)",
        "url": "https://data.cityofnewyork.us/resource/4kc9-zrs2.json?$limit=2000",
    },
    "sanket_2026/raw_data/candidates/nyc_mpqk_skis_rows.json": {
        "license_meta": "licenseId=None (NYC Open Data Terms of Use)",
        "url": "https://data.cityofnewyork.us/resource/mpqk-skis.json?$limit=2000",
    },
    "sanket_2026/raw_data/candidates/mesa_p4v3_2bab_rows.json": {
        "license_meta": "SEE_TERMS_OF_USE (City of Mesa Open Data)",
        "url": "https://citydata.mesaaz.gov/resource/p4v3-2bab.json?$limit=1000",
    },
}


def compute_raw_sha256(filepath: Path) -> str:
    h = hashlib.sha256()
    with filepath.open("rb") as f:
        while chunk := f.read(65536):
            h.update(chunk)
    return h.hexdigest()


def compute_lf_sha256(filepath: Path) -> str:
    return hashlib.sha256(filepath.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def compute_canonical_sha256(filepath: Path) -> str:
    obj = json.loads(filepath.read_text(encoding="utf-8"))
    return hashlib.sha256(json.dumps(obj, sort_keys=True).encode("utf-8")).hexdigest()


def collect_package_files() -> List[str]:
    files: List[str] = []

    # 1. Top-level documentation, dependencies, manuscript baseline dump, & sync script
    root_files = [
        "LICENSE",
        "README.md",
        "requirements.txt",
        "REVIEWER_RESPONSE_EVIDENCE.md",
        "QAOA_RESULTS_SUMMARY.md",
        "SYSTEM_INVENTORY.md",
        "PRIORITIZED_IMPROVEMENT_PLAN.md",
        "sanket_2026_manuscript_dump.txt",
        "test_backend_sync.py",
    ]
    files.extend(root_files)

    # 2. Core backend solver, weather, validator, data generator, & API modules
    for p in sorted((REPO_ROOT / "src").glob("*.py")):
        files.append(p.relative_to(REPO_ROOT).as_posix())

    # 3. Repository canonical & scaling JSON instances
    for p in sorted((REPO_ROOT / "data").glob("*.json")):
        files.append(p.relative_to(REPO_ROOT).as_posix())

    # 4. Automated test suite & preserved historical baseline test snapshots
    for p in sorted((REPO_ROOT / "tests").iterdir()):
        if p.is_file() and p.suffix in {".py", ".txt"}:
            files.append(p.relative_to(REPO_ROOT).as_posix())

    # 5. Historical research_revision audit docs, original inputs, scripts, env pin, & raw outputs
    rr_docs = [
        "research_revision/DISTRIBUTION_AUDIT.md",
        "research_revision/EXPERIMENT_PLAN.md",
        "research_revision/EXTRACTION_AND_STATISTICS_AUDIT.md",
        "research_revision/QAOA_PROVENANCE.md",
        "research_revision/README.md",
        "research_revision/REPOSITORY_AUDIT.md",
        "research_revision/REPRODUCE.ps1",
        "research_revision/envs/requirements_qaoa.txt",
    ]
    files.extend(rr_docs)
    for p in sorted((REPO_ROOT / "research_revision" / "data" / "original").glob("*.json")):
        files.append(p.relative_to(REPO_ROOT).as_posix())
    for p in sorted((REPO_ROOT / "research_revision" / "scripts").glob("*.py")):
        files.append(p.relative_to(REPO_ROOT).as_posix())
    for p in sorted((REPO_ROOT / "research_revision" / "results" / "raw").iterdir()):
        if p.is_file():
            files.append(p.relative_to(REPO_ROOT).as_posix())

    # 6. Complete sanket_2026 study directory (excluding __pycache__ & omitted *_rows.json)
    for p in sorted((REPO_ROOT / "sanket_2026").rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(REPO_ROOT).as_posix()
        if "__pycache__" in p.parts:
            continue
        if rel == MANIFEST_REL:
            continue
        if rel in EXCLUDED_RAW_CANDIDATE_ROWS:
            continue
        files.append(rel)

    # Deduplicate while preserving deterministic order
    seen = set()
    ordered: List[str] = []
    for rel in files:
        if rel not in seen:
            full = REPO_ROOT / rel
            if not full.exists():
                raise FileNotFoundError(f"Expected archive file does not exist: {rel}")
            seen.add(rel)
            ordered.append(rel)
    return ordered


def role_label(rel: str) -> str:
    if rel.startswith("sanket_2026/docs/test_outputs/"):
        return "Current verbatim test / check output (Nov 11)"
    if rel.startswith("sanket_2026/docs/"):
        return "SANKET 2026 report, audit, or git baseline"
    if rel.startswith("sanket_2026/data/"):
        return "Frozen scenario input, assumption, or manifest"
    if rel.startswith("sanket_2026/scripts/"):
        return "SANKET 2026 discovery, experiment, or packaging script"
    if rel.startswith("sanket_2026/results/"):
        return "SANKET 2026 classical / QUBO output or table"
    if rel.startswith("sanket_2026/raw_data/"):
        if "openmeteo_" in rel:
            return "Open-Meteo weather JSON (CC BY 4.0 non-commercial)"
        if "seattle_" in rel:
            return "Seattle Food Bank JSON / meta (PUBLIC_DOMAIN)"
        if "zenodo_" in rel or "dataverse_" in rel:
            return "Scholarly open repository record / schema (CC0 / CC-BY-4.0)"
        return "Public portal metadata, catalog query, or inspection manifest"
    if rel.startswith("research_revision/results/raw/"):
        return "Historical 15q QAOA / LP raw output, trace, or distribution"
    if rel.startswith("research_revision/scripts/"):
        return "Historical research_revision experiment script"
    if rel.startswith("research_revision/data/original/"):
        return "Preserved historical original input instance"
    if rel.startswith("research_revision/"):
        return "Historical audit report, REPRODUCE.ps1, or env spec"
    if rel.startswith("src/"):
        return "Core SproutQ solver / weather / validator / API source"
    if rel.startswith("data/"):
        return "Repository benchmark / stress instance JSON"
    if rel.startswith("tests/") or rel == "test_backend_sync.py":
        if rel.endswith(".txt"):
            return "Preserved historical test log snapshot (Nov 9)"
        return "Automated edge-case, API integration, or backend sync test"
    return "Top-level documentation, license, dependencies, or baseline dump"


def main() -> None:
    package_files = collect_package_files()

    # Compute hashes BEFORE generating MANIFEST so MANIFEST records exact digests.
    file_stats: Dict[str, Dict[str, object]] = {}
    for rel in package_files:
        p = REPO_ROOT / rel
        file_stats[rel] = {
            "size": p.stat().st_size,
            "sha256": compute_raw_sha256(p),
        }

    excluded_stats: Dict[str, Dict[str, object]] = {}
    for rel, meta in sorted(EXCLUDED_RAW_CANDIDATE_ROWS.items()):
        p = REPO_ROOT / rel
        if p.exists():
            excluded_stats[rel] = {
                "size": p.stat().st_size,
                "sha256": compute_raw_sha256(p),
                "license_meta": meta["license_meta"],
                "url": meta["url"],
            }
        else:
            excluded_stats[rel] = {
                "size": -1,
                "sha256": "MISSING_ON_DISK",
                "license_meta": meta["license_meta"],
                "url": meta["url"],
            }

    total_packaged_entries = len(package_files) + 2  # root SANKET_2026_MANIFEST.md + sanket_2026/SANKET_2026_MANIFEST.md
    now_iso = datetime.datetime.now(datetime.timezone.utc).isoformat()

    # Verify SCENARIOS_MANIFEST entries match disk
    sc_manifest = json.loads(
        (REPO_ROOT / "sanket_2026" / "data" / "scenarios" / "SCENARIOS_MANIFEST.json").read_text(encoding="utf-8")
    )

    lines: List[str] = [
        "# SproutQ SANKET 2026 — Standalone Peer-Review Archive Manifest",
        "",
        f"**Generated (UTC):** `{now_iso}`",
        "**Target Archive:** `sanket_2026_review_package.zip`",
        f"**Total Contained ZIP Entries:** `{total_packaged_entries}` (`{len(package_files)}` tracked repository assets + duplicate placement of this manifest at ZIP root `SANKET_2026_MANIFEST.md` and `sanket_2026/SANKET_2026_MANIFEST.md`)",
        "**Camera-Ready Manuscript:** `SproutQ_IEEE_Research_Paper.docx` intentionally preserved **unmodified** and **excluded** from this evidence archive.",
        "",
        "---",
        "",
        "## 1. Environments & Dependency Pinnings",
        "",
        "| Environment | Python Version | Locked Package Lists Included | Role in Archive |",
        "| --- | --- | --- | --- |",
        "| **System Application & Classical** | Python `3.13.7` (win32) | `requirements.txt`, `sanket_2026/docs/requirements_system_py313.txt`, `research_revision/results/raw/environment.json` | PuLP `3.3.2` / CBC LP & binary baselines, FastAPI/ASGI handlers, validator, `pytest 9.0.1` (`21 passed, 1 skipped`) |",
        "| **Isolated QAOA Simulator (`qaoa_env`)** | Python `3.11.6` | `research_revision/envs/requirements_qaoa.txt`, `sanket_2026/docs/requirements_qaoa_py311.txt`, `research_revision/results/raw/qaoa_environment.json` | Qiskit `0.45.3`, Qiskit Aer `0.13.3`, Qiskit Algorithms `0.2.2`, Qiskit Optimization `0.6.1`, NumPy `1.26.4`, SciPy `1.11.4`, PuLP `2.8.0` |",
        "",
        "---",
        "",
        "## 2. Reproduction & Verification Commands",
        "",
        "```powershell",
        "# A. Automated solver, validator & ASGI handler tests (Python 3.13; expect 21 passed, 1 skipped)",
        "python -m pytest tests/ -v",
        "python test_backend_sync.py",
        "",
        "# B. Isolated Qiskit 0.45.3 / Aer 0.13.3 environment verification",
        "research_revision\\envs\\qaoa_env\\Scripts\\python.exe research_revision/scripts/00_setup_check.py",
        "",
        "# C. SANKET 2026 classical ablations (166 runs), 13q Capacity-QUBO + QAOA, & summary export",
        "python sanket_2026/scripts/02_classical_baselines.py",
        "research_revision\\envs\\qaoa_env\\Scripts\\python.exe sanket_2026/scripts/03_qubo_verification.py",
        "python sanket_2026/scripts/04_export_summary_tables.py",
        "",
        "# D. Public portal/weather re-fetch & stats scripts (requires internet; subject to portal terms)",
        "python sanket_2026/scripts/01_discover_and_inspect_datasets.py",
        "python sanket_2026/scripts/01c_inspect_candidates.py",
        "python sanket_2026/scripts/01e_inspect_more_records.py",
        "",
        "# E. Historical 15q research_revision reproduction (see research_revision/REPRODUCE.ps1)",
        "research_revision\\envs\\qaoa_env\\Scripts\\python.exe research_revision/scripts/08_check_qubo_polynomial.py",
        "```",
        "",
        "---",
        "",
        "## 3. Core Scenario, Assumption & Result Digest Disambiguation",
        "",
        "Each file below lists its **Raw On-Disk SHA-256** (exact Windows bytes), **LF-Normalized SHA-256** (`\\r\\n` -> `\\n`), and **Canonical-JSON SHA-256** (`json.dumps(obj, sort_keys=True)`):",
        "",
        "| Artifact Path | Raw On-Disk SHA-256 | LF-Normalized SHA-256 | Canonical-JSON SHA-256 | Bytes |",
        "| --- | --- | --- | --- | ---: |",
    ]

    key_json_paths = [e["file"] for e in sc_manifest["scenarios"]] + [
        "sanket_2026/data/scenarios/SCENARIOS_MANIFEST.json",
        "sanket_2026/results/02_classical_baselines.json",
        "sanket_2026/results/03_qubo_verification.json",
        "data/instance_4x4.json",
        "data/instance_bottleneck.json",
        "research_revision/data/original/instance_4x4.json",
    ]
    for rel in key_json_paths:
        p = REPO_ROOT / rel
        lines.append(
            f"| `{rel}` | `{file_stats[rel]['sha256']}` | `{compute_lf_sha256(p)}` | `{compute_canonical_sha256(p)}` | {file_stats[rel]['size']:,} |"
        )

    lines.extend([
        "",
        "---",
        "",
        "## 4. Complete Package File Registry (`SHA-256` Verification)",
        "",
        "> *(Note: Both copies of `SANKET_2026_MANIFEST.md` omit their own self-hash intentionally to avoid circularity.)*",
        "",
        "| Archive Path | Size (Bytes) | Raw SHA-256 Checksum | Role / Description |",
        "| --- | ---: | --- | --- |",
        "| `SANKET_2026_MANIFEST.md` | — | `[Self-hash omitted to prevent circularity]` | Archive root copy of verification manifest |",
        "| `sanket_2026/SANKET_2026_MANIFEST.md` | — | `[Self-hash omitted to prevent circularity]` | Package Verification Manifest (in-repo canonical copy) |",
    ])

    for rel in package_files:
        st = file_stats[rel]
        lines.append(f"| `{rel}` | {st['size']:,} | `{st['sha256']}` | {role_label(rel)} |")

    lines.extend([
        "",
        "---",
        "",
        "## 5. Excluded Third-Party Raw Files & Reproducible Fetch Record",
        "",
        "The `8` Socrata row dumps below carry `licenseId=None` or `licenseId=SEE_TERMS_OF_USE` in source metadata. They are **preserved unmodified on the author's local filesystem** but **omitted from redistribution** inside `sanket_2026_review_package.zip`. None of them are read by `02_classical_baselines.py`, `03_qubo_verification.py`, `04_export_summary_tables.py`, or `tests/` (the `10` unique Delaware agency coordinates used in `delaware_10x10_july_heat_forecast.json` are already frozen inside that scenario JSON). Large/password-protected Zenodo objects (`10.5281/zenodo.23105385` `1.90 GB` parquet zip; protected `10.5281/zenodo.18354909` `.xlsx`) are likewise excluded, with their API record metadata retained in `sanket_2026/raw_data/candidates/`.",
        "",
        "| Excluded Workspace Path | Metadata License Tag | Bytes | Local Verified SHA-256 | Official Source URL |",
        "| --- | --- | ---: | --- | --- |",
    ])

    for rel, info in excluded_stats.items():
        sz_str = f"{info['size']:,}" if int(info["size"]) >= 0 else "N/A"
        lines.append(
            f"| `{rel}` | {info['license_meta']} | {sz_str} | `{info['sha256']}` | {info['url']} |"
        )

    lines.extend([
        "",
        "**Open-Meteo Weather Attribution (`openmeteo_*.json`, included in `sanket_2026/raw_data/candidates/`):** Weather forecasts (`previous_day1`) and ERA5 reanalysis arrays are retrieved from [Open-Meteo](https://open-meteo.com/en/terms) under **CC BY 4.0** (Copernicus / ECMWF attribution required; non-commercial API tier used solely for academic research).",
        "",
        "---",
        "",
        "## 6. Key Disclosures & Qualification Summary",
        "",
        "1. **Semi-Synthetic Data Boundaries:** Category 2 benchmarks (Pune `4×4`/`12×16`, Delaware `10×10`) pair authentic geographic coordinates and Open-Meteo `previous_day1` NWP forecasts + ERA5 reanalysis (**unavailable at decision time, used strictly as post-event oracle reference**) with documented synthetic operational quantities (`pune_operational_assumptions.json` v1.1; Delaware `q1_dist_wt`–`q4_dist_wt` omitted). Category 1 operational validation remains **Open**.",
        "2. **`13`-Qubit QUBO Exactness vs. `13q`/`15q` Granularity:** `11/8,192` counts encoding-valid `(x, s)` states vs `10/512` marginalized `x`-states; `gs_prob_shots` reports empirical `count / 10,000` frequencies (`0/10,000` never implies zero underlying probability). Unlike historical `15q` `research_revision` JSONs (per-step COBYLA traces, full `float64` replayable params, `top_20` exact quasi-distributions), `03_qubo_verification.json` stores `6`-decimal angles and `top5_states`.",
        "3. **Code & Runtime Qualifications:** `src/quantum_solver.py::build_qubo_capacity_constrained` (lines 222–273) remains an incomplete stub (`slack_qubits: 0`), while verified capacity encoding resides in `sanket_2026/scripts/03_qubo_verification.py`. Live HTTP socket tests stay skipped (`VERIFY_LIVE_HTTP != 1`), leaving live HTTP/frontend E2E unverified in sandbox. **Zero quantum advantage or speedup is claimed.**",
        "",
    ])

    manifest_path = REPO_ROOT / MANIFEST_REL
    manifest_text = "\n".join(lines)
    manifest_path.write_text(manifest_text, encoding="utf-8")
    print(f"Wrote manifest: {manifest_path} ({manifest_path.stat().st_size:,} bytes)")

    # Build standalone ZIP atomically
    if ARCHIVE_PATH.exists():
        ARCHIVE_PATH.unlink()

    with zipfile.ZipFile(ARCHIVE_PATH, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=6) as zf:
        zf.write(manifest_path, arcname=MANIFEST_ROOT_ARC)
        zf.write(manifest_path, arcname=MANIFEST_REL)
        for rel in package_files:
            zf.write(REPO_ROOT / rel, arcname=rel)

    # Self-verify ZIP integrity immediately
    with zipfile.ZipFile(ARCHIVE_PATH, "r") as zf:
        bad = zf.testzip()
        if bad is not None:
            raise RuntimeError(f"ZIP CRC check failed on member: {bad}")
        names = zf.namelist()

    assert len(names) == total_packaged_entries, (
        f"Expected {total_packaged_entries} ZIP members, got {len(names)}"
    )
    for forbidden in ("SproutQ_IEEE_Research_Paper.docx", "SproutQ_review_package.zip", "MANIFEST.md"):
        assert forbidden not in names, f"Forbidden historical file found in ZIP: {forbidden}"
    for excluded_rel in EXCLUDED_RAW_CANDIDATE_ROWS:
        assert excluded_rel not in names, f"Excluded raw rows file found in ZIP: {excluded_rel}"
    for nm in names:
        assert "research_revision/envs/qaoa_env" not in nm, f"Venv leaked into ZIP: {nm}"
        assert "__pycache__" not in nm, f"Pycache leaked into ZIP: {nm}"

    print(
        f"Created & CRC-verified {ARCHIVE_PATH.name}: "
        f"{ARCHIVE_PATH.stat().st_size:,} bytes, {len(names)} ZIP entries "
        f"({len(package_files)} verified assets + manifest root/copy)."
    )


if __name__ == "__main__":
    main()
