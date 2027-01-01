# Wyoming (WY) — harvest folder

_Generated 2027-01-01 from `us_national_registry.json` — rerun `tools/coverage/gen_state_harvest_dirs.py`; do not hand-edit the tables._

- **Pack status:** built locally, not published
- **Availability:** STAGED-LOCAL (pack exists on disk, not published)
- **Pipeline:** harvest/sfi/ — SafeFoodInspection adapter
- **Summary:** Partial local routine-inspection pack; geocodes unresolved and not downloadable.

## Official sources

### Wyoming Department of Agriculture — Consumer Health Services (wy-wda)

| field | value |
|---|---|
| coverage | WDA-administered areas; excludes local health departments in Laramie, Natrona, Sublette, Sweetwater and Teton Counties, and the City of Laramie |
| access | html |
| website | https://wda.safefoodinspection.com/Inspection/PublicInspectionSearch.aspx |
| violations | full |
| history | some-history |
| result model | PASS_FAIL |
| status | source-verified |
| verified | 2026-10-22 |
| blocker | Automated search returned no parseable results on 2026-12-16; refresh remains paused. |
| restrictions | Routine inspections only; follow-up and other inspection types are not included. No redistribution terms verified; address-level geocodes are unresolved. |
| notes | 'Food Safety 5.5' public portal; source-native In/Out values and violation explanations are preserved. Local data pack is staged only and is not downloadable. |
| next_step | Confirm reuse rights and accurate address-level locations for WDA routine inspections, then resume harvesting only after parser and location checks pass. |

<!-- KEEP: freeform notes below this line are preserved across regens -->
