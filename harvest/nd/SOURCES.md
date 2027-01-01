# North Dakota (ND) — harvest folder

_Generated 2027-01-01 from `us_national_registry.json` — rerun `tools/coverage/gen_state_harvest_dirs.py`; do not hand-edit the tables._

- **Pack status:** built locally, not published
- **Availability:** STAGED-LOCAL (pack exists on disk, not published)
- **Summary:** Partial local violations-only pack for the state program and five portal-listed local units; geocodes unresolved and not downloadable.

## Official sources

### North Dakota Health & Human Services — Food and Lodging (nd-doh)

| field | value |
|---|---|
| coverage | State program + five local health units exposed by the portal |
| access | html |
| website | https://fims.doh.nd.gov/Web/Inspection/PublicInspectionSearch.aspx |
| violations | full |
| history | some-history |
| result model | VIOLATIONS_ONLY |
| status | source-verified |
| verified | 2026-11-17 |
| blocker | Automated search returned no parseable results on 2026-12-16; refresh remains paused. |
| restrictions | The portal says only the two most recent inspection reports are available online and lists five local units; other jurisdictions are absent. No redistribution terms verified; address-level geocodes are unresolved. |
| notes | Real inspection pages were fetched and normalized into a local staged pack. No numeric score is published; violation narratives are preserved. The pack is not downloadable. |
| next_step | Confirm redistribution permission and address-level locations for the state program and five listed local units before restarting the paused harvest. |

<!-- KEEP: freeform notes below this line are preserved across regens -->
