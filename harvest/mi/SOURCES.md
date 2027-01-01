# Michigan (MI) — harvest folder

_Generated 2027-01-01 from `us_national_registry.json` — rerun `tools/coverage/gen_state_harvest_dirs.py`; do not hand-edit the tables._

- **Pack status:** published to the data-packs release
- **Availability:** DOWNLOADABLE-VERIFIED (bytes sha256-checked against the signed index)
- **Manifest:** https://github.com/markbentzjr/kyron/releases/download/data-packs/us-mi.manifest.json
- **Summary:** Pack published to the data-packs release; manifest, artifact bytes, SQLite metadata/counts, and signed index verified 2027-01-01 (8,017 places, 16,507 inspections; datasetVersion 2026-11-18.1).

## Official sources

### Michigan Dept. of Agriculture & Rural Development — MiSafe (mi-mdard)

| field | value |
|---|---|
| coverage | Grocery/processor facilities ONLY (NOT restaurants) |
| access | html |
| website | https://www2.mda.state.mi.us/MiSafe/Default |
| violations | full |
| history | full-history |
| result model | UNKNOWN |
| status | blocked |
| verified | 2026-10-22 |
| blocker | MiSafe (fetched 200 OK) explicitly EXCLUDES restaurants — those are inspected by ~45 local health agencies with their own portals. |
| notes | Do not count MiSafe as restaurant data; Kent County et al. are the real restaurant publishers. |
| next_step | Confirm MiSafe's non-restaurant scope with MDARD, then locate official local health department restaurant portals outside Detroit and verify their reuse terms. |

### Detroit Health Department — Environmental Health Services (mi-detroit)

| field | value |
|---|---|
| coverage | City of Detroit |
| access | api |
| website | https://data.detroitmi.gov/pages/restaurant-inspections |
| violations | full |
| history | full-history |
| result model | SCORE_100_HIGH |
| status | pack-built |
| verified | 2026-11-18 |
| last refresh | 2026-11-18 |
| refresh | Harvest pipeline harvest/opendata |
| notes | ArcGIS food_service_establishment_inspections (establishments, inspections, violations layers); 8,015 establishments fetched 2026-11-18. |

<!-- KEEP: freeform notes below this line are preserved across regens -->
