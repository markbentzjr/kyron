# Changelog

All notable changes to Kyron will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- Minneapolis restaurant inspections integrate the City of Minneapolis's
  official CC0 ArcGIS `Food_Inspections` service as a partial Minnesota pack,
  preserving native scores, result text, violation details, inspector comments,
  and source-provided coordinates.
- Release-hosted packs now have an end-to-end verification tool covering the
  manifest, artifact bytes and sha256, SQLite catalog metadata/counts, delta
  checksums, and the ECDSA-signed pack index.

### Changed
- The generated national coverage matrix now audits every source with its
  jurisdiction, official URL, scope, native result model, chain-of-custody
  provenance, verification date, limitations, and source-specific next step.
- Source rows with no verified native result model now use `UNKNOWN`; the
  Coverage screen shows their next action instead of implying a violations-only
  result scale.
- Downloadable pack registry URLs point at the canonical `markbentzjr/kyron`
  `data-packs` release; mirrored artifacts remain byte-identical to their
  verified source builds.
- Current coverage count: 29 states have verified downloadable packs; with
  bundled Alabama, 30 of 50 states have artifact-backed data (9 statewide,
  17 partial, 4 bounded proof). Additionally, 2 more states have partial
  staged-local packs (built but not published or downloadable); 18 states have
  no integrated or downloadable artifact; therefore 20 states have no
  installable artifact. D.C. remains a separate jurisdiction.

### Fixed
- Replaced Kentucky's incorrect Florida link with the Kentucky CHFS retail-food
  program page and the Louisville Metro open-data record. Verified the local
  source's PDDL reuse terms; statewide Kentucky remains explicitly unavailable.
- Re-verified all 29 downloadable packs against their manifests, payload
  metadata, byte counts, SHA-256 hashes, and signed index on 2027-01-01.
- A failed pack artifact verification now clears its downloadable status; a
  live host response cannot override a failed signature or payload check.
- Live host probes no longer promote `declared-only` packs to downloadable;
  the app offers downloads only for registry-verified artifacts.
- Coverage counting now uses the canonical registry's explicit pack scope:
  the generated matrix distinguishes verified downloads, statewide coverage,
  partial-jurisdiction packs, bounded proof artifacts, staged-local packs,
  and states with no integrated or downloadable data.
- Pack publishing downloads delta sidecar artifacts before rebuilding the
  signed index, builds Delaware in the directory its validator audits, and
  refuses to publish zero-place packs over a last-known-good artifact.
- Rotated the bundled pack-index public key and re-signed the canonical
  release index after end-to-end verification proved the previously published
  signature did not match the app key.

## [2.5.2] - 2027-01-01

`v2.5.0` and `v2.5.1` exist only as failed pre-release verification tags and were never published as GitHub or Play releases. This 2.5.2 candidate supersedes them because public release tags are treated as immutable.

### Added
- Nearby score insights summarize geocoded places inside the selected area without mixing incompatible score models.
- The map locate action can use foreground precise or approximate location and distinguishes the device marker from the saved-area marker.
- Release packaging now uses versioned APK/AAB artifact names, extracted changelog notes, a machine-readable verification report, signer evidence independent of apksigner output spelling, an AAB payload reproducibility check, and an install/upgrade smoke gate.

### Changed
- Empty map viewports report the count and region without implying that unmapped places can be shown.
- Release tags must exactly match `versionName`; the tag workflow is the only supported GitHub release path.

### Fixed
- Coarse-only location grants use the network provider instead of failing as if location were unavailable.

## [2.4.2] - 2026-12-16

### Added
- Dense map pins cluster in screen space; co-located and max-zoom clusters
  offer a member picker so every place remains selectable.
- Location setup accepts approximate access when users decline precise
  location, using the network provider for coarse-only grants.
- Release builds include a `SHA256SUMS` asset in the draft GitHub release.

### Changed
- Android targets API 36 and applies edge-to-edge system-bar insets.
- Coverage registry generation preserves verified pack status and each
  source's native result model; staged local data is not promoted to downloads.

### Fixed
- `MainActivity` stores replacement intents delivered through `onNewIntent()`.
- Release workflow attempts uploads to existing drafts without replacing
  assets and refuses to alter a published release.

## [2.3.0] - 2026-11-18

