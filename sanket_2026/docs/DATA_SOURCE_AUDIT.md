# SproutQ SANKET 2026 — Data Source Audit & Availability Report

**Audit Date (UTC):** 2026-11-10  
**Scope:** Real-world public datasets, scholarly repository records, weather archives/forecasts, and existing repository inputs evaluated for **SproutQ** perishable surplus-food redistribution experiments.  
**Provenance Manifests:** Raw metadata/sample dumps and SHA-256 checksums are preserved immutably in:
- `sanket_2026/raw_data/discovery/` (`discovery_summary.json` and API search logs)
- `sanket_2026/raw_data/candidates/inspection_manifest.json`
- `sanket_2026/raw_data/candidates/inspection_manifest_part2.json`

---

## 1. Executive Summary & Strict Category Classification

Across inspected municipal open-data portals (Socrata US/Canada portals, India `data.gov.in`, Pune `opendata.pmc.gov.in`), scholarly data repositories (Zenodo, Harvard Dataverse, Borealis, DataCite, Mendeley), and weather APIs (Open-Meteo), **among inspected public datasets, no single Category 1 dataset** simultaneously contains live per-donation surplus records (`quantity_kg`, `category`, remaining `expiry_hours`, pickup timestamp, donor GPS) paired with same-day NGO recipient state (`demand_kg`, remaining `storage_capacity_kg`, accepted categories) and matching local weather.

Publicly verifiable sources fall into three explicit provenance categories defined for this study:

| Category | Definition | Candidate Sources Confirmed | Role in SproutQ SANKET 2026 |
|---|---|---|---|
| **Category 1 — Observed operational food-redistribution data** | Event-level / agency-level empirical redistribution records without synthetic quantities | *Partial only:* Food Bank of Delaware Partner/Mobile/CSFP tables (`drmh-cny3`, `ykhe-m9et`, `wbsg-xczp`), Mesa (`p4v3-2bab`), NYC MOFP/DSS aggregates (`4kc9-zrs2`, `mpqk-skis`), FoodXcess UKM (`10.5281/zenodo.18354909`, monthly totals) | Observed partner GPS anchors Delaware geography; quarterly distribution weights lack verified units in Socrata metadata and **cannot validate hour-by-hour perishable spoilage dispatch** |
| **Category 2 — Real geographic/weather inputs + constructed missing operational values (Documented Semi-Synthetic Benchmarks)** | Authentic locality/facility coordinates paired with real historical ERA5 reanalysis (oracle, unavailable at decision time) and `previous_day1` NWP forecasts, plus explicitly documented synthetic operational parameters | **(a) Track A (Pune):** Pune neighborhood/landmark centroids (`src/generate_data.py`, curated illustrative parameters — *not verified operational donor/NGO sites*) + Open-Meteo ERA5 reanalysis & `previous_day1` forecasts (`12,600` hourly steps)<br>**(b) Track B (Delaware):** Real Food Bank of Delaware Partner GPS (`drmh-cny3`, `q1_dist_wt`/`q2_dist_wt` omitted in Phase 2 due to unverified units) + Open-Meteo Delaware archive & July 2025 `previous_day1` forecasts<br>**(c) Seattle (`kkzf-ntnu`)** inspected geographic backup | Primary documented semi-synthetic benchmarks for sensitivity, continuous-LP vs. binary vs. capacity-constrained trade-offs, and forecast-vs.-oracle weather ablations |
| **Category 3 — Fully synthetic data** | Synthetic networks, toy CSVs, or procedural multi-scale benchmarks | Zenodo `10.5281/zenodo.23105385` (West Alabama synthetic network, CC-BY-4.0), Zenodo `10.5281/zenodo.14950594` (20-row toy CSV), repository synthetic stress suite (`data/instance_*.json`, `synth_*`) | Controlled scaling (`N×M`), capacity-coupling stress tests, negative controls, and exact 13-qubit Capacity-QUBO verification benchmarks |

---

## 2. Missing-Field Gap vs. SproutQ Decision Model

SproutQ's solvers (`src/classical_solver.py`, `src/quantum_solver.py`) require the following inputs per decision epoch:

