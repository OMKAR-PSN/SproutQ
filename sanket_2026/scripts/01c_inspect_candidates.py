"""
Inspect actual records, schemas, licenses, missingness, and URLs for candidate
open datasets discovered in Step 01.
Downloads public metadata & CSV/JSON exports to sanket_2026/raw_data/candidates/
for rigorous Section B inspection (no access-control bypass, no private scraping).
"""
import json
import hashlib
import urllib.request
import urllib.parse
from pathlib import Path
from datetime import datetime, timezone

CAND_DIR = Path(__file__).resolve().parents[1] / "raw_data" / "candidates"
CAND_DIR.mkdir(parents=True, exist_ok=True)
HEADERS = {"User-Agent": "SproutQ-ResearchAudit/1.0"}


def fetch_bytes(url: str, timeout: int = 30):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read(), resp.status, dict(resp.headers)


def download_to(name: str, url: str):
    try:
        raw, status, headers = fetch_bytes(url)
        out = CAND_DIR / name
        out.write_bytes(raw)
        sha = hashlib.sha256(raw).hexdigest()
        return {
            "ok": True,
            "url": url,
            "status": status,
            "bytes": len(raw),
            "sha256": sha,
            "file": str(out),
            "content_type": headers.get("Content-Type"),
        }
    except Exception as exc:
        return {"ok": False, "url": url, "error": f"{type(exc).__name__}: {exc}"}


