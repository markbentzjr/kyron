# Nebraska (NE) — harvest folder

_Generated 2027-01-01 from `us_national_registry.json` — rerun `tools/coverage/gen_state_harvest_dirs.py`; do not hand-edit the tables._

- **Pack status:** no pack
- **Availability:** none
- **Summary:** JS-only state app; can't be confirmed without a browser session.

## Official sources

### Nebraska Department of Agriculture (ne-nda)

| field | value |
|---|---|
| coverage | Statewide |
| access | html |
| website | https://ecmp.nebraska.gov/agr-fspav/index.html |
| violations | unverified |
| history | unverified |
| result model | UNKNOWN |
| status | blocked |
| verified | 2026-10-22 |
| blocker | Portal fetched 200 but renders a JS-only search app; result model and history could not be confirmed by plain HTTP GET. |
| notes | Lincoln-Lancaster and Douglas/Omaha (biggest populations) publish separately. |
| next_step | Inspect the state portal's JavaScript search to confirm its endpoint, result fields, and geographic scope; ask NDA to confirm reuse terms before harvesting. |

<!-- KEEP: freeform notes below this line are preserved across regens -->
