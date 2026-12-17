# Home and Map Polish Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Make Home nearby insights faster to scan and clarify map marker meaning without changing the underlying data or location behavior.

**Architecture:** Keep nearby calculations and source-native summaries unchanged. Render compact clickable best/worst rows in Home. Add a small map legend bound to the saved-area and valid device markers, and format mapped-but-empty viewport status as a count only.

**Tech Stack:** Kotlin, Android XML/native views, Robolectric/JUnit, existing osmdroid map overlays.

**Spec:** `docs/superpowers/specs/2026-12-16-home-map-polish-design.md`

## Global Constraints

- Use existing Android views/drawables, `kyron_primary`, and the named `map_device_location` color; add no dependency.
- Preserve the installed-catalog-only nearby pool and jurisdiction-native result scales.
- Keep Home's location/radius labels, distribution bands, native outcome counts, and place-detail navigation.
- Keep foreground location permission behavior and the saved alert-area center unchanged.
- Do not restore a mapped-outside-viewport card or action; retain Browse for regions with no mapped places.

## Review Focus

- Long place names and city/date metadata must remain readable and tappable in compact rows; verify on the API 37 phone emulator.
- A missing or invalid current fix must not be labeled as a device marker; verify legend visibility on the API 37 emulator with permission denied and with approximate-only permission.
- An empty viewport in a mapped region must display only its count/region, while an unmapped region retains Browse; verify the policy test and emulator state.
- The legend must not cover the status pill, controls, attribution, or place sheet; inspect at the emulator's 360dp portrait width.
- Home average/best/worst and chart values must remain unchanged and model-specific; compare the current saved-area snapshot before and after the compact-row change.

---

### Task 1: Compact Home nearby place rows

**Files:**
- Modify: `app/src/main/java/com/kyronapp/kyron/ui/HomeFragment.kt`
- Create: `app/src/main/java/com/kyronapp/kyron/ui/NearbyPlaceRowContent.kt`
- Test: `app/src/test/java/com/kyronapp/kyron/ui/NearbyPlaceRowContentTest.kt`

**Interfaces:**
- Consumes: `NearbyScoreInsights.Summary` and the existing `Place` detail navigation.
- Produces: `NearbyPlaceRowContent.from(label: String, place: Place): NearbyPlaceRowContent`, with the rank, badge value, place name, and formatted date/city metadata used by the compact row.
- Produces: compact, two-line best/worst rows showing rank, result value, place name, inspection date, and city; tapping still calls `MainActivity.openPlace(place.id)`.

- [x] **Step 1: Write the failing nearby-row content test**
  - Test `contentKeepsRankBadgeNameAndInspectionMetadata`.
  - A 100-point Publix result dated `2026-11-12` in `homewood` produces `100`, `Publix #165 Grocery`, and `Nov 12, 2026 · Homewood`.
- [x] **Step 2: Run the content test and verify the missing helper fails**
- [x] **Step 3: Implement the content helper and compact nearby rows**
  - Keep the existing full-size `placeRow` for watched places.
  - Add a separate nearby-row builder used only by `addNearbyPlace`.
  - Use the existing Best/Worst labels and model-specific score color.
- [x] **Step 4: Verify the compact row visually on the API 37 emulator**
  - Both nearby rows are visible sooner on the 360dp portrait Home screen.
  - Long names do not overlap the score or affordance.
  - The row still opens the correct place detail; date and city remain present.
- [x] **Step 5: Run focused row-content and nearby-summary tests**
  - Run: `bash ./gradlew :app:testDebugUnitTest --tests com.kyronapp.kyron.ui.NearbyPlaceRowContentTest --tests com.kyronapp.kyron.data.NearbyScoreInsightsTest`
  - Expected: row metadata and all existing summary/scale-separation assertions pass.

### Task 2: Clarify map markers and empty viewport status