| Decision / Model Field | Available in Public Real-World Data? | Gap Filled If No Team Operational Log Exists |
|---|---|---|
| NGO / Recipient Coordinates (`lat`, `lon`, `name`, `id`) | **Yes (Observed in US portals; Curated centroids in Pune)** — Delaware `drmh-cny3` (172 agencies), Seattle `kkzf-ntnu` (269 sites), Pune curated neighborhood/landmark centroids (`PUNE_VERIFIED_NGOS`, 16 sites) | Real GPS retained directly |
| NGO Throughput / Demand Magnitude (`demand_kg`) | **Quarterly Aggregate w/o Verified Units Only** — Delaware `drmh-cny3` `q1_dist_wt`/`q2_dist_wt` (omitted in Phase 2); absent in Seattle and Pune public data | Synthetic/illustrative `demand_kg` assumptions frozen in `pune_operational_assumptions.json` (v1.1) |
| NGO Storage Capacity (`storage_capacity_kg`) | **No** (no public cold/dry storage capacity column found) | Explicitly parameterized headroom ratio `gamma * daily_demand` stored in frozen `assumptions_*.json` |
| Accepted Food Categories (`accepted_categories`) | **Coarse Resource Type Only** — Seattle distinguishes `Food Bank` / `Meal` / `Food Bank & Meal`; Delaware has `school_pantry` | Explicit documented rule / seeded categorical profile |
| Donor / Surplus Batch Locations (`lat`, `lon`) | **No observed live donors** (Zenodo `23105385` grocery locations are jittered/synthetic; `PUNE_VERIFIED_SOURCES` 12 donor locations use real Pune districts/landmarked hubs with synthetic batches) | Geo-grounded synthetic donor nodes inside documented service regions |
| Per-Batch Quantity (`quantity_kg`) & Food Category (`category`) | **No** open live per-donation weights with coordinates & expiry | Seeded semi-synthetic batch distributions aligned with US/Indian food rescue batch scales |
| Remaining Safe Shelf Life (`expiry_hours`) & Pickup Ready Time | **No** open public operational dataset contains remaining hours at dispatch (`inventory_catalog` in `23105385` is 316/317 NULL `shelf_life_days`) | Explicit per-category hazard/shelf-life assumption range |
| Weather (`temp_c`, `humidity_pct`, `rainfall_mm`) at decision time & realization | **Yes (Observed & Forecast Archive)** — Open-Meteo `archive-api` (ERA5 reanalysis) & `previous-runs-api` (`*_previous_day1` NWP forecast + day-0 analysis) | Real Pune (`2025-04-24..2026-11-01`), Delaware (`2025-01-01..2025-12-31`), Seattle (`2025-10`) hourly series used directly |

---

## 3. Detailed Candidate Dataset Audit Records

### 3.1 Real-World Operational & Facility Portals (US & India)

#### A. Food Bank of Delaware — Agency Partners (`drmh-cny3`)
- **Publisher / Source:** State of Delaware Open Data Portal / FirstMap (`Delaware FirstMap`, ArcGIS `DE_Food_Resources/FeatureServer/0`)
- **Landing / API URLs:**  
  - Metadata: `https://data.delaware.gov/api/views/drmh-cny3.json`  
  - Download: `https://data.delaware.gov/resource/drmh-cny3.json?$limit=2000`
