# Kyron National Coverage Matrix

Generated from `tools/coverage/coverage_pipeline.py` on 2027-01-01.

**Status vocabulary (distinct, do not conflate):**
- **integrated** — data ships in the app (bundled seed and/or live sync).
- **pack-built** — verified ingestion + validated pack built; publication
  state tracked separately.
- **source-verified** — official endpoint DIRECTLY verified reachable with
  real content; no ingestion yet. Still not user-facing data.
- **official-link-only** — official portal known; NOT integrated and never
  counted as restaurant data.
- **blocked** — a named blocker prevents integration.
- **UNKNOWN** result model — no native result scale is verified; the app
  applies no score bands or thresholds.

**Pack download vocabulary:** `downloadable-verified` (manifest + artifact
fetched and hash-checked) is the ONLY state in which the app may offer a
download. `declared-only` = publication claimed but the artifact could not
be verified. `verification-failed` records a failed manifest, payload, or
signature check; host reachability cannot make that pack downloadable.
`staged-local` = built locally, not published.

**Pack scope vocabulary:** `statewide` is the ONLY scope counted as
statewide coverage. `partial` means a named city/county/region or a
geographically excluded state program. `proof` means a bounded proof or
sample artifact. Partial and proof artifacts are never statewide coverage.

**Source audit fields:** every source row records its jurisdiction,
official URL, coverage scope, chain-of-custody provenance, native result
model, verification date, limitations, and next step. A link or verified
endpoint is never presented as downloadable restaurant data unless the
pack availability and artifact verification fields independently agree.

**Current 50-state artifact count (derived from the registry):**
- **29** states have a verified downloadable pack.
- Including bundled Alabama, **30 of 50** states have artifact-backed data either integrated in the app or available as a verified download: **9 statewide**, **17 partial-jurisdiction**, and **4 bounded proof** datasets.
- Only the **9 statewide** rows count as statewide coverage: **1** integrated/bundled state plus **8** verified downloadable statewide packs. Partial and proof artifacts are real data for their named or bounded scope, but they are never statewide coverage.
- **2** more states have partial staged-local packs (built but not published or downloadable); **18** states have no integrated or downloadable artifact. Therefore **20** states currently lack installable artifact-backed data.

Each of the 50 states is assigned to EXACTLY ONE primary tier below
(first matching rule: integrated → pack downloadable → pack built/declared
→ source verified → link-only/blocked); D.C. is reported as its own
federal-district row and is not folded into the 50-state tallies.

## Alabama (AL) — `us-al`

**Primary tier:** Integrated (live in app) · **Result model:** SCORE_100_HIGH · **Pack:** bundled (bundled) · **Pack scope:** statewide — counts as statewide coverage; source-specific model/history limits remain documented below

Shipped bundled in the APK; three live sync sources.

