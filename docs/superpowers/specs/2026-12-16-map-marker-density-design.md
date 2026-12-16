# Map Marker Density Design

**Intent:** Keep restaurant score markers readable and tappable in dense map areas without changing the shared browse filters or result semantics.

**Goals:** Cluster markers based on their actual distance on the screen; let clusters separate naturally as the user zooms; keep cluster taps as a zoom-in action; use real place coordinates only.

**Non-goals:** Add spiderfy gestures or a new member-picker sheet, alter score colors, or hide/modify source inspection results. Use an accessible dialog only when members occupy the same screen point or the map cannot zoom further.

**Constraints:** The map already uses osmdroid and count badges. Issue `markbentzjr/kyron#14` explicitly accepts screen-space-aware clustering. Place IDs are stable and unique, and only mapped places reach the pin renderer.

## Approaches

- **Projected screen-distance clustering (chosen):** Project visible place coordinates through the map projection, group points closer than a minimum spacing, and keep the existing cluster badge/tap-to-zoom interaction. This adapts to zoom and latitude and needs no new UI controls.
- **Fixed geographic grid:** Keep grouping by latitude/longitude cells. It is inexpensive but screen distances vary with zoom and Mercator latitude, so markers can still overlap.
- **Spiderfy or member picker:** Expand overlapping places into a fan or a new list. It can expose dense groups immediately, but changes the interaction model and adds custom hit targets beyond the requested behavior.

## Design

Use a deterministic spatial-neighbor grouping over projected pixel coordinates. Keep each multi-place group anchored to one of its actual members rather than inventing an averaged restaurant location. Render single-member groups as the existing score pill and multi-member groups as the existing count badge. A cluster tap zooms in while members can still separate. If the members occupy the same screen point or the map reaches maximum zoom, show a sorted, accessible member list that opens the existing place card. Keep the existing overlay cap and model-aware worst-result cluster color.

The spacing threshold is at least 176 screen pixels or 56 dp, whichever is larger, to account for the current fixed-pixel pill artwork and the selected-pin halo.

## Verification

Unit tests cover nearby points grouping, distant points remaining independent, deterministic output when input order changes, and the member-list fallback for unseparable clusters. The Android smoke flow checks dense and sparse map views and cluster-to-pin drill-down.
