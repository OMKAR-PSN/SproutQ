"""
Compute exact descriptive statistics, spatial bounds, duplicates, and missingness
from downloaded candidate files for sanket_2026/docs/DATA_SOURCE_AUDIT.md.
"""
import json
import statistics
from pathlib import Path

CAND = Path("sanket_2026/raw_data/candidates")


def main():
    print("=== FOOD BANK OF DELAWARE: AGENCY PARTNERS (drmh-cny3) ===")
    de_ag = json.loads((CAND / "de_drmh_cny3_rows.json").read_text(encoding="utf-8"))
    coords = []
    q1, q2 = [], []
    q1_or_q2 = 0
    school_yes = 0
    unique_partners = set()
    for r in de_ag:
        unique_partners.add(r.get("partner_name", "").strip())
        if str(r.get("school_pantry", "")).upper() == "YES":
            school_yes += 1
        g = r.get("the_geom", {}).get("coordinates", [])
        if len(g) == 2:
            coords.append((float(g[1]), float(g[0])))  # (lat, lon)
        v1 = r.get("q1_dist_wt")
        v2 = r.get("q2_dist_wt")
        if v1 not in (None, ""):
            q1.append(float(v1))
        if v2 not in (None, ""):
            q2.append(float(v2))
        if v1 not in (None, "") or v2 not in (None, ""):
            q1_or_q2 += 1
    lats = [c[0] for c in coords]
    lons = [c[1] for c in coords]
    print(f"Rows: {len(de_ag)}, unique partner_name: {len(unique_partners)}, unique coords: {len(set(coords))}")
    print(f"school_pantry YES: {school_yes}, NO: {len(de_ag) - school_yes}")
    print(f"lat range: [{min(lats):.4f}, {max(lats):.4f}], lon range: [{min(lons):.4f}, {max(lons):.4f}]")
    print(f"q1 non-null: {len(q1)}, missing: {len(de_ag) - len(q1)}, <=0: {sum(1 for x in q1 if x <= 0)}")
    print(f"q2 non-null: {len(q2)}, missing: {len(de_ag) - len(q2)}, <=0: {sum(1 for x in q2 if x <= 0)}")
    print(f"rows with q1 OR q2 non-null: {q1_or_q2}/{len(de_ag)}")
    if q1:
        print(f"q1 min={min(q1):.2f}, p25={sorted(q1)[len(q1)//4]:.2f}, median={statistics.median(q1):.2f}, mean={statistics.mean(q1):.2f}, p75={sorted(q1)[3*len(q1)//4]:.2f}, max={max(q1):.2f}")
    if q2:
        print(f"q2 min={min(q2):.2f}, p25={sorted(q2)[len(q2)//4]:.2f}, median={statistics.median(q2):.2f}, mean={statistics.mean(q2):.2f}, p75={sorted(q2)[3*len(q2)//4]:.2f}, max={max(q2):.2f}")

    print("\n=== FOOD BANK OF DELAWARE: MOBILE PANTRIES (ykhe-m9et) ===")
    de_mob = json.loads((CAND / "de_ykhe_m9et_rows.json").read_text(encoding="utf-8"))
    mob_wt = [float(r["pounds_boxes_distributed"]) for r in de_mob if r.get("pounds_boxes_distributed") not in (None, "")]
    mob_fam = [float(r["families_served"]) for r in de_mob if r.get("families_served") not in (None, "")]
    print(f"Rows: {len(de_mob)}, unique coords: {len({tuple(r['the_geom']['coordinates']) for r in de_mob if 'the_geom' in r})}")
    print(f"pounds_boxes_distributed: non-null={len(mob_wt)}/{len(de_mob)}, min={min(mob_wt):.2f}, median={statistics.median(mob_wt):.2f}, max={max(mob_wt):.2f}")
    print(f"families_served: non-null={len(mob_fam)}/{len(de_mob)}, min={min(mob_fam):.0f}, median={statistics.median(mob_fam):.0f}, max={max(mob_fam):.0f}")

    print("\n=== FOOD BANK OF DELAWARE: CSFP (wbsg-xczp) ===")
    de_csfp = json.loads((CAND / "de_wbsg_xczp_rows.json").read_text(encoding="utf-8"))
    cw1 = [float(r["q1_wt"]) for r in de_csfp if r.get("q1_wt") not in (None, "")]
    cw2 = [float(r["q2_wt"]) for r in de_csfp if r.get("q2_wt") not in (None, "")]
    print(f"Rows: {len(de_csfp)}, q1_wt non-null={len(cw1)} (min={min(cw1):.1f}, median={statistics.median(cw1):.1f}, max={max(cw1):.1f}), q2_wt non-null={len(cw2)}")

    print("\n=== SEATTLE EMERGENCY FOOD & MEALS (kkzf-ntnu) ===")
    sea = json.loads((CAND / "seattle_kkzf_ntnu_rows.json").read_text(encoding="utf-8"))
    open_fb = [r for r in sea if r.get("operational_status") == "Open" and "Food Bank" in str(r.get("food_resource_type", ""))]
    print(f"Rows: {len(sea)}, Open rows containing 'Food Bank': {len(open_fb)}, Open 'Food Bank' only: {sum(1 for r in sea if r.get('operational_status')=='Open' and r.get('food_resource_type')=='Food Bank')}")
    slats = [float(r["latitude"]) for r in sea]
    slons = [float(r["longitude"]) for r in sea]
    print(f"lat range: [{min(slats):.4f}, {max(slats):.4f}], lon range: [{min(slons):.4f}, {max(slons):.4f}]")

    print("\n=== MESA UNITED FOOD BANK (p4v3-2bab) ===")
    mesa = json.loads((CAND / "mesa_p4v3_2bab_rows.json").read_text(encoding="utf-8"))
    dates = sorted(r["date"][:10] for r in mesa if r.get("date"))
    lbs = [float(r["pounds"]) for r in mesa if r.get("pounds") not in (None, "")]
    print(f"Rows: {len(mesa)}, date range: {dates[0]} .. {dates[-1]}, pounds min={min(lbs):.0f}, median={statistics.median(lbs):.0f}, max={max(lbs):.0f}")

    print("\n=== NYC SUPPLY GAP (4kc9-zrs2) & CFC (mpqk-skis) ===")
    nyc_gap = json.loads((CAND / "nyc_4kc9_zrs2_rows.json").read_text(encoding="utf-8"))
    gap_2025 = [r for r in nyc_gap if r.get("year") == "2025"]
    print(f"4kc9-zrs2 rows: {len(nyc_gap)}, unique NTAs: {len({r['nta'] for r in nyc_gap})}, 2025 rows: {len(gap_2025)}")
    nyc_cfc = json.loads((CAND / "nyc_mpqk_skis_rows.json").read_text(encoding="utf-8"))
    cfc_dates = sorted(r["report_start_date"][:10] for r in nyc_cfc)
    print(f"mpqk-skis rows: {len(nyc_cfc)}, facilities: {sorted({r['facility'] for r in nyc_cfc})}, start dates: {cfc_dates[0]} .. {cfc_dates[-1]}")

    print("\n=== OPEN-METEO PUNE KEY SEASONAL CHECK ===")
    om_pr = json.loads((CAND / "openmeteo_pune_prevruns_seasons.json").read_text(encoding="utf-8"))
    h = om_pr["hourly"]
    for label, prefix in [
        ("Summer Heat 2025-05-15 14:00", "2025-05-15T14:00"),
        ("Monsoon 2025-07-24 14:00", "2025-07-24T14:00"),
        ("Winter Morning 2026-01-15 08:00", "2026-01-15T08:00"),
        ("Humid Afternoon 2025-09-28 14:00", "2025-09-28T14:00"),
    ]:
        if prefix in h["time"]:
            idx = h["time"].index(prefix)
            print(
                f"  {label}: prev_day1(T={h['temperature_2m_previous_day1'][idx]}C, "
                f"RH={h['relative_humidity_2m_previous_day1'][idx]}%, P={h['precipitation_previous_day1'][idx]}mm) | "
                f"realized(T={h['temperature_2m'][idx]}C, RH={h['relative_humidity_2m'][idx]}%, P={h['precipitation'][idx]}mm)"
            )
    # Find peak rain / peak temp hours in Pune previous-runs & Delaware July 2025
    t_vals = h["temperature_2m"]
    p_vals = h["precipitation"]
    ti = max(range(len(t_vals)), key=lambda i: t_vals[i])
    pi = max(range(len(p_vals)), key=lambda i: p_vals[i])
    wi = min(range(len(t_vals)), key=lambda i: t_vals[i])
    print(f"  Pune hottest hour: {h['time'][ti]} T={t_vals[ti]}C (prev_day1={h['temperature_2m_previous_day1'][ti]}C)")
    print(f"  Pune wettest hour: {h['time'][pi]} P={p_vals[pi]}mm (prev_day1={h['precipitation_previous_day1'][pi]}mm)")
    print(f"  Pune coolest hour: {h['time'][wi]} T={t_vals[wi]}C (prev_day1={h['temperature_2m_previous_day1'][wi]}C)")

    de_pr = json.loads((CAND / "openmeteo_delaware_prevruns_2025.json").read_text(encoding="utf-8"))["hourly"]
    dti = max(range(len(de_pr["temperature_2m"])), key=lambda i: de_pr["temperature_2m"][i])
    dpi = max(range(len(de_pr["precipitation"])), key=lambda i: de_pr["precipitation"][i])
    print(f"  Delaware July 2025 hottest: {de_pr['time'][dti]} T={de_pr['temperature_2m'][dti]}C (prev_day1={de_pr['temperature_2m_previous_day1'][dti]}C)")
    print(f"  Delaware July 2025 wettest: {de_pr['time'][dpi]} P={de_pr['precipitation'][dpi]}mm (prev_day1={de_pr['precipitation_previous_day1'][dpi]}mm)")


if __name__ == "__main__":
    main()