- **Retrieved UTC:** `2026-11-10T04:58:17Z` (SHA-256 `de_drmh_cny3_rows.json`: `2e150e38e1e5df0dbfa0e7e93d4fb5f67ccb6f6f7a931f67760e94324b9979e2`, 49,333 bytes)
- **License / Access Conditions:** Socrata metadata field `license` is `None`; portal public government data on `data.delaware.gov` is provided "as-is" without warranty (`provenance: official`). Must note lack of an explicit SPDX tag in metadata.
- **Geography & Coverage:** Statewide Delaware (`lat` `[38.4592, 39.8091]`, `lon` `[-75.7625, -75.0945]`); FY2025 Q1 & Q2 snapshot (metadata `rowsUpdatedAt`: 2025-07-27 UTC).
- **Unit of Observation:** One partner pantry / distribution agency per row.
- **Fields, Units, Missingness & Sample Size (`n = 172`):**
  - `partner_name` (`172/172`, 172 unique), `address`, `city`, `state`, `zip` (0 missing)
  - `the_geom` (`Point` `[lon, lat]`, `172/172`, 169 unique coordinate pairs; 0 missing)
  - `school_pantry` (`YES`: 29, `NO`: 143; 0 missing)
  - `q1_dist_wt` (147 non-null, **25 missing**, min `190.50`, median `5,075.00`, mean `12,518.16`, max `151,004.68`, sum `1,840,170.24`)
  - `q2_dist_wt` (161 non-null, **11 missing**, min `174.00`, median `4,640.20`, mean `11,193.96`, max `105,949.20`, sum `1,802,227.83`)
  - **All `172/172` rows have `q1_dist_wt` OR `q2_dist_wt` non-null** (0 non-positive values).
  - `q3_dist_wt`, `q4_dist_wt`, `fyear`: **172/172 missing (100% null)**.
  - *Unit Caveat & Phase-2 Exclusion:* Socrata schema `de_drmh_cny3_meta.json` does not state an explicit unit string (`lb` vs `kg`) or reporting denominator for `q1_dist_wt`/`q2_dist_wt`. Per Phase-2 study governance (`pune_operational_assumptions.json` v1.1), **quarterly weights are completely omitted from quantitative modeling**, and only Delaware agency partner GPS coordinates are used alongside synthetic `seed=42` demand/capacity parameters.
- **Data Nature & Provenance Class:** **Observed** partner locations and **observed/aggregated** quarterly distribution totals; combined with synthetic surplus batches -> **Category 2**.
- **Supported Decisions & Operational Validation Limitations:** Supports empirical NGO node locations, relative demand heterogeneity across partner sizes (~3 orders of magnitude quarterly variation), and realistic travel-distance structure under Delaware weather. **Cannot** validate intra-day donor arrival timing, item perishability, cold-storage capacity, or spoilage loss because donor batches, expiry, storage caps, and food-type splits are absent.

#### B. Food Bank of Delaware — Mobile Pantries (`ykhe-m9et`) & CSFP (`wbsg-xczp`) & Home Delivery (`6jxt-rimh`) & Meal Gaps (`n977-zz2f`)
- **Publisher:** Delaware FirstMap / Food Bank of Delaware (`data.delaware.gov`)
- **API URLs:** `https://data.delaware.gov/resource/{ykhe-m9et,wbsg-xczp,6jxt-rimh,n977-zz2f}.json`
- **Sample Sizes & Missingness (Retrieved `2026-11-10T04:58–05:12Z`):**
  - `ykhe-m9et` (Mobile Pantries): `164` rows (`Q1 - FY25` & `Q2 - FY25`, 104 unique GPS coordinates); `pounds_boxes_distributed` non-null in `163/164` (median `8,072.68`, max `98,898.68`); `families_served` missing in `88/164`. Mixes weight & box counts in column title.
  - `wbsg-xczp` (CSFP Senior Boxes): `50` agency rows with GPS; `q1_wt` `50/50` (min `328`, median `2,396.5`, max `7,794`), `q2_wt` `49/50`, `q3`/`q4`/`fyear` 100% null.
  - `6jxt-rimh` (Home Delivery): `100` MultiPolygon ZIP rows; 27 missing `city`/`state`/`zipcode`.
  - `n977-zz2f` (Meal Gaps): `100` census/ZIP MultiPolygons with `number_food_insecure`, `pct_food_insecure`, `median_income`; 19 missing ZIP/county metadata.
- **License & Limitations:** Same Delaware FirstMap portal provenance (`license: None` in metadata). Useful as auxiliary demand context (`Meal Gaps`) or secondary check, but partner table `drmh-cny3` has cleaner agency-level point throughput (`172/172` with Q1 or Q2 weight).

