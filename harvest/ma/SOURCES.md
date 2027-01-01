# Massachusetts (MA) — harvest folder

_Generated 2027-01-01 from `us_national_registry.json` — rerun `tools/coverage/gen_state_harvest_dirs.py`; do not hand-edit the tables._

- **Pack status:** published to the data-packs release
- **Availability:** DOWNLOADABLE-VERIFIED (bytes sha256-checked against the signed index)
- **Manifest:** https://github.com/markbentzjr/kyron/releases/download/data-packs/us-ma.manifest.json
- **Summary:** Pack published to the data-packs release; manifest, artifact bytes, SQLite metadata/counts, and signed index verified 2027-01-01 (11,409 places, 219,919 inspections; datasetVersion 2026-11-18.1).

## Official sources

### City of Boston Inspectional Services (ma-boston)

| field | value |
|---|---|
| coverage | Boston |
| access | bulk-csv |
| website | https://data.boston.gov/dataset/food-establishment-inspections |
| violations | full |
| history | full-history |
| result model | PASS_FAIL |
| status | pack-built |
| verified | 2026-10-22 |
| last refresh | 2026-11-18 |
| refresh | Harvest pipeline harvest/opendata |
| notes | Analyze Boston CKAN, daily refresh, per-violation rows with inspector comments (fetched 200 with data 2026-10-22). |

### Massachusetts DPH Food Protection Program (ma-dph)

| field | value |
|---|---|
| coverage | State-inspected facilities |
| access | html |
| website | https://dphanalytics.hhs.mass.gov/ibmcognos/bi/?pathRef=MEPHTN/inspections/food-protection/food-protection-list |
| violations | unverified |
| history | unverified |
| result model | UNKNOWN |
| status | blocked |
| verified | 2026-10-22 |
| blocker | Cognos JS report serves an empty body to non-browser fetches; municipal boards inpublish independently. |
| notes | ~350 municipal health boards are the real publishers. |
| next_step | Ask Massachusetts DPH for a statewide inspection export and reuse terms; otherwise verify municipal board feeds outside Boston one at a time. |

<!-- KEEP: freeform notes below this line are preserved across regens -->
