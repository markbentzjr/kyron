# Kyron — Nationwide Restaurant Health Scores

Kyron is a free Android app for browsing public restaurant health-inspection
results. A fresh install includes **50 establishments in Jefferson County,
Alabama**. Live sync adds Alabama results as its sources report them.
**Every U.S. state plus Washington, D.C. is registered** in the built-in
national coverage registry (`app/src/main/assets/coverage/us_national_registry.json`,
generated from `tools/coverage/coverage_pipeline.py`; see
`docs/Kyron-National-Coverage-Matrix.md`).

"Covers every state" means the nationwide framework lists each state's
official sources, status, scope, native result model, verification date, and
next step. It does not mean every jurisdiction's data is integrated.
Bundled and live-sync data:

| Source | Coverage | What it publishes |
|---|---|---|
| **JCDH** — Jefferson County Dept. of Health | Jefferson County, AL | Scores **plus full violation detail** and inspection history |
| **ADPH** — Alabama Dept. of Public Health | 65 AL counties | Latest score + inspection date |
| **MCHD** — Mobile County Health Dept. | Mobile County, AL | Scores + up to 4 dated inspections per place |

As of 2027-01-01, **29 states have verified downloadable packs**. With bundled
Alabama, **30 of 50 states** have artifact-backed data: 9 statewide, 17 partial,
and 4 bounded proof packs. Partial and proof packs cover only their named
jurisdictions or samples. Additionally, 2 more states have partial staged-local
packs (built but not published or downloadable); 18 states have no integrated
or downloadable artifact, so 20 states have no installable artifact. D.C. is
tracked separately. The [coverage matrix](docs/Kyron-National-Coverage-Matrix.md)
lists the source, exact scope, native result model, verification date, and
next step for each record. The
[latest artifact check](.artifacts/coverage-pack-verification-2027-01-01.md)
records the manifest, pack bytes, SQLite catalog, and signed-index results.

## Features

- **Browse & search** the installed catalog, filter by county and score band
- **Map view** (OpenStreetMap, no API key) with score-colored pins
- **"Why this score?"** — for Jefferson County, a plain-language summary of
  the actual violations behind the number, with the inspector's own notes
- **Favorites** — star places and get alerted whenever they receive a *new*
  inspection score
- **Area alerts** — pick counties (or a radius around a center point) and a
  threshold; get alerted when a new score lands below it
- **Background sync** about every 12 hours. Merging is failure-safe: if a
  source is down, existing data is never wiped
- Alerts land as **notifications** and in an in-app **alert inbox**

Accounts, favorites and alert rules live on the device in this release;
cloud-synced accounts are on the roadmap (see `docs/Kyron-2.0-Blueprint.md`).

## Installation

### Installing from GitHub Releases

Kyron is distributed as an APK file that you can download and install directly from GitHub releases.