#### C. Seattle & King County — Emergency Food and Meals (`kkzf-ntnu`)
- **Publisher / Source:** City of Seattle Human Services Department (`cos-data.seattle.gov`, `http://www.seattle.gov/humanservices/`)
- **Landing / Download URLs:** `https://cos-data.seattle.gov/api/views/kkzf-ntnu.json` | `https://cos-data.seattle.gov/resource/kkzf-ntnu.json?$limit=1000`
- **Retrieved UTC:** `2026-11-10T04:58:17Z` (SHA-256 `seattle_kkzf_ntnu_rows.json`: `dab4c32b9b2ff4f0b57559e003fd5791760c2b1ae1a32c46d3c4a862d950b468`)
- **License:** Explicit **`Public Domain`** (`licenseId: PUBLIC_DOMAIN`).
- **Geography & Coverage:** Seattle & King County, WA (`lat` `[46.8660, 48.0530]`, `lon` `[-122.5923, -121.3765]`); snapshot updated June 2026 (`date_updated: 6/29/2026`).
- **Unit of Observation:** One emergency food resource site (`269` rows total).
- **Fields & Missingness:** `food_resource_type` (`Meal`: 158, `Food Bank`: 88, `Food Bank & Meal`: 23), `operational_status` (`Open`: 228, `Unknown`: 27, `Closed`: 14; `Open` + food-bank `= 95`), `who_they_serve` (eligibility flags: general public, seniors 60+/55+/50+, youth), `address`, `latitude`, `longitude`, `days_hours`, `phone_number` (0 missing); `website` (5 missing).
- **Classification & Limitations:** Real recipient directory (**Observed** locations/operating status/category type, zero mass/demand/capacity/donor fields) -> **Category 2 geographic host backup**. Audited and retained; Delaware (`drmh-cny3`) is preferred over Seattle for Track B because Delaware includes observed distributed weights alongside coordinates.

#### D. New York City Open Data — Emergency Food Supply Gap (`4kc9-zrs2`) & Community Food Connection (`mpqk-skis`)
- **Publisher:** NYC Mayor's Office of Food Policy (`4kc9-zrs2`) and NYC Dept. of Social Services (`mpqk-skis`)
- **URLs:** `https://data.cityofnewyork.us/resource/4kc9-zrs2.json` | `https://data.cityofnewyork.us/resource/mpqk-skis.json`
- **License:** Socrata metadata `license: None` (NYC Open Data Terms of Use / public portal).
- **Sample Sizes & Coverage:**
  - `4kc9-zrs2`: `786` Neighborhood Tabulation Area (NTA)-year rows (`2022`–`2025`, `392` unique NTAs, `197` rows in `2025`). Contains modeled/estimated `supply_gap_lbs`, `unemployment_rate` (0 missing), `food_insecure_percentage` & `vulnerable_population` (`195/786` missing), `rank` (`7/786` missing). No point coordinates or facility names.
  - `mpqk-skis`: `118` citywide quarterly rows (`2011-10-01` to `2026-04-01`) reporting duplicated counts of individuals/meals served at food pantries and soup kitchens.
- **Classification & Limitations:** Too coarse (neighborhood-annual / citywide-quarterly aggregates) to ground point-to-point donor->NGO dispatch without heavy spatial disaggregation. Retained as domain background only.

#### E. City of Mesa, AZ — Feeding Mesa United Food Bank Distribution (`p4v3-2bab`)
- **Publisher:** City of Mesa Parks, Recreation and Community Facilities (`citydata.mesaaz.gov`)
- **URLs:** `https://citydata.mesaaz.gov/resource/p4v3-2bab.json?$limit=1000`
- **License:** `See Terms of Use` (`SEE_TERMS_OF_USE`).
- **Sample Size & Coverage:** `48` weekly event rows (`2020-03-27` to `2021-01-08`) at a single venue (Mesa Convention Center); fields `pounds`, `meals`, `total_households`, `individuals`, `pounds_per_household` (`1` missing row).
- **Limitations:** Single venue, no donor-NGO bipartite structure, pandemic-era aggregate counts only. Excluded from optimization runs.

#### F. India / Pune Local Public Portals (`data.gov.in`, `opendata.pmc.gov.in`, FSSAI IFSA / DonateFood.in)
- **Audit Result:** Programmatic query to `https://opendata.pmc.gov.in/api/3/action/package_search?q=food` returned `HTTP 404 Not Found` (`sanket_2026/raw_data/candidates/inspection_manifest.json`). Targeted web search confirmed `opendata.pmc.gov.in` hosts ward solid-waste and civic infrastructure datasets, while India `data.gov.in` hosts macro PDS/food-security releases and national initiatives (FSSAI *Save Food, Share Food* / IFSA / `DonateFood.in`) publish directory links rather than open per-donation CSV/JSON logs.
- **Implication:** **Among inspected public portals**, no open machine-readable Pune per-donation operational dataset was found. Consequently, SproutQ's existing Pune node table in `src/generate_data.py` (`16 PUNE_VERIFIED_NGOS` and `12 PUNE_VERIFIED_SOURCES`) represents **Pune neighborhood/landmark coordinates paired with curated illustrative quantities** (`quantity_kg`, `demand_kg`, `storage_capacity_kg`, `expiry_hours`) rather than verified operational donor/NGO feeds (**Category 2 documented semi-synthetic benchmark**).

