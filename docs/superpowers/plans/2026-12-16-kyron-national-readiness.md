# Kyron National Coverage and Release Readiness Implementation Plan

> **For agentic workers:** Use the native in-session execution path. Work through each task as a vertical test-and-implementation slice.

**Goal:** Preserve verified nationwide data, prevent map marker collisions, and produce a truthful Android API 36 Play release candidate while advancing the existing state data work.

**Architecture:** Keep the curated state/source registry and signed-pack verification model. The checked-in registry is the app contract; generated matrix data must agree with it, and no state becomes downloadable without a verified hosted artifact. Map markers use projected screen-space proximity so clustering responds to viewport density rather than state latitude/longitude.

**Tech Stack:** Kotlin, Android Views, osmdroid, Gradle, Python 3, GitHub Actions.

**Spec:** GitHub issues `markbentzjr/kyron#13` through `#18`, plus the user's request to merge current `main`, finish the branch, expand verified state data, fix map and user-facing problems, and prepare a Google Play release.

## Global Constraints

- Represent exactly 50 states plus D.C.; do not claim inspection data coverage from a state listing alone.
- Preserve official source result models and provenance; never synthesize inspection scores or restaurant coordinates.
- Only verified, reachable, checksum-matched pack artifacts may be labeled downloadable.
- Keep the Android minimum SDK at 29 and target API 36 for new Play submissions.
- Do not push, publish data packs, upload an AAB, or perform Play Console actions.
- Preserve `harvest/sfi/ndwy_fetch.log` and existing ignored harvest data.

## Review Focus

- `coverage_pipeline.py build` must not downgrade pack metadata promoted by the artifact verifier.
- Partial source harvests must never be represented as statewide downloadable coverage.
- Dense or geographically coincident pins must remain readable and selectable after clustering.
- API 36 edge-to-edge and large-screen behavior must not obscure primary controls or content.
- Release readiness documentation must describe verified local artifacts and owner-only steps separately.

---

### Task 1: Keep registry, generated matrix, and pack verification consistent

**Files:**
- Modify: `tools/coverage/coverage_pipeline.py`
- Modify: `tools/coverage/promote_regions.py`
- Modify: `docs/Kyron-National-Coverage-Matrix.md`
- Test: `tools/coverage/test_coverage_pipeline.py`

**Interfaces:**
- `registry()` returns all 51 jurisdiction rows without discarding verified pack state already recorded in the checked-in asset.
- `render_matrix_text(payload)` returns deterministic Markdown for the supplied registry.
- `check_matrix(payload)` reports whether the checked-in matrix matches the generated text.

- [ ] Write a failing test proving verified pack metadata survives a registry build.
- [ ] Write a failing test proving the matrix check detects stale generated content.
- [ ] Run the Python unit tests and coverage gate to establish the failures.
- [ ] Implement metadata preservation and deterministic matrix validation.
- [ ] Regenerate the matrix from the current registry asset and verify all 50 state entries plus D.C.

### Task 2: Cluster map markers by projected screen-space distance

**Files:**
- Create: `app/src/main/java/com/kyronapp/kyron/ui/MapMarkerClusterer.kt`
- Modify: `app/src/main/java/com/kyronapp/kyron/ui/MapFragment.kt`
- Test: `app/src/test/java/com/kyronapp/kyron/ui/MapMarkerClustererTest.kt`

**Interfaces:**
- `MapMarkerClusterer.cluster(points, minSpacingPx)` accepts projected points and returns deterministic groups with a representative point and members.
- `MapFragment.render` projects visible places through osmdroid, renders singletons as place pins, and renders multi-place groups as count markers.

- [ ] Write failing tests for nearby points clustering, separated points remaining separate, and deterministic group membership.
- [ ] Run the targeted JVM unit test and confirm it fails for the missing clusterer.
- [ ] Implement bounded spatial-neighbor grouping and integrate it into map rendering.
- [ ] Run targeted tests and the Android emulator smoke flow; verify map pins remain tappable.

### Task 3: Advance verified North Dakota and Wyoming pack work

**Files:**
- Review: `harvest/sfi/sfi_states.py`, `harvest/sfi/sfi_fetch.py`, `harvest/sfi/sfi_build.py`
- Modify only if validation succeeds: `tools/coverage/coverage_pipeline.py`, `.github/workflows/publish-state-packs.yml`

**Interfaces:**
- Existing SFI fetch and build commands remain the source adapter boundary.
- State metadata remains source-verified or staged-local until the signed hosted pack is independently verified.

- [ ] Check existing harvest completion markers and QA reports without modifying the preserved user log.
- [ ] Resume only missing official-source fetch windows when the adapter's own completion data shows work remains.
- [ ] Build and validate local packs; record exclusions, location resolution, source-native result semantics, and date coverage.
- [ ] Do not promote either state to downloadable without a verified release artifact and signature.

### Task 4: Migrate and validate the Play release target

**Files:**
- Modify: `app/build.gradle.kts`
- Modify: `app/src/main/AndroidManifest.xml` only for verified API 36 compatibility fixes
- Modify: `.artifacts/release_readiness_report.artifact.md`
- Test: Gradle unit, debug, release-bundle, and emulator smoke tasks

**Interfaces:**
- Keep `minSdk = 29`; set `compileSdk` and `targetSdk` to 36.
- The existing environment-driven signing contract remains unchanged; no signing key enters source control.

- [ ] Review Android 15/16 target behavior changes relevant to current manifest, navigation, windows, permissions, and background work.
- [ ] Add or adjust regression coverage for any behavior found during that review.
- [ ] Set API 36 and build/test on an API 36-or-newer emulator.
- [ ] Update readiness documentation to separate verified build facts from Play Console owner actions.

### Task 5: Verify release workflow and owner handoff

**Files:**
- Review: `.github/workflows/android-release.yml`
- Review: `.github/workflows/release.yml`
- Review: `.artifacts/store_listing.artifact.md`, `SECURITY.md`, `INSTALL.md`

- [ ] Confirm release workflows produce the expected signed AAB only when upload-key secrets are configured.
- [ ] Verify package ID, version, target API, and signature on any locally built release artifact.
- [ ] Document missing owner-only prerequisites, including Play Console declarations, signing enrollment, listing submission, review, and rollout.
- [ ] Leave all upload, publication, and rollout actions to the owner.
