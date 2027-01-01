# Illinois (IL) — harvest folder

_Generated 2027-01-01 from `us_national_registry.json` — rerun `tools/coverage/gen_state_harvest_dirs.py`; do not hand-edit the tables._

- **Pack status:** published to the data-packs release
- **Availability:** DOWNLOADABLE-VERIFIED (bytes sha256-checked against the signed index)
- **Manifest:** https://github.com/markbentzjr/kyron/releases/download/data-packs/us-il.manifest.json
- **Pipeline:** harvest/socrata_cities/ — chicago source
- **Summary:** Pack published to the data-packs release; manifest, artifact bytes, SQLite metadata/counts, and signed index verified 2027-01-01 (14,704 places, 35,664 inspections; datasetVersion 2026-11-17.1).

## Official sources

### Chicago Department of Public Health (il-chicago)

| field | value |
|---|---|
| coverage | Chicago |
| access | api |
| website | https://data.cityofchicago.org/Health-Human-Services/Food-Inspections/4ijn-s7e5 |
| violations | full |
| history | some-history |
| result model | PASS_FAIL |
| status | pack-built |
| verified | 2026-10-25 |
| last refresh | 2026-11-17 |
| refresh | Harvest pipeline None |
| restrictions | Chicago only; the rest of Illinois is fragmented. |
| notes | Socrata (SODA) API; pass / pass-with-conditions / fail; violations field with codes and inspector comments. Pack BUILT locally 2026-10-25 over a 2-year window (14,823 places / 36,070 inspections). Attribution: City of Chicago Data Portal. |

### Rest of Illinois (local health departments) (il-statewide)

| field | value |
|---|---|
| coverage | Statewide (not verified) |
| access | official-link-only |
| website | https://dph.illinois.gov/topics-services/food-safety.html |
| violations | unverified |
| history | unverified |
| result model | UNKNOWN |
| status | official-link-only |
| restrictions | No reproducible automated access verified; official link only — NOT integrated restaurant data. |
| notes | No statewide results portal verified. |
| next_step | Inventory local health departments outside Chicago, then verify each agency's inspection access, geographic scope, and reuse terms. |

<!-- KEEP: freeform notes below this line are preserved across regens -->
