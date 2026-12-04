"""
Inspect actual records, columns, missingness, licenses, and observation vs
synthetic status inside sanket_2026/raw_data/candidates/.
"""
import csv
import json
from pathlib import Path

CAND = Path("sanket_2026/raw_data/candidates")


def summarize_socrata(name, meta_file, rows_file):
    meta_path = (CAND / meta_file) if (CAND / meta_file).exists() else (CAND.parent / "discovery" / meta_file)
    meta = json.loads(meta_path.read_text(encoding="utf-8"))
    rows = json.loads((CAND / rows_file).read_text(encoding="utf-8"))
    lic = meta.get("license", {})
    print(f"\n--- {name} ---")
    print("Name:", meta.get("name"))
    print("Attribution:", meta.get("attribution"))
    print("License:", lic.get("name"), "|", lic.get("termsLink"))
    print("Desc:", (meta.get("description") or "")[:300].replace("\n", " "))
    print("Row count downloaded:", len(rows))
    if rows:
        keys = sorted({k for r in rows for k in r.keys()})
        miss = {k: sum(1 for r in rows if r.get(k) in (None, "")) for k in keys}
        print("Fields & missingness:", miss)
        print("Sample row 0:", json.dumps(rows[0], indent=2)[:500])


def main():
    summarize_socrata("DE Agency Partners (drmh-cny3)", "de_drmh_cny3_meta.json", "de_drmh_cny3_rows.json")
    summarize_socrata("DE Mobile Pantries (ykhe-m9et)", "de_ykhe_m9et_meta.json", "de_ykhe_m9et_rows.json")
    summarize_socrata("NYC Emergency Food Supply Gap (4kc9-zrs2)", "nyc_4kc9_zrs2_meta.json", "nyc_4kc9_zrs2_rows.json")
    summarize_socrata("NYC Community Food Connection (mpqk-skis)", "nyc_mpqk_skis_meta.json", "nyc_mpqk_skis_rows.json")
    summarize_socrata("Seattle Emergency Food & Meals (kkzf-ntnu)", "seattle_kkzf_ntnu_meta.json", "seattle_kkzf_ntnu_rows.json")
    summarize_socrata("Mesa United Food Bank Dist (p4v3-2bab)", "mesa_p4v3_2bab_meta.json", "mesa_p4v3_2bab_rows.json")

    print("\n--- Socrata 'food bank pounds' catalog ---")
    sp = json.loads((CAND / "socrata_foodbank_pounds.json").read_text(encoding="utf-8"))
    for res in sp.get("results", [])[:15]:
        r = res.get("resource", {})
        md = res.get("metadata", {})
        print(md.get("domain"), "|", r.get("id"), "|", r.get("name"), "|", r.get("columns_name", [])[:8])

    print("\n--- Delaware 'food' catalog ---")
    dc = json.loads((CAND / "de_food_catalog.json").read_text(encoding="utf-8"))
    for res in dc.get("results", []):
        r = res.get("resource", {})
        print("DE", "|", r.get("id"), "|", r.get("name"), "|", r.get("columns_name", [])[:8])

    print("\n--- Zenodo Records ---")
    for zid in [18354909, 23105385, 14950594, 23660393]:
        rec = json.loads((CAND / f"zenodo_{zid}_record.json").read_text(encoding="utf-8"))
        m = rec.get("metadata", {})
        print(f"\nZenodo {zid} | DOI: {rec.get('doi')} | Title: {m.get('title')}")
        print("  License:", m.get("license"), "| Access:", m.get("access_right"))
        print("  Desc:", (m.get("description") or "")[:300].replace("\n", " "))
        print("  Files:", [(f.get("key"), f.get("size")) for f in rec.get("files", [])])

    print("\n--- Zenodo 14950594 CSV heads ---")
    for fn in ["zenodo_14950594_Food_Donations.csv", "zenodo_14950594_Rider_Deliveries.csv"]:
        lines = (CAND / fn).read_text(encoding="utf-8").splitlines()
        print(fn, f"({len(lines)} lines):")
        for ln in lines[:6]:
            print("  ", ln)

    print("\n--- Mendeley Tehran (mr9kbjkjk8) ---")
    mt = json.loads((CAND / "mendeley_mr9kbjkjk8.json").read_text(encoding="utf-8"))
    print("Title:", mt.get("name"), "| Version:", mt.get("version"), "| License:", mt.get("license"))
    print("Desc:", (mt.get("description") or "")[:300])
    print("Files:", [(f.get("filename"), f.get("size")) for f in mt.get("files", [])])

    print("\n--- Open-Meteo Pune Previous Runs Test ---")
    pr = json.loads((CAND / "openmeteo_prev_runs_pune_test.json").read_text(encoding="utf-8"))
    if "hourly" in pr:
        h = pr["hourly"]
        print("Keys:", list(h.keys()), "Len:", len(h.get("time", [])))
        print("Non-null prev_day1 temp:", sum(1 for v in h.get("temperature_2m_previous_day1", []) if v is not None))
    else:
        print("Prev runs response:", pr)

    print("\n--- Open-Meteo Archive Pune Apr-Sep 2025 ---")
    om = json.loads((CAND / "openmeteo_pune_2025_apr_sep_daily_hourly.json").read_text(encoding="utf-8"))
    if "daily" in om:
        tmax = om["daily"]["temperature_2m_max"]
        prcp = om["daily"]["precipitation_sum"]
        dates = om["daily"]["time"]
        max_i = max(range(len(tmax)), key=lambda i: tmax[i] or -999)
        rain_i = max(range(len(prcp)), key=lambda i: prcp[i] or -999)
        print(f"Days={len(dates)} | Hottest: {dates[max_i]} ({tmax[max_i]} C) | Rainiest: {dates[rain_i]} ({prcp[rain_i]} mm)")


if __name__ == "__main__":
    main()
