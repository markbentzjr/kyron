# Kyron Android and Google Play Release Readiness

**Audit date:** 2026-12-16
**Branch:** `main` (release tag `v2.4.2` at `576dcde`)
**Status:** v2.4.2 / version code 15 is published as a signed GitHub testing prerelease. It is not a Google Play release.

This report replaces an obsolete v2.0.0 readiness report. The `v2.4.1` workflow failed before release creation; `v2.4.2` succeeded after the keystore decoder was corrected. The release tag points at commit `576dcde` on `markbentzjr/kyron`. No Play upload or Play Console submission was performed.

## Verified Build Configuration

| Item | Verified value |
| :--- | :--- |
| Application ID | `com.kyronapp.kyron` |
| Version name / code | `2.4.2` / `15` |
| Minimum / compile / target SDK | `29` / `36` / `36` |
| Android Gradle Plugin | `8.10.1` |
| Gradle wrapper | `8.11.1` |
| Java/Kotlin target | `17` |

The release manifest has only the launcher activity exported. Internal detail, coverage, and alerts activities are explicitly non-exported. No orientation lock or custom back-handler was found. The app uses edge-to-edge on all four activities and applies system-bar/display-cutout insets while preserving existing root padding.

The merged manifest includes WorkManager's foreground-service support and
`FOREGROUND_SERVICE` permission, but the app's current worker does not call
`setForeground`. Include this permission in the owner's Play policy review.

## Verification Evidence

| Check | Result | Evidence |
| :--- | :--- | :--- |
| Android JVM tests | PASS | `:app:testDebugUnitTest`; 15 tests across 6 suites, 0 failures/errors |
| Debug APK build | PASS | `:app:assembleDebug`; installed and launched on the API 36 emulator |
| Release APK/AAB builds | PASS | `:app:assembleRelease :app:bundleRelease`; both local outputs are unsigned without configured key secrets |
| Android API 36 smoke | PASS, limited | `Fold7_Repro`: Home, Browse, Map, Coverage, Alerts, and Detail; portrait and landscape; map cluster zoom drill-down and edge insets checked. The location prompt accepted Approximate only, and the next use worked with coarse permission alone |
| Large-screen smoke | PASS, limited | API 35 tablet emulator at 2560x1600; first-run, home, and edge-to-edge layout checked. Content remained reachable, but layouts stretch across the full width and are not tablet-optimized |
| Coverage gate | PASS | `50 unique states + 1 D.C.; 70 unique sources; all vocabularies valid; Regions.kt canonical lists in lockstep` |
| Coverage/SFI/release Python tests | PASS | 25 tests, 0 failures; includes registry gate, SFI parsing/resume, keystore decoding, release guard, and checksum workflow tests |
| Release lint | NOT CLEAN | Gradle task exits 0 because `abortOnError = false`; lint reports 1 environment-local `PropertyEscape` error in ignored `local.properties`, 195 warnings, and 2 hints |

The first-run Android 13+ notification request previously appeared over the welcome dialog. It now waits until the welcome dialog is dismissed. A policy unit test and fresh-install smoke checks on API 36 and API 35 verify the sequence.

This is emulator and JVM verification only. No physical-device matrix, Play pre-launch report, accessibility audit, or signed internal-track test was run.

## Local Artifact Inventory

| Artifact | Path | Verification |
| :--- | :--- | :--- |
| Debug APK | `app/build/outputs/apk/debug/app-debug.apk` | Debuggable test artifact; not for distribution |
| Release AAB | `app/build/outputs/bundle/release/app-release.aab` | 6,230,094 bytes; SHA-256 `a73d4b72583e24991b53677e58a39e4b3d90d675df951efd55f48e345e5d14ad`; `jarsigner` reports unsigned |
| Release APK | `app/build/outputs/apk/release/app-release-unsigned.apk` | 14,645,008 bytes; SHA-256 `d548235f4812a7e6bfb9dfd3aefd9d5ba57d803b2da912a4f0943f8e7630eb8c`; `apksigner` reports missing signature manifest |

The release APK and AAB metadata confirm package `com.kyronapp.kyron`, version `2.4.2` / code `15`, min SDK `29`, compile SDK `36`, and target SDK `36`. Both release artifacts pass ZIP integrity checks but are unsigned because no signing variables are configured; the APK signer check fails as expected. The debug APK verifies with the Android debug certificate (SHA-256 `0dc47e364f6fe957d0aa92941ff9c31fac30cf23c525d3def5e09dbf092b7b00`). None is a production-signed Play upload. The cached standalone bundletool jar could not run because its protobuf runtime dependency was absent; Gradle's generated bundle manifest and APK metadata were inspected instead.