### Changed
- Full "posted placard" visual redesign: Barlow and Barlow Condensed type,
  one score-tone palette shared by Home, Browse, Map and Detail, a floating
  tab dock with a sliding indicator, and coordinated entrance, press, list
  and detail animations (reduced-motion aware).
- Region coverage: 28 states have a verified downloadable region pack;
  including bundled Alabama, 29 of 50 states have artifact-backed data.
  Those 29 divide into 9 states with statewide coverage (bundled Alabama
  plus 8 verified downloadable statewide packs), 16 partial
  city/county/region packs, and 4 bounded proof artifacts. Partial and proof
  packs are real data for their named scope but are NOT statewide coverage.
  Newly integrated: Alaska, Colorado, Delaware, Georgia, Illinois, Iowa,
  Maryland, Massachusetts, Michigan, Montana, New York, Ohio, Pennsylvania, Rhode
  Island, South Dakota, Tennessee, Vermont, Virginia, Washington, Wisconsin,
  Kentucky (Louisville) and others, each byte-verified against the signed
  index.

### Fixed
- Search: prefix matching works ("Zaxby" finds "Zaxbys"), and a LIKE fallback
  runs when region or county filters remove every full-text match.
- Coverage: taps are no longer swallowed while host probes run; per-state
  place counts are fetched in one batched query instead of one per state;
  HTTP connections used by pack checks are always closed.
- Detail: the shared-element transition can no longer leave a blank screen
  when loading fails.
- Alerts: the county picker and home presets follow the active region instead
  of always showing Alabama.
- Home: the watched list sorts by each place's own scoring model, so penalty
  scales are no longer ordered backwards.
- Detail: the share text uses the app's date format.

### Added
- GitHub Actions CI workflow for data validation gates; CONTRIBUTING.md,
  SECURITY.md, INSTALL.md (earlier 2026-10-22 improvements, preserved).
- **Nationwide coverage framework (LF-N)**: a data-driven registry covering
  all 50 US states PLUS Washington, D.C. as a separate federal-district
  jurisdiction (`assets/coverage/us_national_registry.json`, generated and
  gated by `tools/coverage/coverage_pipeline.py`). Per state: official
  sources with access method, coverage scope, exclusions, verification
  date, result model, and honestly-distinct statuses (integrated /
  pack-built / source-verified / official-link-only / blocked).
- Coverage screen now renders every state + D.C. from the registry with
  pack-host health probes (a 404 pack host is reported, not hidden), an
  "Official sources" dialog for every state with links to the agency's
  own sites, and generated coverage matrix doc
  (`docs/Kyron-National-Coverage-Matrix.md`).
- Result-model generalization: penalty/demerit scales, letter grades,
  pass/fail, violations-only, and dispositions all keep their NATIVE
  presentation; score bands/chips/sorts adapt per region (e.g. penalty
  ranges "0–9 / 10–19 / 20+"). Alabama thresholds never apply to other scales.
- Antimeridian-safe map viewport queries (western Aleutians no longer vanish).
- CI gate + local Python gate for the registry (exactly 50 states + D.C.,
  unique sources, status vocabularies).
- **Registry schema 2** (2026-10-22): per-jurisdiction `pack_availability`
  (`bundled | downloadable-verified | declared-only | staged-local | none`),
  `artifact_verified` date, and map `center` — so "a pack was published"
  can never be confused with "a verified download exists". The gate
  enforces the consistency laws (declared-only requires a failing host;
  downloadable-verified requires manifest + verified artifact date;
  staged-local requires a built pack). Flow map assigns ONE primary tier
  per state; the 50-state tally is a hard SystemExit guard.
- **First verified national expansion slice — Delaware (us-de)**: SODA
  dataset `384s-wygj` (33,519 rows) harvested, normalized (3,731 places,
  9,202 inspections, 32,570 violations), pack built and validated locally
  (`us-de-2026-10-23.1.db.gz`, sha256 recorded in the registry). Pack is
  STAGED-LOCAL only — not published, no download offered.
- Source-level result models: `NationalCoverage.modelForPlace/modelForSource`
  resolve per registry SOURCE (a state may mix scales); explicit
  `MODEL_UNKNOWN` degrades to neutral (no bands, no score sorts, no
  threshold alerts) instead of defaulting to Alabama's 0–100.
- `AlertEvaluator`: pure decision core separating initial baseline,
  duplicates/retries, newly listed establishments (informational),
  corrected records (same date), and genuinely new inspections;
  per-place event keys + per-region baseline markers persist in catalog
  meta and are removed with the region.
