# Kyron Merged Manifest and Permissions Audit

**Audit date:** 2027-01-01
**Candidate:** Kyron 2.5.1 / version code 17 / `com.kyronapp.kyron`
**Inputs:** `app/src/main/AndroidManifest.xml`, Gradle merged release manifest, release dependency inventory, and Kotlin source references.

This is a release-readiness audit, not a claim that every future dependency update will behave identically. The release workflow regenerates the merged manifest and machine-readable artifact report for the exact AAB it produces.

## Package and platform metadata

| Item | Audited value |
| --- | --- |
| Package ID | `com.kyronapp.kyron` |
| Version | 2.5.1 / version code 17 |
| Minimum SDK | 29 |
| Target SDK | 36 |
| Compile SDK | 36 |
| Cleartext traffic | Disabled (`android:usesCleartextTraffic="false"`) |
| Backup | Enabled, explicitly scoped to the local user store and legacy preferences file |

## Merged permission inventory

The merged release manifest contains these permission declarations:

| Permission | Source/purpose observed | Release judgment |
| --- | --- | --- |
| `android.permission.INTERNET` | Inspection sync, region-pack downloads, map tiles | Necessary for core online refresh/download/map behavior. |
| `android.permission.ACCESS_NETWORK_STATE` | WorkManager `NetworkType.CONNECTED` constraint for periodic sync | Necessary for constrained background sync. |
| `android.permission.POST_NOTIFICATIONS` | Optional inspection alerts on Android 13+ | Optional runtime permission; app remains usable when denied. |
| `android.permission.ACCESS_COARSE_LOCATION` | Approximate device location for map centering/nearby insights/coverage assistance | Optional foreground runtime permission. |
| `android.permission.ACCESS_FINE_LOCATION` | Precise device location for the same foreground features when granted | Optional foreground runtime permission; coarse-only operation is supported. No background location permission is declared. |
| `android.permission.WAKE_LOCK` | Also merged by WorkManager | Needed by WorkManager's background execution implementation. |
| `android.permission.RECEIVE_BOOT_COMPLETED` | Also merged by WorkManager | Needed so WorkManager can reschedule periodic sync after reboot/time changes. |
| `android.permission.FOREGROUND_SERVICE` | Merged by WorkManager | Present in the merged manifest, but `SyncWorker` does not call `setForeground`; no foreground-service type is declared or used. Keep this fact available for Play declarations. |
| `com.kyronapp.kyron.DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION` | AndroidX-generated signature-level self permission | Not a user-facing data permission; used to protect dynamic receivers. |

No SMS, contacts, microphone, camera, storage/media, phone, advertising-ID, health, exact-alarm, or background-location permission is declared.

## Exported component review

Application components declared directly by Kyron:

| Component | Exported? | Review |
| --- | --- | --- |
| `com.kyronapp.kyron.MainActivity` | Yes | Launcher-only intent filter (`MAIN` / `LAUNCHER`); expected public entry point. |
| `com.kyronapp.kyron.ui.DetailActivity` | No | Internal detail screen. |
| `com.kyronapp.kyron.ui.CoverageActivity` | No | Internal coverage screen. |
| `com.kyronapp.kyron.ui.AlertsActivity` | No | Internal alerts screen. |

Merged library components include AndroidX startup, Room, ProfileInstaller, and WorkManager services/receivers. The externally visible WorkManager `SystemJobService` requires `android.permission.BIND_JOB_SERVICE`; WorkManager diagnostics and ProfileInstaller receivers require `android.permission.DUMP`. These are normal library protection mechanisms. The audit found no unprotected exported Kyron activity, service, receiver, or provider beyond the launcher activity.

## Backup and data-extraction rules

`backup_rules.xml` and `data_extraction_rules.xml` intentionally include only:

- database `kyron_user.db`
- shared preference file `kyron_prefs.xml`

The public inspection catalog is not included. The included user store can contain favorites, alert rules, inbox entries, optional profile name, saved-area coordinates/label/radius, and timestamps. This behavior is disclosed in `play/privacy-policy.md` and analyzed in `play/data-safety.md`.

## Network behavior relevant to permissions

- Inspection sync uses HTTPS requests to public health-department endpoints.
- Region packs use GitHub release-hosted manifest/data URLs and are checked before installation by the app.
- Main-map tiles use Esri; detail thumbnails use OpenStreetMap.
- Directions is a user-initiated external action with a restaurant's public address.
- No analytics, ads, or crash-reporting endpoint was found in source or the release dependency inventory.

## Release verification hook

`tools/verify_release_artifacts.py` records the exact permission sets and exported/non-exported component names extracted from the signed release APK/AAB. The workflow fails if APK and AAB metadata diverge or if package ID, version code/name, minimum SDK, or target SDK do not match the release metadata. The exact expected permission set is pinned in the release workflow so dependency updates cannot add a permission silently.
