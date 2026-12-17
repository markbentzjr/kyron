# Nearby Score Insights Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Show scale-safe latest-score insights near the user and make the map's location control request and display an actual foreground device fix.

**Architecture:** Keep location permission UI in `MainActivity`; expose callback-based request and refresh methods to the retained map and home fragments. Add a pure nearby-score summarizer that groups local catalog entries by their source-native model, then render its summaries in Home with native Android views. Keep the map's initial data fit but remove the out-of-view prompt and the dock underline.

**Tech Stack:** Kotlin, Android Activity Result APIs, `LocationManager`, Robolectric/JUnit, existing XML layouts and osmdroid overlays.

**Spec:** `docs/superpowers/specs/2026-12-16-home-nearby-score-insights-design.md`

## Global Constraints

- Keep `minSdk = 29`, `compileSdk = 36`, `targetSdk = 36`, Java/Kotlin target 17.
- Request only foreground `ACCESS_FINE_LOCATION` and `ACCESS_COARSE_LOCATION`; approximate permission is sufficient.
- Do not change the saved alert-area center when centering the map on a device fix.
- Never average, rank, or graph raw numbers across different result models.
- Use only catalog data already installed on-device; do not imply nationwide data availability.
- Add no chart dependency.

## Review Focus

- A first denial must not send the user to Settings or create a retry loop; verify permission-state policy for first denial, rationale, and permanent denial.
- Coarse-only grants must use the network provider and still produce a visible location result; verify policy tests and API 37 emulator behavior.
- Missing/disabled providers or no fix must preserve the map viewport and use the saved-area fallback on Home; verify calculator/UI fallback tests and emulator behavior.
- Boundary-radius places and places without accepted coordinates must not leak into the nearby pool; verify exact distance-boundary fixtures.
- Penalty, mixed-model, unknown, and native outcomes must not produce misleading averages or ordering; verify model-specific fixtures.

---

### Task 1: Nearby score aggregation

**Files:**
- Create: `app/src/main/java/com/kyronapp/kyron/data/NearbyScoreInsights.kt`
- Create: `app/src/test/java/com/kyronapp/kyron/data/NearbyScoreInsightsTest.kt`

**Interfaces:**
- Consumes: `NearbyScoreInsights.Result(place: Place, model: String)`.
- Produces: `NearbyScoreInsights.summarize(results: List<Result>, centerLat: Double, centerLng: Double, radiusMiles: Double): List<Summary>`.
- `Summary(model: String, sampleCount: Int, average: Double?, best: Place?, worst: Place?, buckets: List<Bucket>, outcomes: List<Outcome>)`; `Bucket(label: String, count: Int)`; `Outcome(label: String, count: Int)`.

- [x] **Step 1: Write failing `score100UsesRadiusAndProducesAverageBestWorstAndBands` test**
  - Assert scores 95 and 85 inside a 10-mile radius produce average 90, best 95, worst 85, and bucket counts `95+ = 1`, `85–94 = 1`, `Below 85 = 0`.
  - Assert a place outside the radius and a place without accepted coordinates are excluded.
- [x] **Step 2: Add failing `penaltyScaleReversesBestWorst`, `differentModelsAreNotPooled`, and `nativeAndUnknownResultsAreNotAveraged` tests**
  - Penalty scores 4 and 29 produce average 16.5, best 4, worst 29, and counts `0–13 = 1`, `14–27 = 0`, `28+ = 1`.
  - A high-is-better score and a penalty score produce separate summaries.
  - Native outcomes have counts and no numeric average; unknown numeric scales become an unresolved count; `NO_SCORE` is not treated as zero.
- [x] **Step 3: Run `NearbyScoreInsightsTest` and verify the expected missing-symbol failure**
- [x] **Step 4: Implement `summarize` with an independently tested haversine distance calculation**
- [x] **Step 5: Run the focused tests, then the full Android unit-test suite**
  - Run: `./gradlew :app:testDebugUnitTest`
  - Expected: all tests pass.

### Task 2: Foreground device location flow

**Files:**
- Modify: `app/src/main/java/com/kyronapp/kyron/LocationPermissionPolicy.kt`
- Modify: `app/src/main/java/com/kyronapp/kyron/MainActivity.kt`
- Modify: `app/src/main/java/com/kyronapp/kyron/ui/MapFragment.kt`
- Modify: `app/src/main/res/values/strings.xml`
- Modify: `app/src/test/java/com/kyronapp/kyron/LocationPermissionPolicyTest.kt`

**Interfaces:**
- `MainActivity.requestDeviceLocation(onResult: (Location?) -> Unit)` handles a user-initiated permission request and returns a one-shot fix.
- `MainActivity.refreshDeviceLocation(onResult: (Location?) -> Unit)` fetches a fix only when permission is already granted; otherwise returns `null` without prompting.
- `LocationPermissionPolicy.shouldOpenSettings(askedBefore, shouldShowRationale)` separates first request, rationale, and permanent-denial handling.
- The current device location is cached only in the active `MainActivity`; the saved alert-area preference remains unchanged.