---

### 3.2 Scholarly Repository Records (Zenodo, Harvard Dataverse, Borealis, Mendeley, GitHub)

| Repository & Identifier | Title & Publisher | License / Access | Geographic / Temporal Scope | Schema, Sample Size & Reality Status | Verdict for SproutQ |
|---|---|---|---|---|---|
| **Zenodo `10.5281/zenodo.23105385`** (v1.0.1, Concept DOI `20558879`) | *Synthetic Food Bank Network Dataset* (Lewis, Davis, Morgan — Univ. of Alabama / NC A&T) | Data/Docs: **CC-BY-4.0**; Code: **MIT**; Draft note on record page: deposited open for peer review | West Alabama Food Bank 9-county area + MS buffer; 1 simulated year, 53 Parquet tables (`1.90 GB` zip) | Fully **synthetic** pipeline (`clients`, `pantries`, `donors_grocery`, `donations`, `inventory_catalog`, OD matrices). Audited `data_dictionary.csv` (305 schema rows) + `README.md`: `inventory_catalog` `shelf_life_days` is **NULL in 316/317 rows**; donor names/locations are synthetic/jittered ~150 m; no weather | Strictly **Category 3 (Synthetic)**. Documented as an external synthetic benchmark reference; not used in place of Category 1 data and requires `pyarrow`/DuckDB if ever parsed |
| **Zenodo `10.5281/zenodo.18354909`** (FoodXcess UKM) | *FoodXcess Food Collection Log (Responses)* (Murugan, UKM) | **CC-BY-4.0** (`open`) | Universiti Kebangsaan Malaysia campus cafeterias | Single `[PROTECTED] FoodXcess Food Collection Log (Responses).xlsx` (`59.5 KB`), monthly aggregated surplus weights & estimated avoided CO2. Protected file **not** bypassed or decrypted | Excluded (protected/monthly aggregated campus log; lacks coordinates, NGO capacity, expiry, hourly weather) |
| **Zenodo `10.5281/zenodo.14950594`** | *Mobile Application for Food Donation and Composting* (Alsayaydeh et al.) | **CC-BY-4.0** (`open`) | Generic (`City Center`, `Suburb`, `Downtown`, `Industrial Area`), `Jan 2025` | Inspected `Food_Donations.csv` (**20 rows**, weights `0.75–4.91 kg`, Veg/Non-Veg) and `Rider_Deliveries.csv` (**20 rows**, no coordinates, no NGO capacities, no expiry) | Rejected — trivial 20-row CSV without GIS or capacity |
| **Zenodo `10.5281/zenodo.23660393`** | *Osrednjeslovenska (Ljubljana region): Food Redistribution System Dynamics Model* (Soklič et al.) | **CC-BY-4.0** (`open`) | Ljubljana region, Slovenia | 3 files (`.xlsx`/`.pdf`): regional system-dynamics stocks/flows and scenario aggregates | Rejected for dispatch optimization — aggregate macro SD simulation, not donor->NGO matching |
| **Harvard Dataverse `10.7910/DVN/QV7H9D`** | *Can Government Investment in Food Pantries Decrease Food Insecurity?* (Hamel & Harman) | **CC0 1.0** (`fileAccessRequest: true` on `.xlsx`/`.tab` files in API metadata) | US counties (USDA AMS Farmers to Families Food Box Program, 2020–2021) | County-level FOIA distribution spreadsheets & Stata `.do`/R replication code | Aggregate US county-level policy econometrics; unsuitable for micro-level batch dispatch |
| **Harvard Dataverse `10.7910/DVN/LAURPZ`** | *Food Pantry Selection Solutions* (Wilson et al.) | **CC0 1.0** | US client-choice food pantries (behavioral nudges) | Single `Order and Packaging Odds Ratio_data transformation.do` (2,292 bytes) — transform script only, no raw data | Rejected — no raw operational data attached |
| **Borealis `10.34990/FK2/GHL06P`** | *Charitable Food Descriptors Located in 12 States in America* (Riediger) | DataCite metadata `rightsList: []` | 12 US States | Pantry location & faith-based affiliation descriptors | Rejected — no throughput, donors, or expiry |
| **GitHub `grubhub/mdrplib`** | *Meal Delivery Routing Problem Test Instance Library* | Public GitHub repo (`license: null` in API metadata) | Synthetic benchmark instances for commercial restaurant courier routing | Commercial hot-meal courier benchmarks; unrelated NGO capacity / spoilage / charitable prioritization rules | Mentioned as related routing benchmark literature; not used for food bank supply matching |
| **Mendeley `10.17632/mr9kbjkjk8` / `pdz4cys2r7`** | *Food bank network design Tehran city* (DataCite hit) & Mendeley query check | N/A | N/A | Public unauthenticated REST query `/api/datasets/<id>` returned generic Mendeley catalog search results (`results: [...]`) rather than record files | Marked unverified / not usable programmatically without browser portal interaction; not used |