All four local release-signing variables (`KYRON_KEYSTORE`, `KYRON_KEYSTORE_PASSWORD`, `KYRON_KEY_ALIAS`, `KYRON_KEY_PASSWORD`) were unset. The app release signing configuration is environment-driven; no signing material is committed.

## Coverage and Data Claims

The registry and generated matrix identify all 50 states plus D.C. and distinguish registered sources from bundled, verified downloadable, staged-local, and unavailable/not-integrated data. Registry presence is not statewide data coverage. The coverage gate currently tracks 70 official sources. North Dakota and Wyoming local harvests remain staged and are not represented as downloadable. The preserved local fetch log was not changed.

The app makes HTTPS requests to official inspection-data and region-pack hosts. Map tiles use ArcGIS and OpenStreetMap endpoints, and the Directions action can open Google Maps with a place query. Android backup rules include `kyron_user.db` and `kyron_prefs.xml` when device backup is enabled. Optional location is used for local map/area setup. These are inputs for the owner's Play Data Safety review, not a completed declaration.

No public privacy-policy URL or completed Play Data Safety declaration was found in the repository. The prior claims of zero data collection and complete privacy compliance were not substantiated and are withdrawn.

## Published GitHub Testing Prerelease

- Release: [Kyron 2.4.2 (Testing)](https://github.com/markbentzjr/kyron/releases/tag/v2.4.2), published as a prerelease on 2026-12-16.
- CI: [Android release build run 49884304740](https://github.com/markbentzjr/kyron/actions/runs/49884304740) succeeded for tag `v2.4.2` at commit `576dcde`.
- APK: 14,653,156 bytes; SHA-256 `20eca5db9ba6c744bdd685f79ca46eef287d8b220998e4af019e27f192844983`.
- AAB: 6,291,417 bytes; SHA-256 `1dfdee0240c2abd9db67d46963b021d6d82ed02bc8398320de01e0240496f58f`.
- `SHA256SUMS` passed verification for both downloaded release assets; the sums-file SHA-256 is `9c5bffb92b015ea09e3f1bcc3b29c502781606c40dd769f5c7f25190520a5710`.
- `apksigner` verified the APK; `jarsigner` verified the AAB. Their signer fingerprints match at SHA-256 `ed12bdebd34472bd4417e595e369df9bd0839b63d063a3c618f673d38bb851db`. `jarsigner` also reported the upload certificate is self-signed and no timestamp is present; no Play pre-launch report was run.

## Workflow Findings

- `.github/workflows/android-release.yml` requires a `v*` tag ref and all four upload-key secrets, decodes raw-base64 or PEM-wrapped keystores, validates the configured alias with `keytool`, builds signed release APK/AAB artifacts, generates `SHA256SUMS`, and attaches all three assets to a **draft GitHub release**. Re-runs attempt uploads only to an existing draft; they never clobber existing assets or modify published releases, and duplicate asset names fail for owner review. Tests cover the decode formats, tag/secrets guard, checksum asset, and safe re-run behavior. The `v2.4.1` run ([49865538827](https://github.com/markbentzjr/kyron/actions/runs/49865538827)) failed under the old decoder; the `v2.4.2` run ([49884304740](https://github.com/markbentzjr/kyron/actions/runs/49884304740)) passed and its verified draft was published as a prerelease. The workflow does not upload to Google Play.
- `.github/workflows/release.yml` is a disabled legacy placeholder (`if: false`). Its notice directs maintainers to the current workflow; its old build/release jobs remain disabled. Do not use it for a current release.
- The canonical remote tag `v2.4.1` points at release-preparation commit `38692e0`; its failed workflow is retained for history. The `v2.4.2` release tag points at commit `576dcde`, which was pushed to canonical `main`. The `EMC-MB/kyron` fork rejected this account's push. Version code `15` still needs a Play Console availability check before any Play upload.

## Required Owner Actions

1. Gather tester feedback from the GitHub prerelease; the tag and assets are available at the release URL above.
2. Before Play, confirm the package, version code, and signing-key strategy in Play Console.
3. Publish and link a privacy policy, then complete Data Safety, foreground-service, content rating, target audience, ads, app-access, and other Play declarations from the actual network and Android-backup behavior.
4. Finalize the store listing and release notes, align `CHANGELOG.md` with the chosen version, and provide the required Play screenshots/graphics. The checked-in listing is a draft, not a verified submission package.
5. Build with the production upload key and verify the signed AAB, signer, package ID, version code, and target API before uploading.
6. Test that signed build on physical devices and a Play internal track, review the Play pre-launch report, and make rollout decisions.

No Play Console upload, submission, or rollout occurred.