- [x] **Step 1: Write failing permission-policy tests**
  - First request with no rationale must not suggest Settings.
  - A prior denial with rationale must allow another request.
  - A prior denial without rationale must offer Settings.
  - Coarse-only remains usable and selects `NETWORK_PROVIDER`.
- [x] **Step 2: Run `LocationPermissionPolicyTest` and verify the new policy cases fail for the missing decision function**
- [x] **Step 3: Implement callback-based request/refresh in `MainActivity`**
  - On API 30+, use a one-shot `LocationManager.getCurrentLocation`.
  - On API 29, use a one-shot location request.
  - Do not write the device fix to `homeLat`/`homeLng`.
  - Offer Settings only after a prior denial where Android no longer shows rationale.
- [x] **Step 4: Wire the map crosshair to request a fix, center on it, and display a distinct device marker**
  - Keep the existing saved-area marker labeled as the alert-area center.
  - Remove the saved-area pulse so it is not mistaken for current device location.
  - If there is no fix, leave the viewport unchanged and show brief feedback.
- [x] **Step 5: Run focused unit tests and verify on the API 37 emulator**
  - With permission denied, tapping the crosshair displays the Android permission prompt.
  - Granting approximate location centers the map and shows the device marker.
  - Denial leaves the map in place; a subsequent permanent denial offers Settings.

### Task 3: Home nearby insights

**Files:**
- Modify: `app/src/main/java/com/kyronapp/kyron/ui/HomeFragment.kt`
- Modify: `app/src/main/res/layout/fragment_home.xml`
- Modify: `app/src/main/res/values/strings.xml`

**Interfaces:**
- Consumes: `NearbyScoreInsights.summarize` from Task 1 and `MainActivity.refreshDeviceLocation` from Task 2.
- Produces: a “Scores near you” section with a clearly labeled current-device or saved-area center, existing configured radius, scale-specific summary, distribution bars, and clickable best/worst results.

- [x] **Step 1: Add the insights section and resource strings**
  - Place it immediately after the current home statistics.
  - Include a location/radius label, grouped summary container, and honest empty-state text.
- [x] **Step 2: Bind live-location-or-saved-area results and model-separated summaries**
  - Home must not request permission automatically.
  - When permission is already granted, refresh once on Home resume.
  - Otherwise use `homeLat`, `homeLng`, and `radiusMiles`, labeling the saved area.
  - Replace the region-wide “Needs attention” block with nearby best/worst place rows; keep watched places, shortcuts, and the result-model explanation.
- [x] **Step 3: Run the full unit tests, `./gradlew :app:assembleDebug`, and inspect on the API 37 emulator**
  - Verify current-location and saved-area labels, average/best/worst, bars, empty pool, and clickable place rows.

### Task 4: Map empty-state and bottom-tab cleanup

**Files:**
- Create: `app/src/main/java/com/kyronapp/kyron/ui/MapEmptyStatePolicy.kt`
- Create: `app/src/test/java/com/kyronapp/kyron/ui/MapEmptyStatePolicyTest.kt`
- Modify: `app/src/main/java/com/kyronapp/kyron/ui/MapFragment.kt`
- Modify: `app/src/main/java/com/kyronapp/kyron/MainActivity.kt`
- Modify: `app/src/main/res/layout/activity_main.xml`
- Modify: `app/src/test/java/com/kyronapp/kyron/MainActivityIntentTest.kt`

**Interfaces:**
- Produces: `MapEmptyStatePolicy.shouldShowBrowseFallback(mappedCount: Int): Boolean`.

- [x] **Step 1: Write failing empty-state policy tests**
  - Any region with mapped records hides the outside-viewport card.
  - A region with no mapped records retains the Browse fallback.
- [x] **Step 2: Run `MapEmptyStatePolicyTest` and verify the missing policy fails**
- [x] **Step 3: Implement the policy and remove the mapped-but-outside-viewport card branch**
  - The one-time initial fit to mapped pins remains.
  - The unmapped-region “Open Browse” fallback remains.
- [x] **Step 4: Add a Robolectric navigation regression test**
  - Test name: `selectedTabUsesPillWithoutDockUnderline`.
  - Selecting Map preserves the selected state while the layout has no dock underline view.
- [x] **Step 5: Run the focused regression tests and verify the new tab test fails**
- [x] **Step 6: Remove the dock underline view and its positioning animation**
  - Preserve active pill background, text color, icon tint, and tab pop animation.
- [x] **Step 7: Run the policy/navigation tests, full unit tests, and `./gradlew :app:assembleDebug`**
  - Pan away from map pins: no “They're outside this view” card or “Show me” action appears.
  - Switch tabs: selected pill and green icon/text remain, with no underline.