- Deterministic test suites (31 tests, runnable via
  `tools/robolectric-test/run_national_windows.sh`): `SortingModelTest`
  (higher-is-better 60/80/95; penalty 25/10/2; NO SCORE never banded),
  `AlertLogicTest` (alert case matrix, dedupe, no date cutoffs), and an
  expanded `NationalCoverageTest` (schema-2 fields, DE staged-local
  semantics).

### Changed
- Sync alerts: first-sightings (backfill / reinstall) no longer fire
  duplicates; threshold semantics applied only to higher-is-better scales.
  Baseline/backfill is now marker-based (`alerts_baseline:<region>` +
  per-place `alerts_evt:<placeId>`), not date-based.
- Cross-region search degrades honestly: mixed scales get neutral sorting
  and no numeric band (no fake nationwide best/worst ranking).
- Detail "why" text is now jurisdiction-aware (no Alabama band language for
  non-AL scores).
- Welcome text and Coverage messaging generalized beyond Alabama.

### Known Issues
- **All published pack manifest URLs currently return HTTP 404** (verified
  2026-10-22: us-fl, us-ga, us-tn, us-sc) — remote pack downloads are
  unavailable until the host is republished; TN/SC packs additionally
  remain staged-not-published.
- Kotlin build toolchain unavailable in the 2026-10-22 working environment
  (no kotlinc/JDK/WSL) — the app build and Robolectric suite (incl. the new
  `run_national.sh`) could not be executed there; Python gates were run.

## [2.0] - October 2026

### Added
- Multi-state region support (LF-4): Alabama (bundled), Florida, Georgia (via region packs)
- Region pack system with install/update/rollback capability
- State selection UI in CoverageActivity
- Native result display for non-score jurisdictions (e.g., Florida DBPR dispositions)
- SQLite catalog database replacing JSON file storage (LF-2)
- FTS4 full-text search with apostrophe-insensitive matching
- Address-level geocoding with provenance tracking (geoStatus, geoAccuracy, geoProvider)
- Map viewport query with real coordinate filtering
- Material 3 UI overhaul (2.1): real vector icons, labeled bottom navigation, redesigned alerts

### Fixed
- FIX5: Catalog refresh mechanism to heal aged databases when bundled seed changes
- FIX5: Search apostrophe handling (McDonald's vs McDonalds)
- FIX5: FTS index self-heal on load
- FIX4: Region model and multi-state data support
- FIX3: Inspection history persistence
- Earlier fixes: Removal of mock scraper, Google Maps placeholder API key, data-safe sync merging

### Security
- No hardcoded API keys in production
- Guest-first mode (no sign-up required for core features)
- Local-first architecture with optional cloud sync planned

### Known Issues
- Tallapoosa County under-covered due to ADPH server error (HTTP 500)
- Robolectric tests have known limitations with large resource tables

## [1.0] - Earlier

### Added
- Initial Alabama restaurant health score browser
- Jefferson County (JCDH) integration with violation detail
- Alabama statewide (ADPH) integration
- Mobile County (MCHD) integration
- Map view with OpenStreetMap (osmdroid)
- Favorites and alerts system
- Background sync every 12 hours
- Manual build pipeline (no Gradle)

### Known Issues (from initial audit)
- Mock scraper injected fake restaurants (fixed in later versions)
- Google Maps placeholder API key (replaced with osmdroid)
- Data wipe on source failure (fixed with failure-safe merging)
- Inspection history not persisted (fixed)
- Debug build shipped (release build added later)

---

## Version Policy

- **Major version (X.0.0):** Breaking changes, major new features, architecture changes
- **Minor version (x.Y.0):** New features, backward-compatible changes
- **Patch version (x.y.Z):** Bug fixes, data improvements, documentation

The manual build pipeline tracks version in `app/build_manual.sh`:
- `--version-code`: Integer incremented for each release
- `--version-name`: Human-readable version string

## Data Versioning

The bundled seed dataset has its own versioning tracked in the database meta table:
- Key: `bundled_seed_sha:us-al` (or other region ID)
- Value: SHA-256 hash of the seed JSON
- When the hash changes, the app refreshes the region from the new seed

Region packs have their own schema version in `PackManifest.schema_version`.
Current supported pack schema: `SUPPORTED_PACK_SCHEMA = 2` (in CatalogDb.kt)