| Source | Official jurisdiction / URL | Scope | Access / provenance | Native model | Violations / history | Status | Verified | Limits, evidence, and next steps |
|---|---|---|---|---|---|---|---|---|
| al-jcdh | Jefferson County Department of Health ([official link](https://www.jcdh.org/SitePages/Programs-Services/Scores-Lists/Food/FoodServScores.aspx)) | Jefferson County | live-sync; official source → live-sync/bundled app data; In-app live adapter (every ~12 h) + bundled seed | SCORE_100_HIGH | full / full-history | integrated | 2026-10-13 | Scores plus full violation detail and per-place inspection history. Next step: Keep live source verification and native-result regression coverage current. |
| al-adph | Alabama Department of Public Health ([official link](https://foodscores.state.al.us/default.aspx)) | Statewide (65 counties) | html; official source → live-sync/bundled app data; In-app live adapter (county re-checks ~20 h) + bundled seed | SCORE_100_HIGH | none / latest-only | integrated | 2026-10-13 | ASP.NET statewide search; latest score + inspection date only. Tallapoosa County upstream HTTP 500 (README caveat). Restriction: Jefferson and Mobile are NOT served by ADPH — separate agencies. Next step: Keep live source verification and native-result regression coverage current. |
| al-mchd | Mobile County Health Department ([official link](https://mchd.org/)) | Mobile County | html; official source → live-sync/bundled app data; In-app live adapter (admin-ajax table) | SCORE_100_HIGH | none / some-history | integrated | 2026-10-13 | Up to 4 dated inspections per establishment; no violation detail. Next step: Keep live source verification and native-result regression coverage current. |

## Florida (FL) — `us-fl`

**Primary tier:** Pack downloadable (artifact verified) · **Result model:** DISPOSITION · **Pack:** published (downloadable-verified) · **Pack scope:** statewide — counts as statewide coverage; source-specific model/history limits remain documented below · **Pack host:** reachable (checked 2027-01-01) · **Artifact verified:** 2027-01-01

Pack published to the data-packs release; manifest, artifact bytes, SQLite metadata/counts, and signed index verified 2027-01-01 (70,033 places, 44,660 inspections; datasetVersion 2026-10-15.1).

| Source | Official jurisdiction / URL | Scope | Access / provenance | Native model | Violations / history | Status | Verified | Limits, evidence, and next steps |
|---|---|---|---|---|---|---|---|---|
| fl-dbpr | Florida Department of Business & Professional Regulation (DBPR), Hotels & Restaurants ([official link](https://www2.myfloridalicense.com/hotels-restaurants/)) | Statewide | bulk-csv; official source → harvest pipeline → verified pack artifact; Harvest pipeline harvest/fl_dbpr -> tools/packs/build_pack.py | DISPOSITION | full / latest-only | pack-built | 2026-10-13 | No numeric score: outcomes are dispositions (met standards, warning, closure…). District CSV extracts + inspection detail pages. Pack built and app-verified (70,051 places). Next step: Keep the published artifact byte- and signed-index-verified before downloads remain offered. |

## Georgia (GA) — `us-ga`

**Primary tier:** Pack downloadable (artifact verified) · **Result model:** SCORE_100_HIGH · **Pack:** published (downloadable-verified) · **Pack scope:** partial — NOT statewide coverage · **Pack host:** reachable (checked 2027-01-01) · **Artifact verified:** 2027-01-01

Pack published to the data-packs release; manifest, artifact bytes, SQLite metadata/counts, and signed index verified 2027-01-01 (35,937 places, 148,203 inspections; datasetVersion 2026-12-20.1).

| Source | Official jurisdiction / URL | Scope | Access / provenance | Native model | Violations / history | Status | Verified | Limits, evidence, and next steps |
|---|---|---|---|---|---|---|---|---|
| ga-dph | Georgia Department of Public Health ([official link](https://ga.healthinspections.us/stateofgeorgia/)) | Statewide (excl. Gwinnett/Newton/Rockdale) | html; official source → harvest pipeline → verified pack artifact; Harvest pipeline None | SCORE_100_HIGH | full / some-history | pack-built | 2026-10-13 | 100-point scale with A/B/C/U grades; full inspector notes. Restriction: Gwinnett, Newton and Rockdale counties are NOT in the statewide search. Next step: Keep the published artifact byte- and signed-index-verified before downloads remain offered. |

## Tennessee (TN) — `us-tn`

**Primary tier:** Pack downloadable (artifact verified) · **Result model:** SCORE_100_HIGH · **Pack:** published (downloadable-verified) · **Pack scope:** statewide — counts as statewide coverage; source-specific model/history limits remain documented below · **Pack host:** reachable (checked 2027-01-01) · **Artifact verified:** 2027-01-01

Pack published to the data-packs release; manifest, artifact bytes, SQLite metadata/counts, and signed index verified 2027-01-01 (33,262 places, 122,079 inspections; datasetVersion 2026-10-16.1).

| Source | Official jurisdiction / URL | Scope | Access / provenance | Native model | Violations / history | Status | Verified | Limits, evidence, and next steps |
|---|---|---|---|---|---|---|---|---|
| tn-tdh | Tennessee Department of Health ([official link](https://inspections.myhealthdepartment.com/tennessee)) | Statewide | html; official source → harvest pipeline → verified pack artifact; Harvest pipeline harvest/tn | SCORE_100_HIGH | full / some-history | pack-built | 2026-10-13 | Statewide scores with per-violation observation text (HealthSpace platform). Place dataset built (122,091 detail pages); the validated pack was subsequently published and byte-verified. Next step: Keep the published artifact byte- and signed-index-verified before downloads remain offered. |

## South Carolina (SC) — `us-sc`

**Primary tier:** Pack downloadable (artifact verified) · **Result model:** SCORE_100_HIGH · **Pack:** published (downloadable-verified) · **Pack scope:** statewide — counts as statewide coverage; source-specific model/history limits remain documented below · **Pack host:** reachable (checked 2027-01-01) · **Artifact verified:** 2027-01-01

Pack published to the data-packs release; manifest, artifact bytes, SQLite metadata/counts, and signed index verified 2027-01-01 (36,493 places, 222,410 inspections; datasetVersion 2026-12-27.1).

| Source | Official jurisdiction / URL | Scope | Access / provenance | Native model | Violations / history | Status | Verified | Limits, evidence, and next steps |
|---|---|---|---|---|---|---|---|---|
| sc-dhec | South Carolina DHEC — Food Grades ([official link](https://apps.dhec.sc.gov/Environment/FoodGrades/)) | Statewide | html; official source → harvest pipeline → verified pack artifact; Harvest pipeline harvest/sc | SCORE_100_HIGH | full / some-history | pack-built | 2026-10-13 | Points-based (A >87); full inspection report as PDF. 35,862 places harvested; the validated pack was subsequently published and byte-verified. Next step: Keep the published artifact byte- and signed-index-verified before downloads remain offered. |

## North Carolina (NC) — `us-nc`

**Primary tier:** Source verified (no ingestion yet) · **Result model:** SCORE_100_HIGH · **Pack:** none (none) · **Pack scope:** none — no integrated or downloadable restaurant-inspection data

Statewide web front-end over county inspections.

| Source | Official jurisdiction / URL | Scope | Access / provenance | Native model | Violations / history | Status | Verified | Limits, evidence, and next steps |
|---|---|---|---|---|---|---|---|---|
| nc-dhhs | North Carolina DHHS — Environmental Health Inspections ([official link](https://epi.ncdhhs.gov/inspections/search)) | Statewide (county-run inspections, statewide front-end) | html; official endpoint fetch-verified; no ingestion pipeline | SCORE_100_HIGH | full / latest-only | source-verified | 2026-10-13 | 100-pt scores with A/B/C grade cards; violations as written by the inspector. Harvest adapters exist (harvest/nc) but no pack yet. Next step: Build and validate an ingestion adapter, then publish and verify a pack before offering it. |

## Mississippi (MS) — `us-ms`

**Primary tier:** Pack downloadable (artifact verified) · **Result model:** LETTER_GRADE · **Pack:** published (downloadable-verified) · **Pack scope:** statewide — counts as statewide coverage; source-specific model/history limits remain documented below · **Pack host:** reachable (checked 2027-01-01) · **Artifact verified:** 2027-01-01

Pack published to the data-packs release; manifest, artifact bytes, SQLite metadata/counts, and signed index verified 2027-01-01 (16,444 places, 162,317 inspections; datasetVersion 2026-11-17.2).

| Source | Official jurisdiction / URL | Scope | Access / provenance | Native model | Violations / history | Status | Verified | Limits, evidence, and next steps |
|---|---|---|---|---|---|---|---|---|
| ms-msdh | Mississippi State Department of Health ([official link](https://msdh.ms.gov/page/43,0,231,203.html)) | Statewide | html; official source → harvest pipeline → verified pack artifact; Harvest pipeline harvest/ms | LETTER_GRADE | partial / full-history | pack-built | 2026-10-13 | Letter grades A/B/C only (no numeric score); full inspection history per facility (apps.msdh.ms.gov/food/FacilityRecord.aspx). Next step: Keep the published artifact byte- and signed-index-verified before downloads remain offered. |

## Virginia (VA) — `us-va`

**Primary tier:** Pack downloadable (artifact verified) · **Result model:** VIOLATIONS_ONLY · **Pack:** published (downloadable-verified) · **Pack scope:** statewide — counts as statewide coverage; source-specific model/history limits remain documented below · **Pack host:** reachable (checked 2027-01-01) · **Artifact verified:** 2027-01-01

Pack published to the data-packs release; manifest, artifact bytes, SQLite metadata/counts, and signed index verified 2027-01-01 (20,976 places, 35,192 inspections; datasetVersion 2026-11-17.1).

| Source | Official jurisdiction / URL | Scope | Access / provenance | Native model | Violations / history | Status | Verified | Limits, evidence, and next steps |
|---|---|---|---|---|---|---|---|---|
| va-vdh | Virginia Department of Health ([official link](https://inspections.myhealthdepartment.com/virginia/districts)) | Statewide (health districts) | html; official source → harvest pipeline → verified pack artifact; Harvest pipeline harvest/mhd | VIOLATIONS_ONLY | full / some-history | pack-built | 2026-10-13 | Violations with critical/non-critical flags and corrective actions; no score or grade of any kind. Next step: Keep the published artifact byte- and signed-index-verified before downloads remain offered. |

## Arkansas (AR) — `us-ar`

**Primary tier:** Source verified (no ingestion yet) · **Result model:** VIOLATIONS_ONLY · **Pack:** none (none) · **Pack scope:** none — no integrated or downloadable restaurant-inspection data

In/out-of-compliance model.

| Source | Official jurisdiction / URL | Scope | Access / provenance | Native model | Violations / history | Status | Verified | Limits, evidence, and next steps |
|---|---|---|---|---|---|---|---|---|
| ar-adh | Arkansas Department of Health ([official link](https://foodserviceprod.adh.arkansas.gov/Web/inspection/publicinspectionsearch.aspx)) | Statewide | html; official endpoint fetch-verified; no ingestion pipeline | VIOLATIONS_ONLY | full / some-history | source-verified | 2026-10-13 | In/out-of-compliance model with per-report observation detail. Next step: Build and validate an ingestion adapter, then publish and verify a pack before offering it. |

## Louisiana (LA) — `us-la`

**Primary tier:** Pack downloadable (artifact verified) · **Result model:** VIOLATIONS_ONLY · **Pack:** published (downloadable-verified) · **Pack scope:** statewide — counts as statewide coverage; source-specific model/history limits remain documented below · **Pack host:** reachable (checked 2027-01-01) · **Artifact verified:** 2027-01-01

Pack published to the data-packs release; manifest, artifact bytes, SQLite metadata/counts, and signed index verified 2027-01-01 (28,337 places, 224,682 inspections; datasetVersion 2026-11-17.1).

| Source | Official jurisdiction / URL | Scope | Access / provenance | Native model | Violations / history | Status | Verified | Limits, evidence, and next steps |
|---|---|---|---|---|---|---|---|---|
| la-ldh | Louisiana Department of Health (EatSafe) ([official link](https://eatsafe.la.gov/)) | Statewide | html; official source → harvest pipeline → verified pack artifact; Harvest pipeline harvest/dhd | VIOLATIONS_ONLY | full / some-history | pack-built | 2026-10-13 | Updated daily; violations (critical vs non-critical) + corrective actions; historically pelican-icon ratings rather than numbers. Next step: Keep the published artifact byte- and signed-index-verified before downloads remain offered. |

## Pennsylvania (PA) — `us-pa`

**Primary tier:** Pack downloadable (artifact verified) · **Result model:** PASS_FAIL · **Pack:** published (downloadable-verified) · **Pack scope:** partial — NOT statewide coverage · **Pack host:** reachable (checked 2027-01-01) · **Artifact verified:** 2027-01-01

Pack published to the data-packs release; manifest, artifact bytes, SQLite metadata/counts, and signed index verified 2027-01-01 (985 places, 3,000 inspections; datasetVersion 2026-11-17.1).

| Source | Official jurisdiction / URL | Scope | Access / provenance | Native model | Violations / history | Status | Verified | Limits, evidence, and next steps |
|---|---|---|---|---|---|---|---|---|
| pa-pda | Pennsylvania Department of Agriculture ([official link](https://www.pafoodsafety.pa.gov/Web/Inspection/PublicInspectionSearch.aspx)) | Statewide (excl. some city/county programs) | html; official source → harvest pipeline → verified pack artifact; Harvest pipeline harvest/sfi | PASS_FAIL | full / some-history | pack-built | 2026-10-13 | Violations + inspector comments in full report view. Restriction: Covers state-inspected facilities; Philadelphia and Allegheny County run their own programs. Next step: Keep the published artifact byte- and signed-index-verified before downloads remain offered. |

## New York (NY) — `us-ny`

**Primary tier:** Pack downloadable (artifact verified) · **Result model:** PENALTY_LOW · **Pack:** published (downloadable-verified) · **Pack scope:** partial — NOT statewide coverage · **Pack host:** reachable (checked 2027-01-01) · **Artifact verified:** 2027-01-01

Pack published to the data-packs release; manifest, artifact bytes, SQLite metadata/counts, and signed index verified 2027-01-01 (31,512 places, 92,807 inspections; datasetVersion 2026-11-17.1).

| Source | Official jurisdiction / URL | Scope | Access / provenance | Native model | Violations / history | Status | Verified | Limits, evidence, and next steps |
|---|---|---|---|---|---|---|---|---|
| ny-nyc-dohmh | NYC Department of Health & Mental Hygiene ([official link](https://data.cityofnewyork.us/Health/DOHMH-New-York-City-Restaurant-Inspection-Results/43nn-pn8j)) | New York City | api; official source → harvest pipeline → verified pack artifact; Harvest pipeline None | PENALTY_LOW | full / full-history | pack-built | 2026-10-25 | Socrata API (resource/43nn-pn8j.json): one row per violation citation; score = violation points (LOWER is better; A=0-13, B=14-27, C=28+), letter grade carried as result text. Pack BUILT locally 2026-10-25 (31,368 places / 92,713 inspections / 287,206 violations). Attribution: NYC DOHMH via NYC Open Data. Restriction: NYC only — the rest of New York State is fragmented by county. Next step: Keep the published artifact byte- and signed-index-verified before downloads remain offered. |
| ny-statewide | Rest of New York State (county health departments) ([official link](https://www.health.ny.gov/food_safety/)) | Statewide (not verified) | official-link-only; official link recorded; no data imported | UNKNOWN | unverified / unverified | official-link-only | — | No statewide public portal verified; county-level publication. Restriction: No reproducible automated access verified; official link only — NOT integrated restaurant data. Next step: Use the New York State health department's county directory to identify official inspection portals outside NYC; verify each portal's scope and reuse terms. |

## Illinois (IL) — `us-il`

**Primary tier:** Pack downloadable (artifact verified) · **Result model:** PASS_FAIL · **Pack:** published (downloadable-verified) · **Pack scope:** partial — NOT statewide coverage · **Pack host:** reachable (checked 2027-01-01) · **Artifact verified:** 2027-01-01

Pack published to the data-packs release; manifest, artifact bytes, SQLite metadata/counts, and signed index verified 2027-01-01 (14,704 places, 35,664 inspections; datasetVersion 2026-11-17.1).

| Source | Official jurisdiction / URL | Scope | Access / provenance | Native model | Violations / history | Status | Verified | Limits, evidence, and next steps |
|---|---|---|---|---|---|---|---|---|
| il-chicago | Chicago Department of Public Health ([official link](https://data.cityofchicago.org/Health-Human-Services/Food-Inspections/4ijn-s7e5)) | Chicago | api; official source → harvest pipeline → verified pack artifact; Harvest pipeline None | PASS_FAIL | full / some-history | pack-built | 2026-10-25 | Socrata (SODA) API; pass / pass-with-conditions / fail; violations field with codes and inspector comments. Pack BUILT locally 2026-10-25 over a 2-year window (14,823 places / 36,070 inspections). Attribution: City of Chicago Data Portal. Restriction: Chicago only; the rest of Illinois is fragmented. Next step: Keep the published artifact byte- and signed-index-verified before downloads remain offered. |
| il-statewide | Rest of Illinois (local health departments) ([official link](https://dph.illinois.gov/topics-services/food-safety.html)) | Statewide (not verified) | official-link-only; official link recorded; no data imported | UNKNOWN | unverified / unverified | official-link-only | — | No statewide results portal verified. Restriction: No reproducible automated access verified; official link only — NOT integrated restaurant data. Next step: Inventory local health departments outside Chicago, then verify each agency's inspection access, geographic scope, and reuse terms. |

## California (CA) — `us-ca`

**Primary tier:** Pack downloadable (artifact verified) · **Result model:** SCORE_100_HIGH · **Pack:** published (downloadable-verified) · **Pack scope:** partial — NOT statewide coverage · **Pack host:** reachable (checked 2027-01-01) · **Artifact verified:** 2027-01-01

Pack published to the data-packs release; manifest, artifact bytes, SQLite metadata/counts, and signed index verified 2027-01-01 (6,253 places, 26,663 inspections; datasetVersion 2026-12-27.1).

| Source | Official jurisdiction / URL | Scope | Access / provenance | Native model | Violations / history | Status | Verified | Limits, evidence, and next steps |
|---|---|---|---|---|---|---|---|---|
| ca-lacounty | Los Angeles County Department of Public Health ([official link](https://data.lacounty.gov/Health/LOS-ANGELES-COUNTY-RESTAURANT-AND-MARKET-INSPECTIO/6ni6-h5kp)) | Los Angeles County (excl. Pasadena/Long Beach/Vernon) | api; official endpoint fetch-verified; no ingestion pipeline | SCORE_100_HIGH | full / full-history | source-verified | 2026-10-13 | Inspections + separate violations dataset (8jyd-4pv9); numeric score + letter grade. Restriction: Excludes Pasadena, Long Beach and Vernon (own health departments). Next step: Build and validate an ingestion adapter, then publish and verify a pack before offering it. |
| ca-sf | San Francisco Department of Public Health ([official link](https://data.sfgov.org/resource/pyih-qa8i.json)) | San Francisco | api; official source → harvest pipeline → verified pack artifact; Harvest pipeline harvest/socrata_cities (sf) | SCORE_100_HIGH | full / some-history | pack-built | 2026-10-13 | Numeric 0-100 score plus dedicated violations dataset (f29f-c3np). Pack BUILT locally 2026-11-16 (6,253 places / 890 inspections — full dataset, one inspection row per violation-bearing inspection). Next step: Keep the published artifact byte- and signed-index-verified before downloads remain offered. |
| ca-statewide | California Department of Public Health (Retail Food Program) ([official link](https://www.cdph.ca.gov/Programs/CEH/DFDCS/Pages/RetailFoodProgram.aspx)) | Statewide (not verified) | official-link-only; official link recorded; no data imported | UNKNOWN | unverified / unverified | official-link-only | — | CalCode makes 60+ county EHDs the publishers; no statewide portal, bulk download, or API (AFDO index lists counties only; CDPH page fetch-blocked on 2026-10-22). Restriction: No reproducible automated access verified; official link only — NOT integrated restaurant data. Next step: Use CDPH's county environmental-health contacts to locate county food inspection portals; verify results fields and reuse terms county by county. |

## Massachusetts (MA) — `us-ma`

**Primary tier:** Pack downloadable (artifact verified) · **Result model:** PASS_FAIL · **Pack:** published (downloadable-verified) · **Pack scope:** partial — NOT statewide coverage · **Pack host:** reachable (checked 2027-01-01) · **Artifact verified:** 2027-01-01

Pack published to the data-packs release; manifest, artifact bytes, SQLite metadata/counts, and signed index verified 2027-01-01 (11,409 places, 219,919 inspections; datasetVersion 2026-11-18.1).

| Source | Official jurisdiction / URL | Scope | Access / provenance | Native model | Violations / history | Status | Verified | Limits, evidence, and next steps |
|---|---|---|---|---|---|---|---|---|
| ma-boston | City of Boston Inspectional Services ([official link](https://data.boston.gov/dataset/food-establishment-inspections)) | Boston | bulk-csv; official source → harvest pipeline → verified pack artifact; Harvest pipeline harvest/opendata | PASS_FAIL | full / full-history | pack-built | 2026-10-22 | Analyze Boston CKAN, daily refresh, per-violation rows with inspector comments (fetched 200 with data 2026-10-22). Next step: Keep the published artifact byte- and signed-index-verified before downloads remain offered. |
| ma-dph | Massachusetts DPH Food Protection Program ([official link](https://dphanalytics.hhs.mass.gov/ibmcognos/bi/?pathRef=MEPHTN/inspections/food-protection/food-protection-list)) | State-inspected facilities | html; no data imported; integration blocked | UNKNOWN | unverified / unverified | blocked | 2026-10-22 | ~350 municipal health boards are the real publishers. — BLOCKER: Cognos JS report serves an empty body to non-browser fetches; municipal boards inpublish independently. Next step: Ask Massachusetts DPH for a statewide inspection export and reuse terms; otherwise verify municipal board feeds outside Boston one at a time. |

## Washington (WA) — `us-wa`

**Primary tier:** Pack downloadable (artifact verified) · **Result model:** PENALTY_LOW · **Pack:** published (downloadable-verified) · **Pack scope:** partial — NOT statewide coverage · **Pack host:** reachable (checked 2027-01-01) · **Artifact verified:** 2027-01-01

Pack published to the data-packs release; manifest, artifact bytes, SQLite metadata/counts, and signed index verified 2027-01-01 (12,250 places, 33,454 inspections; datasetVersion 2026-11-17.1).

| Source | Official jurisdiction / URL | Scope | Access / provenance | Native model | Violations / history | Status | Verified | Limits, evidence, and next steps |
|---|---|---|---|---|---|---|---|---|
| wa-kingcounty | Public Health — Seattle & King County ([official link](https://data.kingcounty.gov/Health-Wellness/Food-Establishment-Inspection-Data/r878-4sxa)) | King County (incl. Seattle) | api; official source → harvest pipeline → verified pack artifact; Harvest pipeline None | PENALTY_LOW | full / some-history | pack-built | 2026-10-25 | Socrata r878-4sxa (old gkhn-e8mn now requires login): one row per violation, red (critical)/blue points; score = inspection points (LOWER is better); result + Excellent/Good/Okay/Needs to Improve rating as result text. No coordinates published. Pack BUILT locally 2026-10-25 (12,167 places / 32,971 inspections, 2-year window). Restriction: King County only; other counties publish separately. Next step: Keep the published artifact byte- and signed-index-verified before downloads remain offered. |
| wa-statewide | Washington State DOH + county health departments ([official link](https://doh.wa.gov/you-and-your-family/food-safety)) | Statewide (not verified) | official-link-only; official link recorded; no data imported | UNKNOWN | unverified / unverified | official-link-only | — | No statewide results portal verified. Restriction: No reproducible automated access verified; official link only — NOT integrated restaurant data. Next step: Use Washington DOH's county program contacts to locate portals outside King County, then verify each portal's data fields and reuse terms. |

## Oregon (OR) — `us-or`

**Primary tier:** Source verified (no ingestion yet) · **Result model:** SCORE_100_HIGH · **Pack:** none (none) · **Pack scope:** none — no integrated or downloadable restaurant-inspection data

Statewide, scored, full history — top integration candidate; MHD adapter staged but disabled pending district-GUID discovery.

| Source | Official jurisdiction / URL | Scope | Access / provenance | Native model | Violations / history | Status | Verified | Limits, evidence, and next steps |
|---|---|---|---|---|---|---|---|---|
| or-oha | Oregon Health Authority (statewide, county-run inspections) ([official link](https://inspections.myhealthdepartment.com/oregon)) | Statewide | html; official endpoint fetch-verified; no ingestion pipeline; HealthSpace/MyHealthDepartment statewide search (fetched 200 OK) | SCORE_100_HIGH | full / full-history | source-verified | 2026-10-22 | Restaurant 100-pt scale: priority items deduct 5, priority-foundation 3; < 70 fails. One of the cleanest candidate integrations in the country. Generic MHD adapter (harvest/mhd) configured but DISABLED — the statewide path answers [] so a county/district GUID map must be discovered before ingestion (states.py enabled=False). Next step: Build and validate an ingestion adapter, then publish and verify a pack before offering it. |

## Wisconsin (WI) — `us-wi`

**Primary tier:** Pack downloadable (artifact verified) · **Result model:** PASS_FAIL · **Pack:** published (downloadable-verified) · **Pack scope:** bounded proof/sample — NOT statewide or full-source coverage · **Pack host:** reachable (checked 2027-01-01) · **Artifact verified:** 2027-01-01

Pack published to the data-packs release; manifest, artifact bytes, SQLite metadata/counts, and signed index verified 2027-01-01 (196 places, 202 inspections; datasetVersion 2026-11-16.1).

| Source | Official jurisdiction / URL | Scope | Access / provenance | Native model | Violations / history | Status | Verified | Limits, evidence, and next steps |
|---|---|---|---|---|---|---|---|---|
| wi-datcp | Wisconsin DATCP (state-inspected facilities) ([official link](https://inspections.myhealthdepartment.com/wisconsin-datcp)) | Statewide (state-inspected) | html; official source → harvest pipeline → verified pack artifact; Harvest pipeline harvest/mhd | PASS_FAIL | full / some-history | pack-built | 2026-10-22 | DATCP publishes directly (fetched 200 OK); ~130 agency-managed local health departments publish separately in HealthSpace. Generic MHD adapter (harvest/mhd) validated end-to-end 2026-11-16 — bounded proof pack: 196 places / 202 inspections / 495 violations, 0 unverified; full-history harvest pending. Restriction: State-inspected jurisdictions only; agency-delegated ones are a second source. Next step: Keep the published artifact byte- and signed-index-verified before downloads remain offered. |

## Oklahoma (OK) — `us-ok`

**Primary tier:** Source verified (no ingestion yet) · **Result model:** VIOLATIONS_ONLY · **Pack:** none (none) · **Pack scope:** none — no integrated or downloadable restaurant-inspection data

Statewide form-based search on a legacy ASP.NET site.

| Source | Official jurisdiction / URL | Scope | Access / provenance | Native model | Violations / history | Status | Verified | Limits, evidence, and next steps |
|---|---|---|---|---|---|---|---|---|
| ok-phin | Oklahoma State Department of Health — Consumer Protection ([official link](https://www.phin.state.ok.us/inspections/)) | Statewide (77 counties) | html; official endpoint fetch-verified; no ingestion pipeline | VIOLATIONS_ONLY | unverified / unverified | source-verified | 2026-10-22 | Legacy ASP.NET form (fetched 200 OK), county+name search; report records are form-post downloads. Tulsa and OKC-County also publish their own. Next step: Build and validate an ingestion adapter, then publish and verify a pack before offering it. |

## Vermont (VT) — `us-vt`

**Primary tier:** Pack downloadable (artifact verified) · **Result model:** SCORE_100_HIGH · **Pack:** published (downloadable-verified) · **Pack scope:** bounded proof/sample — NOT statewide or full-source coverage · **Pack host:** reachable (checked 2027-01-01) · **Artifact verified:** 2027-01-01

Pack published to the data-packs release; manifest, artifact bytes, SQLite metadata/counts, and signed index verified 2027-01-01 (20 places, 112 inspections; datasetVersion 2026-11-16.1).

| Source | Official jurisdiction / URL | Scope | Access / provenance | Native model | Violations / history | Status | Verified | Limits, evidence, and next steps |
|---|---|---|---|---|---|---|---|---|
| vt-vdh | Vermont Department of Health — Food & Lodging Program ([official link](https://vtdoh.safefoodinspection.com/Inspection/PublicInspectionSearch.aspx)) | Statewide | html; official endpoint fetch-verified; no ingestion pipeline | SCORE_100_HIGH | full / full-history | source-verified | 2026-10-22 | 'Food Safety 5.5' platform; numeric inspection score (44-item checklist) + critical flags since May 2016. ASP.NET POST needed. SFI adapter (harvest/sfi) validated end-to-end 2026-11-16 — bounded proof pack: 20 places / 112 inspections / 231 violations incl. report-PDF extraction; full-history harvest pending. Next step: Build and validate an ingestion adapter, then publish and verify a pack before offering it. |

## South Dakota (SD) — `us-sd`

**Primary tier:** Pack downloadable (artifact verified) · **Result model:** PASS_FAIL · **Pack:** published (downloadable-verified) · **Pack scope:** partial — NOT statewide coverage · **Pack host:** reachable (checked 2027-01-01) · **Artifact verified:** 2027-01-01

Pack published to the data-packs release; manifest, artifact bytes, SQLite metadata/counts, and signed index verified 2027-01-01 (985 places, 3,028 inspections; datasetVersion 2026-11-17.1).

| Source | Official jurisdiction / URL | Scope | Access / provenance | Native model | Violations / history | Status | Verified | Limits, evidence, and next steps |
|---|---|---|---|---|---|---|---|---|
| sd-doh | South Dakota Department of Health ([official link](https://sddoh.safefoodinspection.com/Inspection/PublicInspectionSearch.aspx)) | Statewide (excl. Sioux Falls) | html; official source → harvest pipeline → verified pack artifact; Harvest pipeline harvest/sfi | PASS_FAIL | full / some-history | pack-built | 2026-10-22 | 'Food Safety 5.5' platform (fetched 200 OK); each inspection is a report/PDF; Sioux Falls inspects separately. Next step: Keep the published artifact byte- and signed-index-verified before downloads remain offered. |

## Wyoming (WY) — `us-wy`

**Primary tier:** Pack built/declared — NOT verified downloadable · **Result model:** PASS_FAIL · **Pack:** built (staged-local) · **Pack scope:** partial — NOT statewide coverage · **Pack host:** not-published

Partial local routine-inspection pack; geocodes unresolved and not downloadable.

| Source | Official jurisdiction / URL | Scope | Access / provenance | Native model | Violations / history | Status | Verified | Limits, evidence, and next steps |
|---|---|---|---|---|---|---|---|---|
| wy-wda | Wyoming Department of Agriculture — Consumer Health Services ([official link](https://wda.safefoodinspection.com/Inspection/PublicInspectionSearch.aspx)) | WDA-administered areas; excludes local health departments in Laramie, Natrona, Sublette, Sweetwater and Teton Counties, and the City of Laramie | html; official endpoint fetch-verified; no ingestion pipeline | PASS_FAIL | full / some-history | source-verified | 2026-10-22 | 'Food Safety 5.5' public portal; source-native In/Out values and violation explanations are preserved. Local data pack is staged only and is not downloadable. Restriction: Routine inspections only; follow-up and other inspection types are not included. No redistribution terms verified; address-level geocodes are unresolved. — BLOCKER: Automated search returned no parseable results on 2026-12-16; refresh remains paused. Next step: Confirm reuse rights and accurate address-level locations for WDA routine inspections, then resume harvesting only after parser and location checks pass. |

## Rhode Island (RI) — `us-ri`

**Primary tier:** Pack downloadable (artifact verified) · **Result model:** VIOLATIONS_ONLY · **Pack:** published (downloadable-verified) · **Pack scope:** bounded proof/sample — NOT statewide or full-source coverage · **Pack host:** reachable (checked 2027-01-01) · **Artifact verified:** 2027-01-01

Pack published to the data-packs release; manifest, artifact bytes, SQLite metadata/counts, and signed index verified 2027-01-01 (6,922 places, 18,698 inspections; datasetVersion 2026-12-27.1).

| Source | Official jurisdiction / URL | Scope | Access / provenance | Native model | Violations / history | Status | Verified | Limits, evidence, and next steps |
|---|---|---|---|---|---|---|---|---|
| ri-ridoh | Rhode Island Department of Health — Center for Food Protection ([official link](https://ri.healthinspections.us/ri/)) | Statewide | html; official endpoint fetch-verified; no ingestion pipeline | VIOLATIONS_ONLY | full / some-history | source-verified | 2026-10-22 | Official portal (linked from health.ri.gov/food-safety, fetched 200); Tyler-hosted JS/postback app — parsing needs the postback, not plain links. DHD adapter (harvest/dhd) validated end-to-end 2026-11-16 — bounded proof: 20 facilities / 51 inspections / 188 violations via paged search + inspectionsData API; full statewide fetch pending (~2k pages). Next step: Build and validate an ingestion adapter, then publish and verify a pack before offering it. |

## New Jersey (NJ) — `us-nj`

**Primary tier:** Source verified (no ingestion yet) · **Result model:** DISPOSITION · **Pack:** none (none) · **Pack scope:** none — no integrated or downloadable restaurant-inspection data

Fragmented into local agencies; dispositions are the common currency.

| Source | Official jurisdiction / URL | Scope | Access / provenance | Native model | Violations / history | Status | Verified | Limits, evidence, and next steps |
|---|---|---|---|---|---|---|---|---|
| nj-burlington | Burlington County Health Department (HDGov pattern) ([official link](https://bcnj.co.burlington.nj.us/Views/HealthInspections/)) | Burlington County | html; official endpoint fetch-verified; no ingestion pipeline | DISPOSITION | partial / some-history | source-verified | 2026-10-22 | Satisfactory / Conditionally Satisfactory / Unsatisfactory dispositions; XLSX export; the HDGov 'Views/HealthInspections' app recurs across NJ counties (Camden, Cape May, Gloucester, Ocean). Next step: Build and validate an ingestion adapter, then publish and verify a pack before offering it. |
| nj-statewide | New Jersey Department of Health (local agencies) ([official link](https://www.nj.gov/health/ceohs/food-safety-defense/)) | Statewide (not verified) | official-link-only; official link recorded; no data imported | UNKNOWN | unverified / unverified | official-link-only | — | ~110 delegated local agencies publish in their own formats; no statewide public database. Restriction: No reproducible automated access verified; official link only — NOT integrated restaurant data. Next step: Use New Jersey DOH's local-agency directory to identify public inspection searches, then confirm each agency's scope and reuse terms. |

## Nevada (NV) — `us-nv`

**Primary tier:** Pack downloadable (artifact verified) · **Result model:** PENALTY_LOW · **Pack:** published (downloadable-verified) · **Pack scope:** partial — NOT statewide coverage · **Pack host:** reachable (checked 2027-01-01) · **Artifact verified:** 2027-01-01

Pack published to the data-packs release; manifest, artifact bytes, SQLite metadata/counts, and signed index verified 2027-01-01 (19,755 places, 234,181 inspections; datasetVersion 2026-11-16.3).

| Source | Official jurisdiction / URL | Scope | Access / provenance | Native model | Violations / history | Status | Verified | Limits, evidence, and next steps |
|---|---|---|---|---|---|---|---|---|
| nv-snhd | Southern Nevada Health District (Clark County / Las Vegas) ([official link](https://www.southernnevadahealthdistrict.org/permits-and-regulations/restaurant-inspections/restaurant-inspection-search/)) | Southern Nevada | bulk-csv; official source → harvest pipeline → verified pack artifact; Harvest pipeline harvest/snhd (snhd_harvest) | PENALTY_LOW | full / full-history | pack-built | 2026-10-22 | Nightly developer CSV download (restaurants.zip + SQL schema; both pages fetched 200) — ~5-day posting lag. Pack BUILT locally 2026-11-16 (19,755 active-permit places / 238,876 inspections / 425,909 violations, 96.8% geocoded): A/B/C-grade text carried natively with demerit points as the score (lower is better; closures land ~44+). Lat/lng columns are swapped at source — adapter un-swaps; legacy stanford-file violations resolve via query_insp_violations codebook; closed (record_status 02/04/05) permits and their ~95k inspections excluded by convention. Restriction: Southern Nevada only; Washoe County (Reno) and rural DPBH counties are separate. Next step: Keep the published artifact byte- and signed-index-verified before downloads remain offered. |

## Texas (TX) — `us-tx`

**Primary tier:** Pack downloadable (artifact verified) · **Result model:** SCORE_100_HIGH · **Pack:** published (downloadable-verified) · **Pack scope:** partial — NOT statewide coverage · **Pack host:** reachable (checked 2027-01-01) · **Artifact verified:** 2027-01-01

Pack published to the data-packs release; manifest, artifact bytes, SQLite metadata/counts, and signed index verified 2027-01-01 (6,432 places, 19,991 inspections; datasetVersion 2026-12-27.1).

| Source | Official jurisdiction / URL | Scope | Access / provenance | Native model | Violations / history | Status | Verified | Limits, evidence, and next steps |
|---|---|---|---|---|---|---|---|---|
| tx-austin | Austin Public Health ([official link](https://data.austintexas.gov/resource/ecmv-9xxi.json)) | Austin | api; official source → harvest pipeline → verified pack artifact; Harvest pipeline harvest/socrata_cities (austin) | SCORE_100_HIGH | partial / full-history | pack-built | 2026-10-22 | Socrata API (fetched 200 JSON): numeric 0-100 with color bands. Pack BUILT locally 2026-11-16 (6,448 places — full dataset). Next step: Keep the published artifact byte- and signed-index-verified before downloads remain offered. |
| tx-dshs | Texas DSHS Retail Food Safety Unit ([official link](https://www.dshs.texas.gov/retail-food-establishments)) | Where no local program exists | official-link-only; official link recorded; no data imported | UNKNOWN | unverified / unverified | official-link-only | 2026-10-22 | DSHS (fetched 200) publishes no public results search — only an ArcGIS jurisdiction map and open-records requests. Restriction: DSHS inspects only where no local program exists; Houston/Dallas/San Antonio/El Paso publish their own (Dallas/SOCRATA unverified-cited). Next step: Request the DSHS public-records contact for state-inspected food results and reuse terms; keep coverage limited to verified local sources meanwhile. |

## Utah (UT) — `us-ut`

**Primary tier:** Source verified (no ingestion yet) · **Result model:** VIOLATIONS_ONLY · **Pack:** none (none) · **Pack scope:** none — no integrated or downloadable restaurant-inspection data

13 local districts; Salt Lake County portal verified.

| Source | Official jurisdiction / URL | Scope | Access / provenance | Native model | Violations / history | Status | Verified | Limits, evidence, and next steps |
|---|---|---|---|---|---|---|---|---|
| ut-slco | Salt Lake County Health Department ([official link](https://public.cdpehs.com/UTEnvPbl/VW_EST_PUBLIC/ShowVW_EST_PUBLICTablePage.aspx)) | Salt Lake County | html; official endpoint fetch-verified; no ingestion pipeline | VIOLATIONS_ONLY | full / some-history | source-verified | 2026-10-22 | Live ASP.NET search incl. closures (fetched 200 OK). Next step: Build and validate an ingestion adapter, then publish and verify a pack before offering it. |
| ut-statewide | Utah's 13 local health districts ([official link](https://coronavirus-response.health.utah.gov/)) | Statewide (not verified) | official-link-only; official link recorded; no data imported | UNKNOWN | unverified / unverified | official-link-only | — | No statewide public search; Utah, Davis, Weber, Cache counties are separate integrations. Restriction: No reproducible automated access verified; official link only — NOT integrated restaurant data. Next step: Contact Utah's 13 local health districts for inspection exports, starting with Salt Lake County, and verify scope and reuse terms for each. |

## Michigan (MI) — `us-mi`

**Primary tier:** Pack downloadable (artifact verified) · **Result model:** VIOLATIONS_ONLY · **Pack:** published (downloadable-verified) · **Pack scope:** partial — NOT statewide coverage · **Pack host:** reachable (checked 2027-01-01) · **Artifact verified:** 2027-01-01

Pack published to the data-packs release; manifest, artifact bytes, SQLite metadata/counts, and signed index verified 2027-01-01 (8,017 places, 16,507 inspections; datasetVersion 2026-11-18.1).

| Source | Official jurisdiction / URL | Scope | Access / provenance | Native model | Violations / history | Status | Verified | Limits, evidence, and next steps |
|---|---|---|---|---|---|---|---|---|
| mi-mdard | Michigan Dept. of Agriculture & Rural Development — MiSafe ([official link](https://www2.mda.state.mi.us/MiSafe/Default)) | Grocery/processor facilities ONLY (NOT restaurants) | html; no data imported; integration blocked | UNKNOWN | full / full-history | blocked | 2026-10-22 | Do not count MiSafe as restaurant data; Kent County et al. are the real restaurant publishers. — BLOCKER: MiSafe (fetched 200 OK) explicitly EXCLUDES restaurants — those are inspected by ~45 local health agencies with their own portals. Next step: Confirm MiSafe's non-restaurant scope with MDARD, then locate official local health department restaurant portals outside Detroit and verify their reuse terms. |
| mi-detroit | Detroit Health Department — Environmental Health Services ([official link](https://data.detroitmi.gov/pages/restaurant-inspections)) | City of Detroit | api; official source → harvest pipeline → verified pack artifact; Harvest pipeline harvest/opendata | SCORE_100_HIGH | full / full-history | pack-built | 2026-11-18 | ArcGIS food_service_establishment_inspections (establishments, inspections, violations layers); 8,015 establishments fetched 2026-11-18. Next step: Keep the published artifact byte- and signed-index-verified before downloads remain offered. |

## Maryland (MD) — `us-md`

**Primary tier:** Pack downloadable (artifact verified) · **Result model:** VIOLATIONS_ONLY · **Pack:** published (downloadable-verified) · **Pack scope:** partial — NOT statewide coverage · **Pack host:** reachable (checked 2027-01-01) · **Artifact verified:** 2027-01-01

Pack published to the data-packs release; manifest, artifact bytes, SQLite metadata/counts, and signed index verified 2027-01-01 (4,160 places, 11,823 inspections; datasetVersion 2026-12-27.1).

| Source | Official jurisdiction / URL | Scope | Access / provenance | Native model | Violations / history | Status | Verified | Limits, evidence, and next steps |
|---|---|---|---|---|---|---|---|---|
| md-montgomery | Montgomery County ([official link](https://data.montgomerycountymd.gov/resource/5pue-gfbe.json)) | Montgomery County | api; official source → harvest pipeline → verified pack artifact; Harvest pipeline harvest/socrata_cities (montgomery) | VIOLATIONS_ONLY | partial / some-history | pack-built | 2026-10-22 | Socrata (fetched 200 with data): per-item In/Out of Compliance rows. Pack BUILT locally 2026-11-16 (4,160 places / 6,708 violations — full dataset). Data caveat: ~32 place names carry a literal U+FFFD where the county's own import mangled 'é' ('CAF�') — source-side corruption in older rows, unrecoverable (the 'organization' field is the legal entity, not the trade name); shipped verbatim. Next step: Keep the published artifact byte- and signed-index-verified before downloads remain offered. |
| md-statewide | Maryland DHMH Office of Food Protection (24 LHDs) ([official link](https://health.maryland.gov/phpa/pages/ofp.aspx)) | Statewide (not verified) | official-link-only; official link recorded; no data imported | UNKNOWN | unverified / unverified | official-link-only | — | Statewide search vsi.maryland.gov was unreachable on 2026-10-22 (3 attempts); many counties publish by records request. Restriction: No reproducible automated access verified; official link only — NOT integrated restaurant data. Next step: Ask Maryland's Office of Food Protection for a statewide data export and reuse terms; otherwise verify local feeds outside Montgomery County. |

## Missouri (MO) — `us-mo`

**Primary tier:** Source verified (no ingestion yet) · **Result model:** DISPOSITION · **Pack:** none (none) · **Pack scope:** none — no integrated or downloadable restaurant-inspection data

City-level sources (St. Louis verified); state publishes nothing centrally.

| Source | Official jurisdiction / URL | Scope | Access / provenance | Native model | Violations / history | Status | Verified | Limits, evidence, and next steps |
|---|---|---|---|---|---|---|---|---|
| mo-stl | City of St. Louis Department of Health ([official link](https://www.stlouis-mo.gov/government/departments/health/environmental-health/food-control/restaurant-ratings-search.cfm)) | City of St. Louis | html; official endpoint fetch-verified; no ingestion pipeline | DISPOSITION | partial / some-history | source-verified | 2026-10-22 | Lookup runs on HealthSpace (fetched 200). Kansas City (Socrata, dataset unconfirmed), Springfield-Greene, Joplin also publish. Next step: Build and validate an ingestion adapter, then publish and verify a pack before offering it. |
| mo-statewide | Missouri DHSS ([official link](https://health.mo.gov/)) | Statewide (not verified) | official-link-only; official link recorded; no data imported | UNKNOWN | unverified / unverified | official-link-only | — | No statewide public restaurant-inspection portal. Restriction: No reproducible automated access verified; official link only — NOT integrated restaurant data. Next step: Ask Missouri DHSS for a public inspection search or export and reuse terms; if none exists, verify city and county portals individually. |

## Minnesota (MN) — `us-mn`

**Primary tier:** Pack downloadable (artifact verified) · **Result model:** SCORE_100_HIGH · **Pack:** published (downloadable-verified) · **Pack scope:** partial — NOT statewide coverage · **Pack host:** reachable (checked 2027-01-01) · **Artifact verified:** 2027-01-01

Pack published to the data-packs release; manifest, artifact bytes, SQLite metadata/counts, and signed index verified 2027-01-01 (2,955 places, 10,650 inspections; datasetVersion 2027-01-01.1).

| Source | Official jurisdiction / URL | Scope | Access / provenance | Native model | Violations / history | Status | Verified | Limits, evidence, and next steps |
|---|---|---|---|---|---|---|---|---|
| mn-minneapolis | City of Minneapolis Health Department — Environmental Health ([official link](https://services.arcgis.com/afSMGVsC7QlRK1kZ/arcgis/rest/services/Food_Inspections/FeatureServer)) | Minneapolis | api; official source → harvest pipeline → verified pack artifact; Harvest pipeline harvest/opendata (minneapolis) | SCORE_100_HIGH | full / some-history | pack-built | 2026-12-31 | City-owned ArcGIS Food_Inspections service (item owner City_of_Minneapolis, weekly official refresh, CC0 1.0 public-domain dedication). Native inspection score/result text, violation priority and inspector comments are preserved; coordinates come only from the source latitude/longitude fields. Pack built with 2,955 places and 10,650 inspections. Restriction: Minneapolis only; the Minnesota Department of Health does not publish a statewide online inspection portal. Next step: Keep the published artifact byte- and signed-index-verified before downloads remain offered. |
| mn-mdh | Minnesota Department of Health (FPLS) ([official link](https://www.health.state.mn.us/communities/environment/food/index.html)) | Statewide-program page only | official-link-only; official link recorded; no data imported | UNKNOWN | none / unverified | official-link-only | 2026-10-22 | Page fetched 200 but confirms: no online inspection portal; reports by request. Delegated local agencies outside Minneapolis publish their own portals. Restriction: No reproducible automated access verified; official link only — NOT integrated restaurant data. Next step: Identify delegated local health agencies outside Minneapolis, then verify their public inspection fields and redistribution terms before adding data. |

## Montana (MT) — `us-mt`

**Primary tier:** Pack downloadable (artifact verified) · **Result model:** VIOLATIONS_ONLY · **Pack:** published (downloadable-verified) · **Pack scope:** partial — NOT statewide coverage · **Pack host:** reachable (checked 2027-01-01) · **Artifact verified:** 2027-01-01

Pack published to the data-packs release; manifest, artifact bytes, SQLite metadata/counts, and signed index verified 2027-01-01 (278 places, 280 inspections; datasetVersion 2026-11-17.1).

| Source | Official jurisdiction / URL | Scope | Access / provenance | Native model | Violations / history | Status | Verified | Limits, evidence, and next steps |
|---|---|---|---|---|---|---|---|---|
| mt-dphhs | Montana DPHHS Environmental Health & Food Safety ([official link](https://dphhs.mt.gov/publichealth/ehfs/)) | ~30 counties | html; official source → harvest pipeline → verified pack artifact; Harvest pipeline harvest/mhd | VIOLATIONS_ONLY | partial / some-history | pack-built | 2026-10-22 | DPHHS page (fetched 200) links the state-endorsed myhealthdepartment.com/montana dashboard; ~26 other counties run their own. Next step: Keep the published artifact byte- and signed-index-verified before downloads remain offered. |

## Nebraska (NE) — `us-ne`

**Primary tier:** Official-link-only / blocked · **Result model:** VIOLATIONS_ONLY · **Pack:** none (none) · **Pack scope:** none — no integrated or downloadable restaurant-inspection data

JS-only state app; can't be confirmed without a browser session.

| Source | Official jurisdiction / URL | Scope | Access / provenance | Native model | Violations / history | Status | Verified | Limits, evidence, and next steps |
|---|---|---|---|---|---|---|---|---|
| ne-nda | Nebraska Department of Agriculture ([official link](https://ecmp.nebraska.gov/agr-fspav/index.html)) | Statewide | html; no data imported; integration blocked | UNKNOWN | unverified / unverified | blocked | 2026-10-22 | Lincoln-Lancaster and Douglas/Omaha (biggest populations) publish separately. — BLOCKER: Portal fetched 200 but renders a JS-only search app; result model and history could not be confirmed by plain HTTP GET. Next step: Inspect the state portal's JavaScript search to confirm its endpoint, result fields, and geographic scope; ask NDA to confirm reuse terms before harvesting. |

## New Hampshire (NH) — `us-nh`

**Primary tier:** Official-link-only / blocked · **Result model:** VIOLATIONS_ONLY · **Pack:** none (none) · **Pack scope:** none — no integrated or downloadable restaurant-inspection data

No public online database; records by email request.

| Source | Official jurisdiction / URL | Scope | Access / provenance | Native model | Violations / history | Status | Verified | Limits, evidence, and next steps |
|---|---|---|---|---|---|---|---|---|
| nh-dhhs | NH DHHS Food Protection Section ([official link](https://www.dhhs.nh.gov/programs-services/environmental-health-and-you/food-protection/learn-about-food-inspections-view)) | Statewide | official-link-only; no data imported; integration blocked | UNKNOWN | none / latest-only | blocked | 2026-10-22 | Do not present NH as covered; official email-request path only. — BLOCKER: DHHS page 403s automated fetches and confirms there is NO online inspection database — records by email request; a few cities (Keene) publish their own lookups. Next step: Ask NH DHHS Food Protection for a public inspection export, its result model, coverage, and reuse terms; do not infer coverage from the program page. |

## New Mexico (NM) — `us-nm`

**Primary tier:** Official-link-only / blocked · **Result model:** VIOLATIONS_ONLY · **Pack:** none (none) · **Pack scope:** none — no integrated or downloadable restaurant-inspection data

Records-on-request at state level; city of Albuquerque has a lookup.

| Source | Official jurisdiction / URL | Scope | Access / provenance | Native model | Violations / history | Status | Verified | Limits, evidence, and next steps |
|---|---|---|---|---|---|---|---|---|
| nm-nmed | New Mexico Environment Department — Food Program ([official link](https://env.nm.gov/food-program/)) | Statewide (not verified) | official-link-only; official link recorded; no data imported | UNKNOWN | unverified / unverified | official-link-only | — | NMED states inspection records are public but publishes no searchable portal (AFDO-cited; not fetched this session) — records custodian path; Albuquerque has its own lookup. Restriction: No reproducible automated access verified; official link only — NOT integrated restaurant data. Next step: Ask NMED's Food Program records custodian for an inspection export and reuse permission; verify Albuquerque's official lookup separately. |

## North Dakota (ND) — `us-nd`

**Primary tier:** Pack built/declared — NOT verified downloadable · **Result model:** VIOLATIONS_ONLY · **Pack:** built (staged-local) · **Pack scope:** partial — NOT statewide coverage · **Pack host:** not-published

Partial local violations-only pack for the state program and five portal-listed local units; geocodes unresolved and not downloadable.

| Source | Official jurisdiction / URL | Scope | Access / provenance | Native model | Violations / history | Status | Verified | Limits, evidence, and next steps |
|---|---|---|---|---|---|---|---|---|
| nd-doh | North Dakota Health & Human Services — Food and Lodging ([official link](https://fims.doh.nd.gov/Web/Inspection/PublicInspectionSearch.aspx)) | State program + five local health units exposed by the portal | html; official endpoint fetch-verified; no ingestion pipeline | VIOLATIONS_ONLY | full / some-history | source-verified | 2026-11-17 | Real inspection pages were fetched and normalized into a local staged pack. No numeric score is published; violation narratives are preserved. The pack is not downloadable. Restriction: The portal says only the two most recent inspection reports are available online and lists five local units; other jurisdictions are absent. No redistribution terms verified; address-level geocodes are unresolved. — BLOCKER: Automated search returned no parseable results on 2026-12-16; refresh remains paused. Next step: Confirm redistribution permission and address-level locations for the state program and five listed local units before restarting the paused harvest. |

## West Virginia (WV) — `us-wv`

**Primary tier:** Official-link-only / blocked · **Result model:** VIOLATIONS_ONLY · **Pack:** none (none) · **Pack scope:** none — no integrated or downloadable restaurant-inspection data

~50 separate county publishers; no statewide portal.

| Source | Official jurisdiction / URL | Scope | Access / provenance | Native model | Violations / history | Status | Verified | Limits, evidence, and next steps |
|---|---|---|---|---|---|---|---|---|
| wv-oehs | WV Bureau for Public Health — Office of Environmental Health Services ([official link](https://oehs.wvdhhr.org/phs/food-safety/)) | Statewide (not verified) | official-link-only; official link recorded; no data imported | UNKNOWN | unverified / unverified | official-link-only | — | No consolidated portal; ~50 county/subcounty departments publish in their own formats (AFDO lists no state entry) — highest integration burden in the batch. Restriction: No reproducible automated access verified; official link only — NOT integrated restaurant data. Next step: Use the state environmental-health office to identify county inspection portals, starting with the largest counties, and verify each source's terms. |

## Arizona (AZ) — `us-az`

**Primary tier:** Source verified (no ingestion yet) · **Result model:** LETTER_GRADE · **Pack:** none (none) · **Pack scope:** none — no integrated or downloadable restaurant-inspection data

County-run; Maricopa letter grades verified; no statewide search.

| Source | Official jurisdiction / URL | Scope | Access / provenance | Native model | Violations / history | Status | Verified | Limits, evidence, and next steps |
|---|---|---|---|---|---|---|---|---|
| az-maricopa | Maricopa County Environmental Health ([official link](https://envapp.maricopa.gov/EnvironmentalHealth/FoodInspections)) | Maricopa County (~4.6M, incl. Phoenix) | html; official endpoint fetch-verified; no ingestion pipeline | LETTER_GRADE | full / some-history | source-verified | 2026-10-22 | Fetched 200 OK; letter grade cards ('A' for Food Safety) + full reports — NOT a numeric-score jurisdiction. Next step: Build and validate an ingestion adapter, then publish and verify a pack before offering it. |
| az-pima | Pima County Health ([official link](https://healthinspect.pima.gov/portal/)) | Pima County (Tucson) | html; official endpoint fetch-verified; no ingestion pipeline | PASS_FAIL | unverified / unverified | source-verified | 2026-10-22 | Fetched 200 OK; JS portal app. Next step: Build and validate an ingestion adapter, then publish and verify a pack before offering it. |
| az-rest | Arizona ADHS + smaller counties ([official link](https://www.azdhs.gov/preparedness/epidemiology-disease-control/food-safety-environmental-services/index.php)) | Statewide (not verified) | official-link-only; official link recorded; no data imported | UNKNOWN | unverified / unverified | official-link-only | — | ADHS (fetched 200) has NO statewide results search — records requests only; ~15 county/city departments publish separately (Coconino, Yavapai, …). Restriction: No reproducible automated access verified; official link only — NOT integrated restaurant data. Next step: Ask ADHS for public inspection records and reuse terms, then verify county and city portals outside Maricopa and Pima individually. |

## Colorado (CO) — `us-co`

**Primary tier:** Pack downloadable (artifact verified) · **Result model:** PASS_FAIL · **Pack:** published (downloadable-verified) · **Pack scope:** bounded proof/sample — NOT statewide or full-source coverage · **Pack host:** reachable (checked 2027-01-01) · **Artifact verified:** 2027-01-01

Pack published to the data-packs release; manifest, artifact bytes, SQLite metadata/counts, and signed index verified 2027-01-01 (151 places, 151 inspections; datasetVersion 2026-11-16.1).

| Source | Official jurisdiction / URL | Scope | Access / provenance | Native model | Violations / history | Status | Verified | Limits, evidence, and next steps |
|---|---|---|---|---|---|---|---|---|
| co-cdphe | Colorado CDPHE + delegated counties (shared platform) ([official link](https://inspections.myhealthdepartment.com/colorado/)) | Statewide (some counties opt out) | html; official source → harvest pipeline → verified pack artifact; Harvest pipeline harvest/mhd | PASS_FAIL | full / some-history | pack-built | 2026-10-22 | Fetched 200 OK (linked from CDPHE page; CDPHE plain fetch is 403). Results are Pass / Re-Inspection Required / Closed with risk-index points (Pass 0–49; Re-inspect 50–109; Closed 110+) — NOT a 0–100 score or letter grade. Generic MHD adapter (harvest/mhd) validated end-to-end 2026-11-16 — bounded proof pack: 151 places / 518 violations with native result text; full-history harvest pending. Next step: Keep the published artifact byte- and signed-index-verified before downloads remain offered. |
| co-denver | Denver Department of Public Health & Environment ([official link](https://www.denvergov.org/restaurantinspections)) | City & County of Denver | html; official endpoint fetch-verified; no ingestion pipeline | PASS_FAIL | full / some-history | source-verified | 2026-10-22 | Fetched 200 OK. Inspections after 9/6/24 moved to Accela (aca-prod.accela.com/DENVER); Denver self-inspects. Next step: Build and validate an ingestion adapter, then publish and verify a pack before offering it. |

## Alaska (AK) — `us-ak`

**Primary tier:** Pack downloadable (artifact verified) · **Result model:** VIOLATIONS_ONLY · **Pack:** published (downloadable-verified) · **Pack scope:** partial — NOT statewide coverage · **Pack host:** reachable (checked 2027-01-01) · **Artifact verified:** 2027-01-01

Pack published to the data-packs release; manifest, artifact bytes, SQLite metadata/counts, and signed index verified 2027-01-01 (2,541 places, 13,784 inspections; datasetVersion 2026-11-17.1).

| Source | Official jurisdiction / URL | Scope | Access / provenance | Native model | Violations / history | Status | Verified | Limits, evidence, and next steps |
|---|---|---|---|---|---|---|---|---|
| ak-dec | Alaska DEC — Food Safety & Sanitation ([official link](https://adec.safefoodinspection.com/Inspection/PublicInspectionSearch.aspx)) | Statewide (excl. Anchorage) | html; official endpoint fetch-verified; no ingestion pipeline | VIOLATIONS_ONLY | full / some-history | source-verified | 2026-10-22 | DEC-run ASP.NET portal fetched 200 OK; FDA Food Code citations, no score/grade. dec.alaska.gov program page 403s automated fetches. Restriction: Municipality of Anchorage runs its own program and is NOT in the state portal. Next step: Build and validate an ingestion adapter, then publish and verify a pack before offering it. |

## Hawaii (HI) — `us-hi`

**Primary tier:** Source verified (no ingestion yet) · **Result model:** PASS_FAIL · **Pack:** none (none) · **Pack scope:** none — no integrated or downloadable restaurant-inspection data

Statewide placard system; no numeric score.

| Source | Official jurisdiction / URL | Scope | Access / provenance | Native model | Violations / history | Status | Verified | Limits, evidence, and next steps |
|---|---|---|---|---|---|---|---|---|
| hi-doh | Hawaii DOH — Food Safety Branch (Sanitation) ([official link](https://inspections.myhealthdepartment.com/soh)) | Statewide (all islands) | html; official endpoint fetch-verified; no ingestion pipeline | PASS_FAIL | full / some-history | source-verified | 2026-10-22 | DOH-branded portal fetched 200 (linked from health.hawaii.gov/san, 200). Results are condition placards: green pass / yellow conditional / red closure, with cited violations in reports — there is NO numeric score; Alabama bands do NOT apply. Next step: Build and validate an ingestion adapter, then publish and verify a pack before offering it. |

## Connecticut (CT) — `us-ct`

**Primary tier:** Official-link-only / blocked · **Result model:** VIOLATIONS_ONLY · **Pack:** none (none) · **Pack scope:** none — no integrated or downloadable restaurant-inspection data

No statewide portal (verified negative finding); town-by-town.

| Source | Official jurisdiction / URL | Scope | Access / provenance | Native model | Violations / history | Status | Verified | Limits, evidence, and next steps |
|---|---|---|---|---|---|---|---|---|
| ct-dph | Connecticut DPH Food Protection Program ([official link](https://portal.ct.gov/dph/food-protection-program/food-service-inspections)) | Statewide program page | official-link-only; official link recorded; no data imported | UNKNOWN | none / unverified | official-link-only | 2026-10-22 | Page fetched 200 contains only the blank inspection form — NO statewide results portal; consumers go town-by-town. ~60 local departments; some towns (e.g. Farmington Valley HD) publish 0–100 scores higher-is-better. Restriction: Publication left to ~60 local health departments. Next step: Use Connecticut DPH's local-health directory to identify town inspection portals and verify public result fields and reuse terms for each. |

## Delaware (DE) — `us-de`

**Primary tier:** Pack downloadable (artifact verified) · **Result model:** VIOLATIONS_ONLY · **Pack:** published (downloadable-verified) · **Pack scope:** statewide — counts as statewide coverage; source-specific model/history limits remain documented below · **Pack host:** reachable (checked 2027-01-01) · **Artifact verified:** 2027-01-01

Pack published to the data-packs release; manifest, artifact bytes, SQLite metadata/counts, and signed index verified 2027-01-01 (3,753 places, 9,327 inspections; datasetVersion 2026-12-13.1).

| Source | Official jurisdiction / URL | Scope | Access / provenance | Native model | Violations / history | Status | Verified | Limits, evidence, and next steps |
|---|---|---|---|---|---|---|---|---|
| de-dph | Delaware Division of Public Health — Office of Food Protection ([official link](https://data.delaware.gov/Health/Food-Establishment-Inspection-Violations/384s-wygj)) | Statewide | api; official source → harvest pipeline → verified pack artifact; Harvest pipeline harvest/de_socrata | VIOLATIONS_ONLY | full / some-history | pack-built | 2026-10-22 | Socrata open-data API (resource 384s-wygj): one row per violation, geocoded, ~2-year rolling window. Pack BUILT and validated locally (3,731 places / 9,202 inspections / 32,570 violations; sha256 536e54a6…92835); subsequently published and byte-verified. Violations-ONLY extract: zero-violation establishments are absent from the source dataset. Next step: Keep the published artifact byte- and signed-index-verified before downloads remain offered. |

## Idaho (ID) — `us-id`

**Primary tier:** Official-link-only / blocked · **Result model:** VIOLATIONS_ONLY · **Pack:** none (none) · **Pack scope:** none — no integrated or downloadable restaurant-inspection data

7 independent district portals; state page verified without results.

| Source | Official jurisdiction / URL | Scope | Access / provenance | Native model | Violations / history | Status | Verified | Limits, evidence, and next steps |
|---|---|---|---|---|---|---|---|---|
| id-dhw | Idaho DHW + 7 Public Health Districts ([official link](https://healthandwelfare.idaho.gov/health-wellness/community-health/food-safety)) | Statewide via 7 districts | official-link-only; official link recorded; no data imported | UNKNOWN | none / unverified | official-link-only | 2026-10-22 | State page (fetched 200) has no results tool; the 7 independent district portals are the publishers — pages verified: phd5.idaho.gov/inspections (200), eiph.id.gov program page (200), cdh.idaho.gov program page (fetch 200, portal 403 Cloudflare); the underlying search apps are cited, not fetch-verified. ~7 integrations. Restriction: Seven independent districts; Central District Health (Boise ~700k) is the biggest. Next step: Verify public inspection access and reuse terms for each of Idaho's seven health districts, starting with Central District Health. |

## Iowa (IA) — `us-ia`

**Primary tier:** Pack downloadable (artifact verified) · **Result model:** VIOLATIONS_ONLY · **Pack:** published (downloadable-verified) · **Pack scope:** statewide — counts as statewide coverage; source-specific model/history limits remain documented below · **Pack host:** reachable (checked 2027-01-01) · **Artifact verified:** 2027-01-01

Pack published to the data-packs release; manifest, artifact bytes, SQLite metadata/counts, and signed index verified 2027-01-01 (8,659 places, 40,501 inspections; datasetVersion 2026-11-18.1).

| Source | Official jurisdiction / URL | Scope | Access / provenance | Native model | Violations / history | Status | Verified | Limits, evidence, and next steps |
|---|---|---|---|---|---|---|---|---|
| ia-dial | Iowa Department of Inspections, Appeals & Licensing (DIAL) ([official link](https://iowa.safefoodinspection.com/Inspection/PublicInspectionSearch.aspx)) | Statewide | html; official endpoint fetch-verified; no ingestion pipeline | VIOLATIONS_ONLY | full / some-history | source-verified | 2026-10-22 | BOTH portals fetched 200: legacy USFS search (reports through Oct 14, 2026) and the going-forward SAFHER SPA (safher-portal.dial.iowa.gov/safher-portal). MID-TRANSITION Oct 2026 — archive coverage must be confirmed before relying on history. Next step: Build and validate an ingestion adapter, then publish and verify a pack before offering it. |

## Kansas (KS) — `us-ks`

**Primary tier:** Source verified (no ingestion yet) · **Result model:** VIOLATIONS_ONLY · **Pack:** none (none) · **Pack scope:** none — no integrated or downloadable restaurant-inspection data

Statewide nightly-updated public record search (new portal).

| Source | Official jurisdiction / URL | Scope | Access / provenance | Native model | Violations / history | Status | Verified | Limits, evidence, and next steps |
|---|---|---|---|---|---|---|---|---|
| ks-kda | Kansas Department of Agriculture — Food Safety & Lodging ([official link](https://portal.kda.ks.gov/Food/FoodInspectionSearch)) | Statewide | html; official endpoint fetch-verified; no ingestion pipeline | VIOLATIONS_ONLY | full / full-history | source-verified | 2026-10-22 | New portal fetched 200 (launched ~Jul 2026): 'updated nightly, free & no sign-in'; In/Out-of-compliance + cited violations, date-range filters. Old foodsafety.kda.ks.gov retired July 2026 (fetched 500). Next step: Build and validate an ingestion adapter, then publish and verify a pack before offering it. |

## Maine (ME) — `us-me`

**Primary tier:** Source verified (no ingestion yet) · **Result model:** VIOLATIONS_ONLY · **Pack:** none (none) · **Pack scope:** none — no integrated or downloadable restaurant-inspection data

Statewide search app; pass/fail via C/NC counts.

| Source | Official jurisdiction / URL | Scope | Access / provenance | Native model | Violations / history | Status | Verified | Limits, evidence, and next steps |
|---|---|---|---|---|---|---|---|---|
| me-hip | Maine DHHS / Maine CDC — Health Inspection Program ([official link](https://apps.web.maine.gov/online/hip_search/health-inspection-search.html)) | Statewide (incl. MUN municipal licenses) | html; official endpoint fetch-verified; no ingestion pipeline | VIOLATIONS_ONLY | full / some-history | source-verified | 2026-10-22 | Search app fetched 200 (linked from maine.gov HIP page, 200): name/city/county/ZIP/type/date-range. Pass/fail via critical (C) and non-critical (NC) counts (failed >3 C or >10 NC); ~3-year history. Next step: Build and validate an ingestion adapter, then publish and verify a pack before offering it. |

## Kentucky (KY) — `us-ky`

**Primary tier:** Pack downloadable (artifact verified) · **Result model:** SCORE_100_HIGH · **Pack:** published (downloadable-verified) · **Pack scope:** partial — NOT statewide coverage · **Pack host:** reachable (checked 2027-01-01) · **Artifact verified:** 2027-01-01

Pack published to the data-packs release; manifest, artifact bytes, SQLite metadata/counts, and signed index verified 2027-01-01 (5,118 places, 11,682 inspections; datasetVersion 2026-11-18.1).

| Source | Official jurisdiction / URL | Scope | Access / provenance | Native model | Violations / history | Status | Verified | Limits, evidence, and next steps |
|---|---|---|---|---|---|---|---|---|
| ky-fragmented | Kentucky local health departments ([official link](https://www.chfs.ky.gov/agencies/dph/dphps/fsb/Pages/retailfoodprogram.aspx)) | Kentucky local health departments; public access varies by county | official-link-only; official link recorded; no data imported | UNKNOWN | unverified / unverified | official-link-only | 2027-01-01 | Kentucky CHFS retail food program page fetched HTTP 200 on 2027-01-01. CHFS says local health departments issue retail-food permits; this page does not provide a statewide inspection results feed or reuse terms. Local agencies publish different result models and portals. Restriction: No reproducible automated access verified; official link only — NOT integrated restaurant data. Next step: Ask Kentucky CHFS whether the CDPEHS public search covers local departments statewide and what reuse terms apply; retain Louisville-only pack scope meanwhile. |
| ky-louisville | Louisville Metro Department of Public Health & Wellness ([official link](https://louisville-metro-opendata-lojic.hub.arcgis.com/datasets/LOJIC::louisville-metro-ky-restaurant-inspection-scores)) | City of Louisville / Jefferson County (Louisville Metro) | api; official source → harvest pipeline → verified pack artifact; Harvest pipeline harvest/opendata | SCORE_100_HIGH | unverified / latest-only | pack-built | 2027-01-01 | Official Louisville Metro / LOJIC dataset and FoodServiceData FeatureServer (HTTP 200 on 2027-01-01): 0-100 score and A/B/C grade per inspection, one year of records. The service table has no coordinate fields. Louisville Metro's open-data policy applies PDDL and permits copying, distribution, and derivative works. Next step: Keep the published artifact byte- and signed-index-verified before downloads remain offered. |

## Indiana (IN) — `us-in`

**Primary tier:** Official-link-only / blocked · **Result model:** VIOLATIONS_ONLY · **Pack:** none (none) · **Pack scope:** none — no integrated or downloadable restaurant-inspection data

County-fragmented (registry doc research).

| Source | Official jurisdiction / URL | Scope | Access / provenance | Native model | Violations / history | Status | Verified | Limits, evidence, and next steps |
|---|---|---|---|---|---|---|---|---|
| in-fragmented | Indiana local health departments ([official link](https://www.in.gov/health/food-protection/)) | Statewide (not verified) | official-link-only; official link recorded; no data imported | UNKNOWN | unverified / unverified | official-link-only | — | Fragmented (registry doc 2026-10-13): counties use varied platforms; Marion County/Indianapolis publishes via hhcwebfood.hhcorp.org. Restriction: No reproducible automated access verified; official link only — NOT integrated restaurant data. Next step: Use Indiana's food-protection contacts to inventory county portals, starting with Marion County/Indianapolis, and verify scope and reuse terms. |

## Ohio (OH) — `us-oh`

**Primary tier:** Pack downloadable (artifact verified) · **Result model:** VIOLATIONS_ONLY · **Pack:** published (downloadable-verified) · **Pack scope:** partial — NOT statewide coverage · **Pack host:** reachable (checked 2027-01-01) · **Artifact verified:** 2027-01-01

Pack published to the data-packs release; manifest, artifact bytes, SQLite metadata/counts, and signed index verified 2027-01-01 (6,995 places, 60,522 inspections; datasetVersion 2026-11-18.1).

| Source | Official jurisdiction / URL | Scope | Access / provenance | Native model | Violations / history | Status | Verified | Limits, evidence, and next steps |
|---|---|---|---|---|---|---|---|---|
| oh-odh | Ohio Department of Health + local health districts ([official link](https://odh.ohio.gov/know-our-programs/food-safety/)) | Statewide (not verified) | official-link-only; official link recorded; no data imported | UNKNOWN | unverified / unverified | official-link-only | — | Fragmented (registry doc 2026-10-13): a state database exists but public access is via ~local health districts, many on HealthSpace; many jurisdictions publish violations without an overall score. Restriction: No reproducible automated access verified; official link only — NOT integrated restaurant data. Next step: Ask Ohio DOH for the current local-district directory and public data route; verify each district's result fields and reuse terms outside Cincinnati. |
| oh-cincinnati | City of Cincinnati Health Department — Food Safety Program ([official link](https://data.cincinnati-oh.gov/d/rg6p-b3h3)) | City of Cincinnati | api; official source → harvest pipeline → verified pack artifact; Harvest pipeline harvest/opendata | VIOLATIONS_ONLY | full / full-history | pack-built | 2026-11-18 | Socrata rg6p-b3h3, per-violation rows with inspector comments; 347,668 rows fetched 2026-11-18. Next step: Keep the published artifact byte- and signed-index-verified before downloads remain offered. |

## District of Columbia (DC) — `us-dc`  (*federal district, not a state*)

**Primary tier:** Source verified (no ingestion yet) · **Result model:** VIOLATIONS_ONLY · **Pack:** none (none) · **Pack scope:** none — no integrated or downloadable restaurant-inspection data

Registered as a jurisdiction, explicitly NOT one of the 50 states.

| Source | Official jurisdiction / URL | Scope | Access / provenance | Native model | Violations / history | Status | Verified | Limits, evidence, and next steps |
|---|---|---|---|---|---|---|---|---|
| dc-dchealth | DC Health — Food Safety & Hygiene Inspection Services Division ([official link](https://dc.healthinspections.us/?a=Inspections)) | District of Columbia (all inspections state-run) | html; official endpoint fetch-verified; no ingestion pipeline | VIOLATIONS_ONLY | full / full-history | source-verified | 2026-10-22 | DC-run healthinspections.us instance fetched 200 OK: name/inspection-type search, FDA Food Code citation-level detail, history stated to cover 2007→current. Help page dchealth.dc.gov/service/understanding-food-establishment-inspections confirmed 200. DHD adapter (harvest/dhd) configured but DISABLED — tried /dc, /stateofdc and /districtofcolumbia deployments without finding the API root; the verified entry point is dc.healthinspections.us/?a=Inspections. Next step: Build and validate an ingestion adapter, then publish and verify a pack before offering it. |

## Tier tally (50 states, each assigned once)

- Integrated (live in app): **1**
- Pack downloadable (artifact verified): **29**
- Source verified (no ingestion yet): **11**
- Pack built/declared — NOT verified downloadable: **2**
- Official-link-only / blocked: **7**
- **States total: 50** (must equal 50)

**Separate federal-district row:** District of Columbia (primary tier: Source verified (no ingestion yet)) — not counted above.