---

### 3.3 Real Historical Weather & Decision-Time Forecast Data (Open-Meteo)

To evaluate weather-aware urgency and transit delay without future-information leakage, we archived both **ERA5 reanalysis (`archive-api.open-meteo.com`, unavailable at decision time — used strictly as post-event oracle reference)** and **decision-time 1-day-ahead NWP forecasts** (`previous-runs-api.open-meteo.com`, `*_previous_day1` variables):

- **Provider & License:** Open-Meteo (`https://open-meteo.com/en/terms`). Data is licensed under **CC BY 4.0** (attribution required); the unauthenticated public API tier is restricted to **non-commercial research/educational use**.
- **Archived Raw Files & Coverage (`0` missing values across all checked arrays):**
  1. **Pune Seasonal Archive + 1-Day-Ahead Forecasts** (`openmeteo_pune_prevruns_seasons.json`, grid cell `18.523726, 73.86876`, IST): **`12,600` hourly rows** (`2025-04-24T00:00` to `2026-09-30T23:00`).  
     - Realized analysis `temperature_2m`: `13.0–41.8 °C` (1-day-ahead forecast `13.4–41.9 °C`)  
     - Realized `relative_humidity_2m`: `9–100%` (forecast `8–100%`)  
     - Realized `precipitation`: `0.0–14.5 mm/h` (forecast `0.0–51.6 mm/h`)  
     - *Concrete forecast-vs.-realized regimes observed in file:*  
       - Summer heat afternoon (`2025-05-15 14:00`): forecast `30.9 °C, 62% RH, 0.4 mm` vs. realized `35.0 °C, 37% RH, 0.2 mm`  
       - Peak heat (`2026-05-12 13:00`): forecast `41.2 °C` vs. realized `41.8 °C`  
       - Peak monsoon rain (`2025-07-21 11:00`): forecast `0.0 mm/h` vs. realized `14.5 mm/h` (demonstrates genuine missed precipitation alert in day-ahead NWP)  
       - Humid late-monsoon (`2025-09-28 14:00`): forecast `24.1 °C, 91% RH` vs. realized `21.6 °C, 93% RH, 1.5 mm`  
       - Cool winter morning (`2026-01-15 08:00`): forecast `18.8 °C, 62% RH` vs. realized `19.0 °C, 62% RH`  
  2. **Pune ERA5 Reanalysis** (`openmeteo_pune_2025_apr_sep_daily_hourly.json` & `openmeteo_pune_archive_2025_2026.json`): fills continuous daily/hourly ERA5 series up to `2026-11-01`.
  3. **Delaware CY2025 & July 2025 Forecast Pair** (`openmeteo_delaware_archive_2025.json`: `8,760/8,760` hrs `-11.1–35.7 °C`; `openmeteo_delaware_prevruns_2025.json` grid `39.1691, -75.5160`, EDT, July 2025): **`744/744` hourly rows**, realized `16.7–34.2 °C`, peak rain `59.0 mm/h` on `2025-07-14T22:00` (vs. `0.0 mm/h` forecast) and peak heat `34.2 °C` on `2025-07-08T13:00` (vs. `34.7 °C` forecast).
  4. **Seattle Oct 2025 Forecast Pair** (`openmeteo_seattle_prevruns_2025.json`, grid `47.5956, -122.3244`, PDT): **`744/744` hourly rows**, `3.4–20.8 °C`, rain `0.0–7.9 mm/h`.