**Quick install:**
1. Go to the [Releases page](https://github.com/markbentzjr/kyron/releases)
2. Download the latest APK asset named `Kyron-<version>-release.apk` (older releases may use `app-release.apk`)
3. Install the APK on your Android device
4. Open Kyron and start browsing

For detailed installation instructions, troubleshooting, and system requirements, see [INSTALL.md](INSTALL.md).

**System requirements:**
- Android 9.0 (API level 29) or later
- 20-30 MB free storage space
- Internet connection for initial sync and updates

**Note:** You may need to enable "Install from unknown sources" in your phone's settings to install the APK. This is a standard Android security feature for apps not from the Play Store. See [INSTALL.md](INSTALL.md) for detailed instructions.

## Why one adapter per source?

The US has **no national restaurant-inspection database** — every state and
county publishes its own, in its own format, on its own scoring scale. Kyron
is built as a federation of small per-jurisdiction adapters
(`app/src/main/java/com/kyronapp/kyron/source/Sources.kt`): adding a state
means adding one adapter, nothing else changes. Research on which
jurisdictions to add next is in `docs/Kyron-USA-Source-Registry.md`.

## Known data caveat

ADPH's own search for **Tallapoosa County** currently returns a server error
(HTTP 500) on the state's site, so only a couple of its establishments could
be included in the bundled snapshot. The app re-checks counties during sync,
so Tallapoosa backfills automatically once ADPH fixes their page.

## How nationwide coverage works

- **Result models differ by jurisdiction** and Kyron never converts them
  into one fabricated 0–100 number: 0–100 scores where higher is better
  (AL, GA, TN…), penalty/demerit scales where LOWER is better, letter
  grades (MS), pass/fail and compliance (PA, WI…), violations-only (VA,
  AR, DC…), and dispositions (FL, HI placards…). Missing scores are never
  rendered, banded, or averaged as 0.
- **Region packs** add states on demand — a verified, checksummed SQLite
  pack per region, never bundled nationwide data in the APK. Favorites,
  alerts and preferences live in a separate user store and survive pack
  install/update/rollback/remove.
- **Adding a state** = harvest pipeline under `harvest/<state>/` →
  `tools/packs/build_pack.py` → publish the manifest at the pack host →
  register the pack region. See CONTRIBUTING.md and the matrix doc.

## Publishing, verifying and installing packs

Packs are published by CI, never by hand-editing the registry:

1. **Build** — `harvest/<state>/` harvests the official portal; 
   `tools/packs/build_pack.py` (or `build_pack_socrata.py` for open-data
   APIs) produces `<regionId>-<version>.db.gz` + `<regionId>.manifest.json`
   (checksummed, schema-validated).
2. **Publish** — `.github/workflows/publish-state-packs.yml` (weekly, or
   `workflow_dispatch`) runs its configured jobs for FL, GA, TN, SC, NC,
   DE and the open-data packs NY (NYC), IL (Chicago), and WA (King County).
   That workflow matrix is not the full inventory of published packs; the
   national coverage matrix is canonical. Each configured job uploads its
   pack + manifest to the rolling `data-packs` GitHub Release.
3. **Index + sign** — the workflow rebuilds `index.json` from every
   manifest on the release and signs it (ECDSA P-256) with the
   `PACK_SIGNING_KEY` secret. The app verifies that signature against the
   bundled public key (`assets/pack_index_pub.pem`, `data/PackIndex.kt`)
   **before** installing any release-hosted pack; an unsigned or
   checksum-mismatched index is refused with an error, never installed.
4. **Register honestly** — a state's registry row says
  `downloadable-verified` (and only then the app shows a Download
  button) only after its published bytes, manifest, SQLite catalog, and
  signed-index entry pass the verifier. Add candidate metadata to
  `tools/coverage/coverage_pipeline.py`, then generate the registry so the
  verifier can find published candidates:
  ```bash
  python tools/coverage/coverage_pipeline.py build
  ```
  Verify the published rows:
  ```bash
  python tools/coverage/verify_pack_artifacts.py \
    --update-registry \
    --report .artifacts/coverage-pack-verification-YYYY-MM-DD.md
  ```
  Passing rows receive a current verification date; failures become
  `declared-only` and the Coverage screen blocks downloads until a later
  verification succeeds. Then regenerate and gate the app registry:
  ```bash
  python tools/coverage/coverage_pipeline.py build
  python tools/coverage/coverage_pipeline.py gate
  python tools/coverage/coverage_pipeline.py matrix
  ```
   The gate also cross-checks the hand-maintained `Regions.kt`
   `US_STATES`/`STATE_BOUNDS` lists against the canonical state list, so
   the Kotlin registry cannot silently drift.
5. **Verify in-app** — `.github/workflows/emulator-smoke.yml` boots an
   Android API 36 emulator, installs a fresh debug build, exercises runtime
   permissions, background sync, Browse/Detail navigation, map rendering,
   Alerts, and opens the Coverage screen through in-app navigation. Registry
   completeness for all 50 states plus D.C. remains a separate data-gate
   concern; the emulator smoke does not claim to filter every state card.

## Repository layout

- `app/` — the Android app (Kotlin). The supported application and release
  build is Gradle (`./gradlew`); `.github/workflows/android-release.yml` is the
  only supported release path. `app/build_manual.sh` and its helper scripts are
  legacy local-development tooling for constrained environments, not release
  tooling.
- `harvest/` — Python tooling that builds the bundled statewide snapshot
  (`app/src/main/assets/places_seed.json`): ADPH county harvester, JCDH
  catalog enumerator, MCHD harvester, and the seed builder that merges them.
- `tools/` — Validation gates (pathData, seed dataset, canary completeness),
  geocoding tools, region pack tools, and Robolectric test suite.
- `docs/` — The 1.x audit, the 2.0 product blueprint, the Alabama / USA
  source research, and detailed dev update reports.
- `play/` — Google Play listing copy, graphical assets, privacy/Data safety
  worksheets, release artifact contract, and owner-only Console checklist.
- `CONTRIBUTING.md` — Build instructions, development guidelines, and how to
  add new data sources.
- `CHANGELOG.md` — Version history and release notes.
- `SECURITY.md` — Security policy and vulnerability reporting guidelines.

## Data

All scores are public health-department records, republished as-is.
Inspection data belongs to the publishing agencies; Kyron's code is what
this repository licenses.

## License

MIT — see [LICENSE](LICENSE). The bundled Alabama starter catalog is checked
in under `app/src/main/assets/` and ships inside the APK.
