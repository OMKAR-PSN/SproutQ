"""
Discover and inspect candidate open datasets for SproutQ SANKET 2026 evaluation.
Queries public metadata/catalog APIs (DataCite, Zenodo, Socrata Open Data,
GitHub, PMC Open Data, Open-Meteo) without bypassing access controls.
Saves raw API responses to sanket_2026/raw_data/discovery/ for full auditability.
"""
import json
import urllib.request
import urllib.parse
import ssl
from pathlib import Path
from datetime import datetime, timezone

OUT_DIR = Path(__file__).resolve().parents[1] / "raw_data" / "discovery"
OUT_DIR.mkdir(parents=True, exist_ok=True)

HEADERS = {"User-Agent": "SproutQ-ResearchAudit/1.0 (academic dataset discovery)"}


def fetch_json(url: str, timeout: int = 20):
    req = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        raw = resp.read().decode("utf-8", errors="replace")
        return json.loads(raw), resp.status


def safe_save(name: str, url: str):
    try:
        data, status = fetch_json(url)
        out_path = OUT_DIR / f"{name}.json"
        out_path.write_text(json.dumps(data, indent=2), encoding="utf-8")
        return {"ok": True, "status": status, "file": str(out_path), "data": data}
    except Exception as exc:
        err_info = {"ok": False, "url": url, "error": f"{type(exc).__name__}: {exc}"}
        (OUT_DIR / f"{name}_error.json").write_text(json.dumps(err_info, indent=2), encoding="utf-8")
        return err_info


def main():
    report = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "queries": {},
    }

    # 1. DataCite DOI search for food rescue / food bank / food donation datasets
    datacite_url = (
        "https://api.datacite.org/dois?"
        + urllib.parse.urlencode({
            "query": 'titles.title:("food rescue" OR "food bank" OR "food donation" OR "food redistribution" OR "food pantry" OR "surplus food")',
            "resource-type-id": "dataset",
            "page[size]": 25,
        })
    )
    dc = safe_save("datacite_food_datasets", datacite_url)
    report["queries"]["datacite"] = {"ok": dc["ok"], "count": len(dc.get("data", {}).get("data", [])) if dc["ok"] else 0, "error": dc.get("error")}

    # 2. Zenodo dataset search
    zenodo_url = (
        "https://zenodo.org/api/records?"
        + urllib.parse.urlencode({
            "q": '("food bank" OR "food rescue" OR "food donation" OR "foodsharing" OR "food redistribution" OR "food pantry")',
            "type": "dataset",
            "size": 25,
            "sort": "mostrecent",
        })
    )
    zen = safe_save("zenodo_food_datasets", zenodo_url)
    report["queries"]["zenodo"] = {"ok": zen["ok"], "count": len(zen.get("data", {}).get("hits", {}).get("hits", [])) if zen["ok"] else 0, "error": zen.get("error")}

    # 3. GitHub UnivAL-IDA synthetic-foodbank-network-dataset & grubhub/mdrplib check
    gh1 = safe_save("github_unival_foodbank", "https://api.github.com/repos/UnivAL-IDA/synthetic-foodbank-network-dataset")
    gh2 = safe_save("github_grubhub_mdrplib", "https://api.github.com/repos/grubhub/mdrplib")
    report["queries"]["github"] = {
        "unival_ok": gh1["ok"],
        "mdrplib_ok": gh2["ok"],
    }

    # 4. Socrata US Open Data Catalog search (NYC, SF, Chicago, Austin, WA, etc.)
    socrata_q = (
        "https://api.us.socrata.com/api/catalog/v1?"
        + urllib.parse.urlencode({
            "q": '"food pantry" OR "emergency food" OR "food rescue" OR "food bank"',
            "only": "datasets",
            "limit": 30,
        })
    )
    soc = safe_save("socrata_catalog_food", socrata_q)
    report["queries"]["socrata_catalog"] = {"ok": soc["ok"], "count": len(soc.get("data", {}).get("results", [])) if soc["ok"] else 0, "error": soc.get("error")}

    # 5. Specific NYC Open Data datasets mentioned in search
    nyc1_meta = safe_save("nyc_4kc9_zrs2_meta", "https://data.cityofnewyork.us/api/views/4kc9-zrs2.json")
    nyc2_meta = safe_save("nyc_wxyq_u5nd_meta", "https://data.cityofnewyork.us/api/views/wxyq-u5nd.json")
    report["queries"]["nyc_specific"] = {
        "4kc9_zrs2": nyc1_meta["ok"],
        "wxyq_u5nd": nyc2_meta["ok"],
    }

    # 6. Mendeley Data API public record check for 10.17632/pdz4cys2r7.1
    mend_url = "https://data.mendeley.com/api/datasets/pdz4cys2r7?version=1"
    mend = safe_save("mendeley_pdz4cys2r7_v1", mend_url)
    report["queries"]["mendeley_pdz4cys2r7"] = {"ok": mend["ok"], "error": mend.get("error")}

    # 7. Harvard Dataverse search API
    hdv_url = (
        "https://dataverse.harvard.edu/api/search?"
        + urllib.parse.urlencode({"q": '"food bank" OR "food rescue" OR "food donation" OR "food pantry"', "type": "dataset", "per_page": 20})
    )
    hdv = safe_save("harvard_dataverse_food", hdv_url)
    report["queries"]["harvard_dataverse"] = {
        "ok": hdv["ok"],
        "count": len(hdv.get("data", {}).get("data", {}).get("items", [])) if hdv["ok"] else 0,
        "error": hdv.get("error"),
    }

    # 8. Open-Meteo Pune historical weather test (7 days)
    om_url = (
        "https://archive-api.open-meteo.com/v1/archive?"
        + urllib.parse.urlencode({
            "latitude": 18.5204,
            "longitude": 73.8567,
            "start_date": "2025-05-01",
            "end_date": "2025-05-07",
            "hourly": "temperature_2m,relative_humidity_2m,precipitation,wind_speed_10m,pressure_msl",
            "timezone": "Asia/Kolkata",
        })
    )
    om = safe_save("open_meteo_pune_sample", om_url)
    report["queries"]["open_meteo"] = {"ok": om["ok"], "error": om.get("error")}

    summary_path = OUT_DIR / "discovery_summary.json"
    summary_path.write_text(json.dumps(report, indent=2), encoding="utf-8")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()

