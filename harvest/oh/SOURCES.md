# Ohio (OH) — harvest folder

_Generated 2027-01-01 from `us_national_registry.json` — rerun `tools/coverage/gen_state_harvest_dirs.py`; do not hand-edit the tables._

- **Pack status:** published to the data-packs release
- **Availability:** DOWNLOADABLE-VERIFIED (bytes sha256-checked against the signed index)
- **Manifest:** https://github.com/markbentzjr/kyron/releases/download/data-packs/us-oh.manifest.json
- **Summary:** Pack published to the data-packs release; manifest, artifact bytes, SQLite metadata/counts, and signed index verified 2027-01-01 (6,995 places, 60,522 inspections; datasetVersion 2026-11-18.1).

## Official sources

### Ohio Department of Health + local health districts (oh-odh)

| field | value |
|---|---|
| coverage | Statewide (not verified) |
| access | official-link-only |
| website | https://odh.ohio.gov/know-our-programs/food-safety/ |
| violations | unverified |
| history | unverified |
| result model | UNKNOWN |
| status | official-link-only |
| restrictions | No reproducible automated access verified; official link only — NOT integrated restaurant data. |
| notes | Fragmented (registry doc 2026-10-13): a state database exists but public access is via ~local health districts, many on HealthSpace; many jurisdictions publish violations without an overall score. |
| next_step | Ask Ohio DOH for the current local-district directory and public data route; verify each district's result fields and reuse terms outside Cincinnati. |

### City of Cincinnati Health Department — Food Safety Program (oh-cincinnati)

| field | value |
|---|---|
| coverage | City of Cincinnati |
| access | api |
| website | https://data.cincinnati-oh.gov/d/rg6p-b3h3 |
| violations | full |
| history | full-history |
| result model | VIOLATIONS_ONLY |
| status | pack-built |
| verified | 2026-11-18 |
| last refresh | 2026-11-18 |
| refresh | Harvest pipeline harvest/opendata |
| notes | Socrata rg6p-b3h3, per-violation rows with inspector comments; 347,668 rows fetched 2026-11-18. |

<!-- KEEP: freeform notes below this line are preserved across regens -->