def main():
    meta_log = {"retrieved_utc": datetime.now(timezone.utc).isoformat(), "items": {}}

    # 1. Inspect Food Bank of Delaware datasets on data.delaware.gov
    meta_log["items"]["de_agency_meta"] = download_to(
        "de_drmh_cny3_meta.json",
        "https://data.delaware.gov/api/views/drmh-cny3.json",
    )
    meta_log["items"]["de_agency_rows"] = download_to(
        "de_drmh_cny3_rows.json",
        "https://data.delaware.gov/resource/drmh-cny3.json?$limit=2000",
    )
    meta_log["items"]["de_mobile_meta"] = download_to(
        "de_ykhe_m9et_meta.json",
        "https://data.delaware.gov/api/views/ykhe-m9et.json",
    )
    meta_log["items"]["de_mobile_rows"] = download_to(
        "de_ykhe_m9et_rows.json",
        "https://data.delaware.gov/resource/ykhe-m9et.json?$limit=2000",
    )

    # Search data.delaware.gov catalog for any other "food bank" datasets
    meta_log["items"]["de_catalog"] = download_to(
        "de_food_catalog.json",
        "https://api.us.socrata.com/api/catalog/v1?domains=data.delaware.gov&q=food",
    )

    # 2. Search Socrata broader catalog for "food bank" + "pounds" or "donations"
    meta_log["items"]["socrata_foodbank_pounds"] = download_to(
        "socrata_foodbank_pounds.json",
        "https://api.us.socrata.com/api/catalog/v1?" + urllib.parse.urlencode({"q": "food bank pounds", "only": "datasets", "limit": 20}),
    )

    # 3. NYC Open Data actual rows
    meta_log["items"]["nyc_gap_rows"] = download_to(
        "nyc_4kc9_zrs2_rows.json",
        "https://data.cityofnewyork.us/resource/4kc9-zrs2.json?$limit=2000",
    )
    meta_log["items"]["nyc_cfc_meta"] = download_to(
        "nyc_mpqk_skis_meta.json",
        "https://data.cityofnewyork.us/api/views/mpqk-skis.json",
    )
    meta_log["items"]["nyc_cfc_rows"] = download_to(
        "nyc_mpqk_skis_rows.json",
        "https://data.cityofnewyork.us/resource/mpqk-skis.json?$limit=2000",
    )

    # 4. Seattle Emergency Food and Meals point locations
    meta_log["items"]["seattle_meta"] = download_to(
        "seattle_kkzf_ntnu_meta.json",
        "https://cos-data.seattle.gov/api/views/kkzf-ntnu.json",
    )
    meta_log["items"]["seattle_rows"] = download_to(
        "seattle_kkzf_ntnu_rows.json",
        "https://cos-data.seattle.gov/resource/kkzf-ntnu.json?$limit=1000",
    )

    # 5. Mesa Feeding Mesa United Food Bank Distribution
    meta_log["items"]["mesa_meta"] = download_to(
        "mesa_p4v3_2bab_meta.json",
        "https://citydata.mesaaz.gov/api/views/p4v3-2bab.json",
    )
    meta_log["items"]["mesa_rows"] = download_to(
        "mesa_p4v3_2bab_rows.json",
        "https://citydata.mesaaz.gov/resource/p4v3-2bab.json?$limit=1000",
    )

    # 6. Zenodo detailed records (metadata only first for 18354909, 23105385, 14950594, 23660393)
    for zid in [18354909, 23105385, 14950594, 23660393]:
        meta_log["items"][f"zenodo_{zid}_record"] = download_to(
            f"zenodo_{zid}_record.json",
            f"https://zenodo.org/api/records/{zid}",
        )

    # Download small CSVs from zenodo 14950594 + DATA_DICTIONARY.md from 23105385 to inspect schemas
    meta_log["items"]["zenodo_14950594_donations"] = download_to(
        "zenodo_14950594_Food_Donations.csv",
        "https://zenodo.org/api/records/14950594/files/Food_Donations.csv/content",
    )
    meta_log["items"]["zenodo_14950594_deliveries"] = download_to(
        "zenodo_14950594_Rider_Deliveries.csv",
        "https://zenodo.org/api/records/14950594/files/Rider_Deliveries.csv/content",
    )
    meta_log["items"]["zenodo_23105385_dict"] = download_to(
        "zenodo_23105385_data_dictionary.csv",
        "https://zenodo.org/api/records/23105385/files/data_dictionary.csv/content",
    )

    # 7. Check Pune Municipal Corporation Open Data API & Mendeley mr9kbjkjk8
    meta_log["items"]["pmc_ckan"] = download_to(
        "pmc_opendata_search.json",
        "https://opendata.pmc.gov.in/api/3/action/package_search?q=food",
    )
    meta_log["items"]["mendeley_tehran"] = download_to(
        "mendeley_mr9kbjkjk8.json",
        "https://data.mendeley.com/api/datasets/mr9kbjkjk8",
    )

    # 8. Check Open-Meteo Archive & Previous Runs (Historical Forecast) API for Pune 2025 heatwave (Apr-May) & monsoon (Jul-Aug)
    meta_log["items"]["openmeteo_pune_2025"] = download_to(
        "openmeteo_pune_2025_apr_sep_daily_hourly.json",
        "https://archive-api.open-meteo.com/v1/archive?" + urllib.parse.urlencode({
            "latitude": 18.5204,
            "longitude": 73.8567,
            "start_date": "2025-04-01",
            "end_date": "2025-09-30",
            "hourly": "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m,pressure_msl",
            "daily": "temperature_2m_max,precipitation_sum",
            "timezone": "Asia/Kolkata",
        }),
    )
    meta_log["items"]["openmeteo_prev_runs_test"] = download_to(
        "openmeteo_prev_runs_pune_test.json",
        "https://previous-runs-api.open-meteo.com/v1/forecast?" + urllib.parse.urlencode({
            "latitude": 18.5204,
            "longitude": 73.8567,
            "start_date": "2025-05-01",
            "end_date": "2025-05-07",
            "hourly": "temperature_2m,temperature_2m_previous_day1,precipitation,precipitation_previous_day1",
            "timezone": "Asia/Kolkata",
        }),
    )

    (CAND_DIR / "inspection_manifest.json").write_text(json.dumps(meta_log, indent=2), encoding="utf-8")
    summary = {k: (v.get("ok"), v.get("bytes"), v.get("error")) for k, v in meta_log["items"].items()}
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()

