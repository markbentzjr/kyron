# Florida (FL) — harvest folder

_Generated 2027-01-01 from `us_national_registry.json` — rerun `tools/coverage/gen_state_harvest_dirs.py`; do not hand-edit the tables._

- **Pack status:** published to the data-packs release
- **Availability:** DOWNLOADABLE-VERIFIED (bytes sha256-checked against the signed index)
- **Manifest:** https://github.com/markbentzjr/kyron/releases/download/data-packs/us-fl.manifest.json
- **Pipeline:** harvest/fl_dbpr/ — published pack
- **Summary:** Pack published to the data-packs release; manifest, artifact bytes, SQLite metadata/counts, and signed index verified 2027-01-01 (70,033 places, 44,660 inspections; datasetVersion 2026-10-15.1).

## Official sources

### Florida Department of Business & Professional Regulation (DBPR), Hotels & Restaurants (fl-dbpr)

| field | value |
|---|---|
| coverage | Statewide |
| access | bulk-csv |
| website | https://www2.myfloridalicense.com/hotels-restaurants/ |
| violations | full |
| history | latest-only |
| result model | DISPOSITION |
| status | pack-built |
| verified | 2026-10-13 |
| refresh | Harvest pipeline harvest/fl_dbpr -> tools/packs/build_pack.py |
| notes | No numeric score: outcomes are dispositions (met standards, warning, closure…). District CSV extracts + inspection detail pages. Pack built and app-verified (70,051 places). |

<!-- KEEP: freeform notes below this line are preserved across regens -->
