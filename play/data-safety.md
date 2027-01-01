# Kyron Data Safety Worksheet

**Audit date:** 2027-01-01
**Candidate:** Kyron 2.5.1 / version code 17 / `com.kyronapp.kyron`
**Status:** prepared for owner review; nothing has been entered in Play Console.

This worksheet maps the app's observed behavior to Google Play's Data safety form. The owner remains responsible for the final legal/policy answers in Play Console.

## Authoritative policy references

Accessed 2027-01-01:

- [Provide information for Google Play's Data safety section](https://support.google.com/googleplay/android-developer/answer/10787469?hl=en) — defines collection as transmitting user data off the device, includes SDK/library traffic, excludes purely on-device processing, and defines sharing, service-provider and user-initiated exceptions.
- [Google Play User Data policy](https://support.google.com/googleplay/android-developer/answer/10144311?hl=en) — requires a complete, accurate Data safety section consistent with the privacy policy, including SDK behavior.
- [Prepare your app for review](https://support.google.com/googleplay/android-developer/answer/9859455) — Play Console requires a public privacy policy link, ads declaration, app-access instructions, target audience/content information, sensitive-permission declarations where applicable, content rating, and Data safety answers.

## Evidence inputs

- Source manifest: `app/src/main/AndroidManifest.xml`
- Merged release manifest: generated at `app/build/intermediates/merged_manifest/release/processReleaseMainManifest/AndroidManifest.xml`
- Release dependency inventory: `app/build/outputs/sdk-dependencies/release/sdkDependencies.txt`
- Runtime behavior reviewed in `MainActivity.kt`, `KyronApplication.kt`, `SyncEngine.kt`, `PackManager.kt`, `MapFragment.kt`, `MapThumbLoader.kt`, `DetailActivity.kt`, `UserStore.kt`, `Prefs.kt`, and `Backup.kt`
- Backup rules: `app/src/main/res/xml/backup_rules.xml` and `app/src/main/res/xml/data_extraction_rules.xml`
- Network endpoints identified in source: public inspection hosts, GitHub release pack hosts, Esri tile host, OpenStreetMap tile host, and a user-initiated Google Maps directions fallback

## Facts established by the audit

1. Kyron has no account system and no Kyron-operated backend server.
2. No ads, analytics, crash-reporting, or advertising-identifier SDK is declared in `app/build.gradle.kts` or visible in the release dependency inventory.
3. Optional profile name, favorites/watch choices, alert rules, monitored counties, saved-area center/label/radius, inbox entries, sync timestamps, and settings are stored locally in `kyron_user.db` / preferences.
4. Android backup and device-transfer rules intentionally include `kyron_user.db` and `kyron_prefs.xml` when the user has enabled that Android feature. The catalog database is excluded.
5. The Account tab lets the user export the same user-store data as a JSON file to a destination the user chooses.
6. Foreground coarse/precise location is optional. The location fix is used locally for the map, nearby insights, and coverage/area setup. No code sends the latitude/longitude fix to a Kyron server.
7. The main map requests Esri tiles and detail thumbnails request OpenStreetMap tiles. Tile requests necessarily include tile x/y/z coordinates and normal connection metadata. If the user centers the map on or near the device location, tile coordinates can reveal the map area being viewed even though the exact location fix is not sent as a separate parameter.
8. Sync requests to official health-data sources can include county names and public-place names needed to refresh monitored counties or watched places. Those query parameters can indirectly reflect user watch/area choices, but no user ID, profile name, device ID, or explicit favorites list is sent.
9. Directions is user initiated and opens the public restaurant address in a map application or Google Maps fallback. Share is user initiated and uses the Android share sheet.
10. All application network endpoints in source use HTTPS; the manifest sets `usesCleartextTraffic="false"`.

## Recommended conservative form answers

Use these unless the owner obtains contrary legal advice. They intentionally avoid repeating the older unsupported claim that Kyron has no third-party network traffic.

| Form area | Recommended answer | Basis |
| --- | --- | --- |
| Does the app collect or share user data? | **Yes — collect; no independent sharing** | Network requests needed for app functionality can expose approximate map viewport/query choices to service endpoints. Kyron does not sell data, broker data, or send data for ads/analytics. |
| Data encrypted in transit | **Yes** | Source endpoints are HTTPS and cleartext traffic is disabled. |
| Deletion request mechanism | **Do not claim a server-side deletion mechanism** | Kyron has no developer server-side user data to delete. Explain in the privacy policy that users directly control local data and can delete it through app controls/Android storage/uninstall; backup/export copies must be deleted at the user-selected provider. |
| Approximate location | **Collected; optional; app functionality** | Tile/viewport requests can reveal the approximate area being viewed. Location permission itself is optional and foreground-only. Do not claim precise-location collection unless the owner determines tile zoom/viewport data is precise enough in the actual usage pattern. |
| Precise location | **No** | The exact foreground location fix is not transmitted as a latitude/longitude parameter and no background tracking exists. |
| App activity → Other actions | **Collected; optional; app functionality and personalization** | Watch/monitored-area choices can be indirectly reflected in public-place-name or county sync queries. Users can use the app without watching places or changing area defaults. |
| Personal info, messages, photos/videos, files/docs, contacts, financial info, health/fitness, web browsing, crash logs, diagnostics, device or other IDs | **No** | No evidence of collection or transmission in source/dependency review. Optional profile name and backup export remain local/user-controlled; no crash-reporting or analytics SDK is present. |
| Data shared with third parties | **No sharing purposes selected** | Third-party endpoints receive only the requests necessary to provide public data or map tiles. User-initiated Directions/Share/backup export fall under user-directed actions. If counsel does not accept the service-provider/user-initiated analysis for map tiles or source queries, move the same two data types to "shared for app functionality" rather than hiding the behavior. |

## Implementation notes for the Console form

- Mark both declared data types optional: the app remains usable without location permission, favorites, or custom area rules.
- Do not select analytics, advertising/marketing, account management, fraud prevention, or developer communications purposes.
- If the owner chooses the stricter interpretation discussed above, answer "collected and shared" for approximate location and other actions with only app functionality selected. Do **not** answer "no data collected" while the privacy policy describes tile/query traffic.
- Keep the privacy policy and this worksheet synchronized with any future backend, crash reporting, analytics, account, advertising, or tile-provider change.

## Remaining owner judgment

Google's definitions are broader than ordinary speech: "collected" can include data transmitted off the device even when the developer never receives it. The exact treatment of quantized map-tile coordinates and public-source query parameters is a policy judgment the owner must confirm. The implementation facts above are the auditable basis for that judgment.