**Files:**
- Modify: `app/src/main/res/layout/fragment_map.xml`
- Modify: `app/src/main/res/values/colors.xml`
- Modify: `app/src/main/res/values/strings.xml`
- Modify: `app/src/main/java/com/kyronapp/kyron/ui/MapFragment.kt`
- Modify: `app/src/main/java/com/kyronapp/kyron/ui/MapEmptyStatePolicy.kt`
- Create: `app/src/main/java/com/kyronapp/kyron/ui/MapLocationPolicy.kt`
- Modify: `app/src/test/java/com/kyronapp/kyron/ui/MapEmptyStatePolicyTest.kt`
- Create: `app/src/test/java/com/kyronapp/kyron/ui/MapLocationPolicyTest.kt`
- Create: `app/src/test/java/com/kyronapp/kyron/ui/MapLocationLegendLayoutTest.kt`

**Interfaces:**
- Produces: `MapEmptyStatePolicy.mappedEmptyStatus(mappedCount: Int, regionName: String): String`.
- Produces: a map legend that always identifies the saved-area marker and identifies the device marker only when a valid fix is displayed.

- [x] **Step 1: Add a failing mapped-empty status test**
  - Test `mappedEmptyViewportStatusShowsOnlyCountAndRegion`.
  - `mappedEmptyStatus(41, "Alabama")` returns `41 places mapped in Alabama` and does not mention the viewport or an action.
- [x] **Step 2: Implement the count-only mapped-empty status**
  - Use it when the current viewport has no pins but the region has mapped places.
  - Leave the no-mapped-region Browse status/card behavior unchanged.
- [x] **Step 3: Write failing location-validity and legend-layout tests**
  - Test `locationIsUsableOnlyForFiniteInRangeCoordinates` with one valid coordinate and NaN/out-of-range values.
  - Test `legendNamesSavedAreaAndStartsWithoutDeviceFix` for both legend items and the initial hidden device key.
- [x] **Step 4: Add the marker legend and validity policy**
  - Place a compact legend below the map status pill, aligned to the upper left.
  - Always show the saved-area key; show the device key only for a valid current fix.
  - Hide the device key and remove its marker when the fix is absent or invalid.
- [x] **Step 5: Run focused map tests**
  - Run: `bash ./gradlew :app:testDebugUnitTest --tests com.kyronapp.kyron.ui.MapEmptyStatePolicyTest --tests com.kyronapp.kyron.ui.MapLocationPolicyTest --tests com.kyronapp.kyron.ui.MapLocationLegendLayoutTest`
  - Expected: count-only status, valid-coordinate policy, and legend layout assertions pass.
- [x] **Step 6: Run the full suite and debug build**
  - Run: `bash ./gradlew :app:testDebugUnitTest :app:assembleDebug`
  - Expected: all unit tests pass and the debug APK assembles.
- [x] **Step 7: Verify on the API 37 emulator**
  - With permission denied, Home uses the saved area and the map legend does not claim a device location.
  - With approximate permission and a fix, the blue device marker and legend appear alongside the saved-area marker.
  - Pan to a mapped-empty viewport: status shows only the count and region; no outside-view card/action appears.
  - The legend remains clear of the map status, place sheet, attribution, and map controls.

### Task 3: Make compact Home rows visibly actionable

**Files:**
- Modify: `app/src/main/java/com/kyronapp/kyron/ui/HomeFragment.kt`
- Modify: `app/src/main/java/com/kyronapp/kyron/ui/NearbyPlaceRowContent.kt`
- Modify: `app/src/test/java/com/kyronapp/kyron/ui/NearbyPlaceRowContentTest.kt`

**Interfaces:**
- Adds a tested trailing navigation affordance to compact nearby rows.
- Keeps the row tappable, preserves the score badge, and ellipsizes long names before the affordance.

- [x] **Step 1: Write the failing affordance-content assertion**
  - Test `contentIncludesTrailingNavigationAffordance`.
  - The compact row content exposes the approved trailing arrow.
- [x] **Step 2: Render the trailing navigation affordance**
  - Use a fixed-width trailing slot so long place names continue to ellipsize.
  - Preserve the score color, click-through, and row height.
- [x] **Step 3: Run focused tests, full verification, and emulator review**
  - Run focused `NearbyPlaceRowContentTest` and `NearbyScoreInsightsTest`, then `:app:testDebugUnitTest :app:assembleDebug`.
  - On API 37 at 360dp, confirm best/worst rows show the arrow without colliding with long names or scores.
