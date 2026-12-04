import json
from pathlib import Path

d = Path("sanket_2026/raw_data/discovery")

print("=== DATACITE ===")
dc = json.loads((d / "datacite_food_datasets.json").read_text(encoding="utf-8"))
for item in dc.get("data", []):
    a = item.get("attributes", {})
    titles = [t.get("title") for t in a.get("titles", [])]
    rights = [r.get("rights") or r.get("rightsUri") for r in a.get("rightsList", [])]
    print(f"{item['id']} | {a.get('publicationYear')} | {a.get('publisher')} | {titles[0] if titles else ''} | rights={rights[:1]} | url={a.get('url')}")

print("\n=== ZENODO ===")
zn = json.loads((d / "zenodo_food_datasets.json").read_text(encoding="utf-8"))
for hit in zn.get("hits", {}).get("hits", []):
    m = hit.get("metadata", {})
    lic = m.get("license", {}).get("id") if isinstance(m.get("license"), dict) else m.get("license")
    files = [(f.get("key"), f.get("size")) for f in hit.get("files", [])][:5]
    print(f"{hit.get('id')} | {hit.get('doi')} | {m.get('title')} | lic={lic} | files={files}")

print("\n=== SOCRATA ===")
sc = json.loads((d / "socrata_catalog_food.json").read_text(encoding="utf-8"))
for res in sc.get("results", []):
    r = res.get("resource", {})
    md = res.get("metadata", {})
    cols = r.get("columns_name", [])
    print(f"{md.get('domain')} | {r.get('id')} | {r.get('name')} | cols={len(cols)}: {cols[:8]} | lic={md.get('license')}")

print("\n=== HARVARD DATAVERSE ===")
hv = json.loads((d / "harvard_dataverse_food.json").read_text(encoding="utf-8"))
for item in hv.get("data", {}).get("items", []):
    print(f"{item.get('global_id')} | {item.get('published_at')} | {item.get('name')} | {item.get('url')}")

print("\n=== MENDELEY pdz4cys2r7 ===")
mn = json.loads((d / "mendeley_pdz4cys2r7_v1.json").read_text(encoding="utf-8"))
print(mn.get("name"), "|", mn.get("license"), "| files:", [(f.get("filename"), f.get("size")) for f in mn.get("files", [])][:10])

print("\n=== NYC 4kc9-zrs2 META ===")
n1 = json.loads((d / "nyc_4kc9_zrs2_meta.json").read_text(encoding="utf-8"))
print(n1.get("name"), "| lic:", n1.get("license", {}).get("name"), "| cols:", [c.get("name") for c in n1.get("columns", [])])

