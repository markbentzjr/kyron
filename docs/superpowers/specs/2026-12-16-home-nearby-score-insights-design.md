# Nearby Score Insights and Map Location

## Context

The map crosshair currently moves to the saved alert-area center or active
region center. It does not request location permission, and the map's pulse
overlay marks the saved center rather than the device. Home shows region-wide
counts and a region-wide attention list, but no pooled view of recent results
near the user.

## Goals

- Request foreground location only after a user action, accept approximate
  location, and show the actual device fix on the map.
- Show a useful nearby score snapshot on Home, with an explicit location/radius
  label and a saved-area fallback when a device fix is unavailable.
- Preserve jurisdiction-native score semantics. Never average incompatible
  numeric scales or turn native outcomes into fabricated scores.
- Remove the "They're outside this view" / "Show me" card, while retaining the
  one-time initial map fit and the Browse route for regions without mapped pins.
- Remove the dock underline while retaining the selected-tab pill and its
  active color treatment.

## User Experience

### Map location

- Tapping the map crosshair checks foreground coarse/fine permission and
  requests it if necessary. No background location permission is introduced.
- A successful one-shot location fix centers the map and displays a distinct
  device-location marker. It does not change the saved alert-area center.
- If permission is denied, the map stays where it is and gives a brief
  explanation. If permission is permanently denied, offer an app-settings
  action. Approximate permission remains sufficient.
- The map must not present the saved area pulse as the current device location.

### Home insights

- Add a "Scores near you" section immediately after the home statistics.
- Use the current device location when a permission-backed fix is available;
  otherwise use the saved alert-area center and its configured radius. Label
  which center is active. The default saved area is Downtown Birmingham with a
  10-mile radius.
- Do not prompt automatically on Home entry. The map crosshair is the
  user-triggered location-permission entry point; Home refreshes the device
  location only when permission has already been granted.
- Use each geocoded place's latest result in the configured radius. Exclude
  records without usable coordinates from the nearby pool.
- For a numeric result model, show the average, best result, worst result, and
  a horizontal distribution chart using that model's own bands. Best/worst
  place rows navigate to their details.
- Group results by the source-native result model. If nearby records use
  multiple scales, show separate groups. For nonnumeric models, show native
  outcome counts without an average. Do not compare raw scores across models.
- Replace the region-wide "Needs attention" list with the nearby best/worst
  rows; keep the watched-place list, shortcuts, and result-model explanation
  lower on the screen.
- This is a snapshot of latest results, not a historical trend chart.

### Empty and unavailable data

- If no geocoded results are within the radius, show a concise empty state and
  a Browse action. Do not display zero as an average or score.
- Keep official-coverage and pack availability distinctions; insights include
  only data actually installed in the local catalog.

### Bottom navigation

- Remove the separate sliding underline view and its positioning animation.
- Keep the selected tab's background pill, text color, icon tint, and existing
  selection animation.

## Data and Implementation Notes

- Reuse the existing `homeLat`, `homeLng`, and `radiusMiles` as the saved-area
  fallback without silently modifying the alert area when the map is located.
- Resolve each place's scale with `NationalCoverage.modelForPlace`.
- Extract nearby filtering and score aggregation into a pure, testable helper.
- Reuse existing result bands for `SCORE_100_HIGH` and `PENALTY_LOW`; preserve
  native outcome models as categorized counts.
- Use native Android layouts for horizontal chart bars; add no chart dependency.

## Acceptance Checks

- With location denied, tapping the map crosshair requests it and does not
  falsely mark the saved area as device location.
- Granting approximate or precise permission centers the map on the resulting
  device fix and shows the device marker.
- Denying permission keeps the current viewport; permanent denial offers
  Settings without a retry loop.
- Nearby summaries respect radius boundaries and compute best/worst direction
  correctly for higher-is-better and penalty scales.
- Mixed score models are summarized separately; unknown and native outcomes
  never enter a numeric average.
- Home fallback labels the saved area and its radius; an unavailable data pool
  has an honest empty state.
- The outside-view card/action no longer appears; Browse remains available for
  regions with no mapped pins.
- The dock underline is absent while active-tab highlighting remains.
