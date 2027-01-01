# Kentucky (KY) — harvest folder

_Generated 2027-01-01 from `us_national_registry.json` — rerun `tools/coverage/gen_state_harvest_dirs.py`; do not hand-edit the tables._

- **Pack status:** published to the data-packs release
- **Availability:** DOWNLOADABLE-VERIFIED (bytes sha256-checked against the signed index)
- **Manifest:** https://github.com/markbentzjr/kyron/releases/download/data-packs/us-ky.manifest.json
- **Summary:** Pack published to the data-packs release; manifest, artifact bytes, SQLite metadata/counts, and signed index verified 2027-01-01 (5,118 places, 11,682 inspections; datasetVersion 2026-11-18.1).

## Official sources

### Kentucky local health departments (ky-fragmented)

| field | value |
|---|---|
| coverage | Kentucky local health departments; public access varies by county |
| access | official-link-only |
| website | https://www.chfs.ky.gov/agencies/dph/dphps/fsb/Pages/retailfoodprogram.aspx |
| violations | unverified |
| history | unverified |
| result model | UNKNOWN |
| status | official-link-only |
| verified | 2027-01-01 |
| restrictions | No reproducible automated access verified; official link only — NOT integrated restaurant data. |
| notes | Kentucky CHFS retail food program page fetched HTTP 200 on 2027-01-01. CHFS says local health departments issue retail-food permits; this page does not provide a statewide inspection results feed or reuse terms. Local agencies publish different result models and portals. |
| next_step | Ask Kentucky CHFS whether the CDPEHS public search covers local departments statewide and what reuse terms apply; retain Louisville-only pack scope meanwhile. |

### Louisville Metro Department of Public Health & Wellness (ky-louisville)

| field | value |
|---|---|
| coverage | City of Louisville / Jefferson County (Louisville Metro) |
| access | api |
| website | https://louisville-metro-opendata-lojic.hub.arcgis.com/datasets/LOJIC::louisville-metro-ky-restaurant-inspection-scores |
| violations | unverified |
| history | latest-only |
| result model | SCORE_100_HIGH |
| status | pack-built |
| verified | 2027-01-01 |
| last refresh | 2026-11-18 |
| refresh | Harvest pipeline harvest/opendata |
| notes | Official Louisville Metro / LOJIC dataset and FoodServiceData FeatureServer (HTTP 200 on 2027-01-01): 0-100 score and A/B/C grade per inspection, one year of records. The service table has no coordinate fields. Louisville Metro's open-data policy applies PDDL and permits copying, distribution, and derivative works. |

<!-- KEEP: freeform notes below this line are preserved across regens -->
