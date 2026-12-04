import json
from pathlib import Path
import statistics

CAND = Path("sanket_2026/raw_data/candidates")
DISC = Path("sanket_2026/raw_data/discovery")


def inspect_socrata(prefix: str, label: str, meta_alt: Path | None = None):
    meta_path = CAND / f"{prefix}_meta.json"
    if not meta_path.exists() and meta_alt is not None:
        meta_path = meta_alt
    rows_path = CAND / f"{prefix}_rows.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}
    rows = json.loads(rows_path.read_text(encoding="utf-8")) if rows_path.exists() else []
    print(f"\n=== {label} ({prefix}) ===")
    print(f"Title: {meta.get('name')} | License: {meta.get('license')} | Attribution: {meta.get('attribution')}")
    print(f"Category: {meta.get('category')} | RowsUpdatedAt: {meta.get('rowsUpdatedAt')}")
    cols = [(c.get("fieldName"), c.get("name"), c.get("dataTypeName")) for c in meta.get("columns", [])]
    print(f"Schema columns ({len(cols)}): {cols}")
    print(f"Downloaded rows: {len(rows)}")
    if rows:
        keys = sorted({k for r in rows for k in r.keys()})
        miss = {k: sum(1 for r in rows if r.get(k) in (None, "")) for k in keys}
        print(f"Missingness across downloaded rows: {miss}")
        print(f"Sample row 0: {json.dumps(rows[0], indent=2)[:500]}")
    return meta, rows


def main():
    # 1. Delaware tables
    _, de_agency = inspect_socrata("de_drmh_cny3", "Delaware Agency Partners")
    for col in ["q1_dist_wt", "q2_dist_wt"]:
        vals = [float(r[col]) for r in de_agency if col in r and r[col] not in (None, "")]
        if vals:
            print(f"  {col}: count={len(vals)}, min={min(vals):.2f}, median={statistics.median(vals):.2f}, max={max(vals):.2f}, sum={sum(vals):.2f}")

    _, de_mobile = inspect_socrata("de_ykhe_m9et", "Delaware Mobile Pantries")
    if de_mobile:
        quarters = sorted({r.get("quarter") for r in de_mobile if r.get("quarter")})
        print(f"  Quarters present: {quarters}")
        vals = [float(r["pounds_boxes_distributed"]) for r in de_mobile if r.get("pounds_boxes_distributed") not in (None, "")]
        print(f"  pounds_boxes_distributed: count={len(vals)}, min={min(vals):.2f}, median={statistics.median(vals):.2f}, max={max(vals):.2f}")

    inspect_socrata("de_wbsg_xczp", "Delaware CSFP")
    inspect_socrata("de_6jxt_rimh", "Delaware Home Delivery")
    inspect_socrata("de_n977_zz2f", "Delaware Meal Gaps")

    # 2. Seattle & NYC & Mesa
    _, sea_rows = inspect_socrata("seattle_kkzf_ntnu", "Seattle & King County Emergency Food")
    if sea_rows:
        statuses = {s: sum(1 for r in sea_rows if r.get("operational_status") == s) for s in {r.get("operational_status") for r in sea_rows}}
        ftypes = {t: sum(1 for r in sea_rows if r.get("food_resource_type") == t) for t in {r.get("food_resource_type") for r in sea_rows}}
        print(f"  Operational statuses: {statuses}")
        print(f"  Food resource types: {ftypes}")

    _, nyc_gap = inspect_socrata("nyc_4kc9_zrs2", "NYC Emergency Food Supply Gap", meta_alt=DISC / "nyc_4kc9_zrs2_meta.json")
    if nyc_gap:
        years = sorted({r.get("year") for r in nyc_gap})
        print(f"  Years: {years}")

    inspect_socrata("nyc_mpqk_skis", "NYC Community Food Connection")
    inspect_socrata("mesa_p4v3_2bab", "Mesa United Food Bank Distribution")

    # 3. Zenodo & Dataverse & DataCite
    print("\n=== Zenodo 23105385 README ===")
    print((CAND / "zenodo_23105385_README.md").read_text(encoding="utf-8")[:2500])

    for fn in ["dataverse_laurpz.json", "dataverse_qv7h9d.json"]:
        d = json.loads((CAND / fn).read_text(encoding="utf-8"))
        latest = d.get("data", {}).get("latestVersion", {})
        meta_blocks = latest.get("metadataBlocks", {}).get("citation", {}).get("fields", [])
        title = next((f.get("value") for f in meta_blocks if f.get("typeName") == "title"), None)
        files = [(f.get("label"), f.get("dataFile", {}).get("filesize")) for f in latest.get("files", [])]
        lic = latest.get("license", {})
        print(f"\n=== {fn} ===\n  Title: {title}\n  License: {lic}\n  Files ({len(files)}): {files[:10]}")

    dc = json.loads((CAND / "datacite_ghl06p.json").read_text(encoding="utf-8")).get("data", {}).get("attributes", {})
    print(f"\n=== datacite_ghl06p.json ===\n  Titles: {dc.get('titles')}\n  Publisher: {dc.get('publisher')}\n  URL: {dc.get('url')}\n  Rights: {dc.get('rightsList')}\n  Desc: {dc.get('descriptions')}")

    # 4. Open-Meteo Summaries
    print("\n=== OPEN-METEO PREV-RUNS & ARCHIVE CHECK ===")
    for fn in [
        "openmeteo_pune_prevruns_seasons.json",
        "openmeteo_pune_archive_2025_2026.json",
        "openmeteo_delaware_archive_2025.json",
        "openmeteo_delaware_prevruns_2025.json",
        "openmeteo_seattle_prevruns_2025.json",
    ]:
        data = json.loads((CAND / fn).read_text(encoding="utf-8"))
        hourly = data.get("hourly", {})
        daily = data.get("daily", {})
        print(f"\nFile: {fn} | coords=({data.get('latitude')}, {data.get('longitude')}) | tz={data.get('timezone')}")
        if hourly:
            t = hourly.get("time", [])
            print(f"  Hourly rows: {len(t)} ({t[0]} .. {t[-1]})")
            for k, arr in hourly.items():
                if k == "time":
                    continue
                nn = [v for v in arr if v is not None]
                print(f"    {k}: non_null={len(nn)}/{len(arr)}, min={min(nn) if nn else None}, max={max(nn) if nn else None}")
        if daily:
            t = daily.get("time", [])
            print(f"  Daily rows: {len(t)} ({t[0]} .. {t[-1]})")


if __name__ == "__main__":
    main()

