# Kyron Privacy Policy

**Effective date:** 2026-12-31
**App:** Kyron (`com.kyronapp.kyron`)

Kyron is a free app for browsing public restaurant and food-store inspection records. This policy explains what the app stores on your device, what network requests it makes, and what choices you have.

## Summary

- Kyron does not require an account or sign-in.
- Kyron does not operate a developer server that receives your profile, favorites, alert rules, or location.
- Kyron does not include advertising or analytics SDKs and does not collect advertising identifiers.
- Favorites, alert rules, optional profile information, and saved-area settings are stored locally on your device.
- The app uses the internet to retrieve public inspection data, region packs, and map tiles. Those providers can see the requests needed to provide that data and standard connection metadata such as an IP address.
- Android backup or a user-initiated backup export can copy local app data off the device under the destination provider's terms. Kyron's developer cannot access that copy.

## Information stored on your device

Kyron stores the following information locally so app features work:

- Optional profile display name.
- Favorite or watched place IDs.
- Alert rules, score thresholds, monitored counties, and alert inbox entries.
- Saved-area center coordinates, label, and radius.
- App preferences, sync timestamps, region-pack state, cached inspection data, and cached map tiles.

This information is kept in the app's local SQLite databases, preferences, files, and cache. It is not transmitted to a Kyron-operated server because Kyron does not operate one.

## Location information

Location access is optional. If you grant coarse or precise foreground location permission, Kyron can use the location locally to center the map, show your position, calculate nearby inspection insights, or help choose coverage/alert areas. Kyron does not track location in the background and does not send your device location to a Kyron server.

Map tiles are requested by tile coordinates, not by sending a latitude/longitude fix as a separate query. If you center the map near your device location, the tile coordinates requested from the map provider can reveal the general area being viewed. Tile providers also receive standard connection metadata.

## Network requests and third-party services

Kyron makes HTTPS requests for these features:

- **Inspection sources:** Jefferson County Department of Health, Alabama Department of Public Health, and Mobile County Health Department endpoints. Refresh queries can include public-place names or county names needed to retrieve the records you follow or monitor.
- **Region packs:** GitHub release endpoints that host signed region-pack indexes, manifests, and data files.
- **Map tiles:** Esri World Light Gray Canvas tiles for the main map and OpenStreetMap tiles for place map thumbnails. Tile requests include tile coordinates and standard connection metadata.
- **Directions:** If you tap Directions, Kyron asks Android to open the restaurant's public address in an available map app. If no map app handles the request, a Google Maps search URL may be opened. This action is user initiated and concerns the restaurant's public address.
- **Sharing:** If you tap Share, Android's share sheet sends the restaurant result text only to the destination you choose.

Kyron does not control these third-party services. Their own privacy policies govern their handling of request logs and connection metadata.

## Android backup and user exports

When Android backup or device transfer is enabled on your phone, Kyron's backup rules allow the local user database and legacy preferences file to be included. This can include favorites, alert rules, inbox entries, optional profile information, and saved-area settings. Google or the device-transfer provider handles that backup under its own terms; Kyron's developer cannot access it.

You can also export a JSON backup from the Account tab to a destination you choose. Anyone who obtains that exported file can read the information in it, so keep it private. Importing a backup replaces or merges local rows according to their timestamps.

## Data retention and deletion

Local information remains on your device until you change it, clear Kyron's storage, uninstall Kyron, or overwrite it. You can remove favorites and alert rules inside the app. You can delete all local Kyron data from Android Settings or by uninstalling the app.

Kyron's developer does not hold a server-side copy of your local profile, favorites, alert rules, or device location, so there is no developer server-side copy to delete. Copies created by Android backup, device transfer, or a destination you choose for an exported backup are governed by that provider and must be deleted there.

Public inspection records displayed by Kyron remain controlled by the publishing health departments. Kyron does not alter the official record at its source.

## Security

Kyron uses HTTPS endpoints and disables cleartext network traffic in its application manifest. Release builds are distributed as signed Android packages. No system can be guaranteed to be completely secure, but Kyron is designed to minimize the user information that leaves your device.

## Children

Kyron is a general-audience reference app and is not directed at children. It does not require accounts or knowingly collect personal information from children.

## Changes to this policy

This policy may be updated as Kyron changes. The current source is maintained in the Kyron repository. Material changes should be reflected in app release notes before release.

## Contact

For privacy questions or requests, open an issue at https://github.com/markbentzjr/kyron/issues or use the private security-reporting route described in the repository's `SECURITY.md` when the report contains sensitive details. Do not include secrets, passwords, or unnecessary personal information in a public issue.
