# Kyron - Draft Store Listing

This is a working copy, not a Play Console submission. The package currently
builds as version `2.4.0` / code `13`; confirm the Play Console version and
choose an unused, increasing version code before release.

## App Details

- **App name:** Kyron: Restaurant Inspections
- **Package name:** `com.kyronapp.kyron`
- **Proposed category:** Food & Drink
- **Price:** Free; no in-app billing product is declared in the app build

## Short Description

Official restaurant inspection results, source-specific scores and alerts.

## Full Description

Kyron helps you browse publicly available restaurant and food-store inspection
records from participating state and local health departments.

Coverage lists all 50 U.S. states and Washington, D.C., but a registry entry
does not mean inspection data is integrated. Alabama data ships with the app.
Other jurisdictions are shown as verified region-pack downloads, official
source links, or not-yet-integrated statuses according to their current data
state.

Kyron presents records in the publishing jurisdiction's own format. A source
may publish a numeric score, grade, outcome, disposition, or violation details;
fields that a source does not publish are not invented. Inspection dates and
source attribution are shown where available.

Browse and search available places, view map pins for addresses verified
against U.S. Census Bureau address data, and set alerts for favorite places or
supported areas. Places without a verified address remain available in Browse
without a map pin. Internet access is needed for refreshes, region-pack
downloads, and map tiles. Saved preferences and alert data are stored locally
and may be included in Android backup when that device feature is enabled.

Kyron does not require sign-in and is not affiliated with a government agency.
Inspection data can be incomplete or delayed; consult the publishing agency
for current official information.

## Release Notes

Not finalized. Do not submit until the owner confirms the release version,
reviews this copy, and verifies that the notes match the signed candidate.

## Internal Data Safety and Asset Review

- The app makes HTTPS requests to official inspection-data and region-pack
  hosts. Map tiles use ArcGIS and OpenStreetMap endpoints. The Directions
  action can open Google Maps with a place query.
- Android backup rules include `kyron_user.db` and `kyron_prefs.xml` when
  device backup is enabled. Optional location is used for local map/area setup;
  map tile requests expose the viewed tile coordinates to the map provider.
- These facts require owner review against the current Play Data Safety form.
  Do not reuse earlier "zero data collection" or "no third-party traffic"
  statements.
- No public privacy-policy URL, final Play screenshots, or feature graphic was
  found in the repository. Add and verify them before submission.