- **Methodological Limitations (Must Be Disclosed in Paper):**
  - Open-Meteo reanalysis / NWP represents ~9–25 km spatial grid-cell averages rather than hyper-local urban street canyons, indoor kitchen staging temperatures, or road-level waterlogging depth.
  - Physical food-spoilage trajectories (actual microbial CFU counts or visual rejection) are **not** measured by weather archives; weather inputs map through SproutQ's deterministic linear temperature/humidity decay proxy (with Rothfusz heat-index classification, `src/weather_service.py`) solely as an operational urgency proxy.

---

## 4. Existing Repository Datasets Audit (`data/` and `src/generate_data.py`)

- `src/generate_data.py`: Uses 16 named Pune NGOs (`PUNE_VERIFIED_NGOS`) and 12 named Pune donor profiles (`PUNE_VERIFIED_SOURCES`). While neighborhood names and WGS-84 coordinates locate real Pune hubs, `quantity_kg`, `demand_kg`, `storage_capacity_kg`, `expiry_hours`, `beneficiaries`, `priority`, `accepted_categories`, and unseeded extra random entities (`random.uniform(...)` when `n > 12` or `16`) are **curated/generated synthetic operational assumptions** -> **Category 2**.
- `data/instance_4x4.json`, `instance_6x4.json`, `instance_8x6.json`, `instance_8x8.json`, `instance_16x16.json`, `instance_25x15.json`, `instance_50x30.json`, `instance_100x50.json`: Preserved historical instances (**do not alter**). All sizes > `12x16` fall back to procedural random nodes without frozen seed headers inside the JSONs; classified **Category 2** (`<=12x16` Pune) or **Category 3** (large procedural).
- `data/instance_bottleneck.json`: Constructed 2-source × 1-NGO tight-capacity example (`100 kg` capacity vs. `200 kg` total supply) specifically built to isolate thermal urgency routing shifts. Preserved unchanged (**Category 3 / constructed stress test**).

---

## 5. Implemented Semi-Synthetic & Synthetic Evaluation Strategy (Phase 2 Executed)

With no internal operational donation/NGO records available, the study proceeds strictly with **documented semi-synthetic and synthetic benchmarks** across three frozen, SHA-256 checksummed tracks ([`SCENARIOS_MANIFEST.json`](file:///c:/Users/Omkar/Desktop/Hack4Hummanity/sanket_2026/data/scenarios/SCENARIOS_MANIFEST.json)):
1. **Track A — Pune Documented Semi-Synthetic Benchmarks (Category 2):** Grounded Pune neighborhood/landmark coordinates + curated illustrative quantities (`4×4` dev/eval seasonal splits and `12×16` `0.40×` capacity-tight evaluation) paired with Open-Meteo **`previous_day1` NWP forecasts** for optimization and **ERA5 reanalysis (unavailable at decision time, used strictly as post-event oracle reference)** for paired forecast-vs.-oracle audit.
2. **Track B — Food Bank of Delaware Secondary Geography Check (Category 2):** Real Delaware Agency Partner (`drmh-cny3`) GPS coordinates (`10` unique `seed=42` locations, **`q1_dist_wt`–`q4_dist_wt` completely omitted** due to unverified units) + `seed=42` synthetic donor/demand/capacity quantities + hottest July 2025 Open-Meteo `previous_day1` forecast.
3. **Track C — Synthetic Stress, Negative Control & 13-Qubit Capacity-QUBO Verification (Category 3):** Preserved baselines (`instance_4x4`, `instance_bottleneck`), `72 h` canned-goods negative control (`synth_no_weather_effect`), high-scarcity baseline (`synth_scarcity_high`), and exact `13`-qubit unit-`40 kg` Capacity-QUBO (`synth_capacity_binding_small`, `2^13 = 8,192` states) evaluated across exact enumeration, CBC, and repeated QAOA simulations (`qaoa_env`).

