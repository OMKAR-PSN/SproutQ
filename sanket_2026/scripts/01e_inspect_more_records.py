import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

OUT_DIR = Path("sanket_2026/raw_data/candidates")
OUT_DIR.mkdir(parents=True, exist_ok=True)


def fetch_bytes(url: str, timeout: int = 30) -> tuple[bool, bytes | None, str | None]:
    req = Request(
        url,
        headers={
            "User-Agent": "SproutQ-Research-Audit/1.0 (+https://zenodo.org)",
            "Accept": "application/json, text/plain, */*",
        },
    )
    try:
        with urlopen(req, timeout=timeout) as resp:
            return True, resp.read(), None
    except (HTTPError, URLError, Exception) as exc:
        return False, None, f"{type(exc).__name__}: {exc}"


def save_artifact(name: str, url: str) -> dict:
    ok, raw, err = fetch_bytes(url)
    rec = {
        "name": name,
        "url": url,
        "retrieved_utc": datetime.now(timezone.utc).isoformat(),
        "ok": ok,
        "error": err,
        "bytes": len(raw) if raw is not None else 0,
        "sha256": hashlib.sha256(raw).hexdigest() if raw is not None else None,
    }
    if ok and raw is not None:
        (OUT_DIR / name).write_bytes(raw)
    return rec


def main():
    targets = [
        # More Food Bank of Delaware open data tables
        ("de_wbsg_xczp_meta.json", "https://data.delaware.gov/api/views/wbsg-xczp.json"),
        ("de_wbsg_xczp_rows.json", "https://data.delaware.gov/resource/wbsg-xczp.json?$limit=1000"),
        ("de_6jxt_rimh_meta.json", "https://data.delaware.gov/api/views/6jxt-rimh.json"),
        ("de_6jxt_rimh_rows.json", "https://data.delaware.gov/resource/6jxt-rimh.json?$limit=1000"),
        ("de_n977_zz2f_meta.json", "https://data.delaware.gov/api/views/n977-zz2f.json"),
        ("de_n977_zz2f_rows.json", "https://data.delaware.gov/resource/n977-zz2f.json?$limit=1000"),
        # Zenodo 23105385 docs (small text files)
        ("zenodo_23105385_README.md", "https://zenodo.org/api/records/23105385/files/README.md/content"),
        # Dataverse records inspection
        ("dataverse_laurpz.json", "https://dataverse.harvard.edu/api/datasets/:persistentId/?persistentId=doi:10.7910/DVN/LAURPZ"),
        ("dataverse_qv7h9d.json", "https://dataverse.harvard.edu/api/datasets/:persistentId/?persistentId=doi:10.7910/DVN/QV7H9D"),
        ("datacite_ghl06p.json", "https://api.datacite.org/dois/10.34990/FK2/GHL06P"),
        # Real Open-Meteo Archive & Previous Runs Forecast (Pune across seasons: May 2025, Aug 2025, Jan 2026, May 2026)
        (
            "openmeteo_pune_archive_2025_2026.json",
            "https://archive-api.open-meteo.com/v1/archive?latitude=18.5204&longitude=73.8567"
            "&start_date=2025-10-01&end_date=2026-11-01"
            "&hourly=temperature_2m,relative_humidity_2m,precipitation,rain"
            "&daily=temperature_2m_max,temperature_2m_mean,precipitation_sum,rain_sum"
            "&timezone=Asia/Kolkata",
        ),
        (
            "openmeteo_pune_prevruns_seasons.json",
            "https://previous-runs-api.open-meteo.com/v1/forecast?latitude=18.5204&longitude=73.8567"
            "&start_date=2025-04-24&end_date=2026-09-30"
            "&hourly=temperature_2m,temperature_2m_previous_day1,relative_humidity_2m,relative_humidity_2m_previous_day1,precipitation,precipitation_previous_day1,rain,rain_previous_day1"
            "&timezone=Asia/Kolkata",
        ),
        # Real Open-Meteo Archive & Previous Runs for Delaware (Wilmington / Dover centroid)
        (
            "openmeteo_delaware_archive_2025.json",
            "https://archive-api.open-meteo.com/v1/archive?latitude=39.1582&longitude=-75.5244"
            "&start_date=2025-01-01&end_date=2025-12-31"
            "&hourly=temperature_2m,relative_humidity_2m,precipitation,rain"
            "&daily=temperature_2m_max,temperature_2m_mean,precipitation_sum"
            "&timezone=America/New_York",
        ),
        (
            "openmeteo_delaware_prevruns_2025.json",
            "https://previous-runs-api.open-meteo.com/v1/forecast?latitude=39.1582&longitude=-75.5244"
            "&start_date=2025-07-01&end_date=2025-07-31"
            "&hourly=temperature_2m,temperature_2m_previous_day1,relative_humidity_2m,relative_humidity_2m_previous_day1,precipitation,precipitation_previous_day1"
            "&timezone=America/New_York",
        ),
        # Real Open-Meteo Archive & Previous Runs for Seattle
        (
            "openmeteo_seattle_prevruns_2025.json",
            "https://previous-runs-api.open-meteo.com/v1/forecast?latitude=47.6062&longitude=-122.3321"
            "&start_date=2025-10-01&end_date=2025-10-31"
            "&hourly=temperature_2m,temperature_2m_previous_day1,relative_humidity_2m,relative_humidity_2m_previous_day1,precipitation,precipitation_previous_day1"
            "&timezone=America/Los_Angeles",
        ),
    ]

    manifest = []
    for name, url in targets:
        res = save_artifact(name, url)
        print(f"{name}: ok={res['ok']} bytes={res['bytes']} err={res['error']}")
        manifest.append(res)

    (OUT_DIR / "inspection_manifest_part2.json").write_text(
        json.dumps(manifest, indent=2), encoding="utf-8"
    )


if __name__ == "__main__":
    main()

