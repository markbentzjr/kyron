# Home and Map Polish

## Context

The Home nearby-insights card correctly shows model-separated averages,
best/worst scores, and distributions, but the full-size place placards make
the card tall on a phone. The map distinguishes the saved-area marker from
the live device marker by color, but provides no key. Its empty viewport
status also says that pins are outside the current view.

## Approaches

- Compact the Home result rows and add a small map key/status refinement.
  This preserves the existing Home-first insights flow and map while making
  the data easier to scan.
- Reorder or hide Home search/statistics to give insights more space. This
  reduces access to existing actions and doesn't address marker meaning.
- Move insights to a dedicated screen. This adds navigation and works against
  the request to make Home lead with nearby scores.

Chosen: compact Home first, then polish the map key/status. This follows the
approved "both in sequence" direction while keeping all current destinations
and data semantics.

## Design

### Home

- Keep the location/radius label, installed-data note, per-model summary,
  metric strip, distribution bars, and native outcome counts.
- Replace the large best/worst placards inside the nearby card with compact,
  two-line tappable rows. Each row retains the result value, place name,
  inspection date, and city, and continues to open the same place detail.
- Keep search, statistics, watched places, shortcuts, and the model
  explanation in their current order.
- Make no changes to nearby calculation, score scales, or location prompts.

### Map

- Add a compact key below the status pill, aligned to the upper left. It
  always identifies the green saved-area marker and identifies the blue
  device marker only while a valid current fix is displayed.
- When a mapped region has no pins in the viewport, show only the mapped
  place count and region in the status pill. Do not say the places are
  outside the view and do not add a card or action.
- Keep the empty-region Browse fallback, initial data fit, map controls,
  marker clustering, and location behavior unchanged.

### Constraints

- Use the existing Android views and drawables plus a named blue marker color
  matching the device marker; add no dependency.
- Preserve accessible labels and tap targets.
- Keep the key compact on narrow phones and avoid covering the map status,
  map controls, attribution, or place sheet.

## Acceptance Checks

- Both best/worst rows are compact, fully tappable, retain their date/city,
  and open the correct detail.
- Average, best, worst, and distribution remain visible and model-specific;
  native outcomes still have counts without numeric averages.
- The map key clearly distinguishes saved area from current device location,
  and does not claim a device marker exists when no fix is available.
- A mapped-but-empty viewport status contains only a count and region; there
  is no outside-view card or "Show me" action.
- An unmapped region still offers Browse.
- Existing focused tests, the full unit suite, debug assembly, and API 37
  emulator checks pass.
