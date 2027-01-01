# Minnesota (MN) — harvest folder

_Generated 2027-01-01 from `us_national_registry.json` — rerun `tools/coverage/gen_state_harvest_dirs.py`; do not hand-edit the tables._

- **Pack status:** published to the data-packs release
- **Availability:** DOWNLOADABLE-VERIFIED (bytes sha256-checked against the signed index)
- **Manifest:** https://github.com/markbentzjr/kyron/releases/download/data-packs/us-mn.manifest.json
- **Summary:** Pack published to the data-packs release; manifest, artifact bytes, SQLite metadata/counts, and signed index verified 2027-01-01 (2,955 places, 10,650 inspections; datasetVersion 2027-01-01.1).

## Official sources

### City of Minneapolis Health Department — Environmental Health (mn-minneapolis)

| field | value |
|---|---|
| coverage | Minneapolis |
| access | api |
| website | https://services.arcgis.com/afSMGVsC7QlRK1kZ/arcgis/rest/services/Food_Inspections/FeatureServer |
| violations | full |
| history | some-history |
| result model | SCORE_100_HIGH |
| status | pack-built |
| verified | 2026-12-31 |
| last refresh | 2027-01-01 |
| refresh | Harvest pipeline harvest/opendata (minneapolis) |
| restrictions | Minneapolis only; the Minnesota Department of Health does not publish a statewide online inspection portal. |
| notes | City-owned ArcGIS Food_Inspections service (item owner City_of_Minneapolis, weekly official refresh, CC0 1.0 public-domain dedication). Native inspection score/result text, violation priority and inspector comments are preserved; coordinates come only from the source latitude/longitude fields. Pack built with 2,955 places and 10,650 inspections. |

### Minnesota Department of Health (FPLS) (mn-mdh)

| field | value |
|---|---|
| coverage | Statewide-program page only |
| access | official-link-only |
| website | https://www.health.state.mn.us/communities/environment/food/index.html |
| violations | none |
| history | unverified |
| result model | UNKNOWN |
| status | official-link-only |
| verified | 2026-10-22 |
| restrictions | No reproducible automated access verified; official link only — NOT integrated restaurant data. |
| notes | Page fetched 200 but confirms: no online inspection portal; reports by request. Delegated local agencies outside Minneapolis publish their own portals. |
| next_step | Identify delegated local health agencies outside Minneapolis, then verify their public inspection fields and redistribution terms before adding data. |

<!-- KEEP: freeform notes below this line are preserved across regens -->
