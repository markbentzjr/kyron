# Kyron Google Play Store Listing

**Status:** prepared for owner review; not submitted to Play Console.
**Locale:** en-US
**Last updated:** 2027-01-01 for Kyron 2.5.1 / version code 17.

## Store presence fields

- **App name:** Kyron
- **Package name:** `com.kyronapp.kyron`
- **Proposed category:** Food & Drink
- **Price:** Free
- **Ads:** No ads SDK or ad serving code is present in the app build.
- **In-app purchases:** None declared or implemented.
- **Contact email:** owner must enter the Play developer account's public support email in Play Console.
- **Website:** https://github.com/markbentzjr/kyron
- **Privacy policy URL:** https://github.com/markbentzjr/kyron/blob/main/play/privacy-policy.md — valid only after this branch is merged; the owner must open it in a private browser session and confirm it is publicly reachable before submitting.

## Short description

Official restaurant inspection results, native scores, maps and alerts.

## Full description

Kyron helps you browse publicly available restaurant and food-store inspection records from participating state and local health departments.

Coverage lists all 50 U.S. states and Washington, D.C., but a registry entry does not mean inspection data is integrated. Alabama data ships with the app. Other jurisdictions are shown as verified region-pack downloads, official source links, or not-yet-integrated statuses according to their current data state.

Kyron presents records in the publishing jurisdiction's own format. A source may publish a numeric score, grade, outcome, disposition, or violation details; fields that a source does not publish are not invented. Inspection dates and source attribution are shown where available.

Browse and search available places, view map pins for addresses verified against U.S. Census Bureau address data, and set alerts for favorite places or supported areas. Places without a verified address remain available in Browse without a map pin. Internet access is needed for refreshes, region-pack downloads, and map tiles. Saved preferences and alert data are stored locally and may be included in Android backup when that device feature is enabled.

Kyron does not require sign-in and is not affiliated with a government agency. Inspection data can be incomplete or delayed; consult the publishing agency for current official information.

## Play release notes source

Use `play/release-notes.txt` for the Play Console "What's new" field. GitHub release notes are generated from `CHANGELOG.md` by `tools/release_metadata.py`; the two are intentionally aligned but not identical because Play imposes a shorter practical length.

## Graphic asset inventory

All files are in `play/assets/`:

| Play use | File | Dimensions |
| --- | --- | --- |
| High-res icon | `play-icon-512.png` | 512 x 512 PNG |
| Feature graphic | `feature-graphic-1024x500.png` | 1024 x 500 PNG |
| Phone screenshot 1 | `phone-01-home.png` | 1080 x 2400 PNG |
| Phone screenshot 2 | `phone-02-browse.png` | 1080 x 2400 PNG |
| Phone screenshot 3 | `phone-03-detail.png` | 1080 x 2400 PNG |
| Phone screenshot 4 | `phone-04-coverage.png` | 1080 x 2400 PNG |
| Phone screenshot 5 | `phone-05-map.png` | 1080 x 2400 PNG |

These assets match the current Kyron visual design and honest coverage language. They are prepared listing graphics, not evidence of a Play pre-launch test. If the UI, bundled-place counts, coverage states, or inspection examples change before submission, replace the affected screenshots with fresh device captures at the same dimensions.

## Suggested screenshot captions for reviewer reference

Google Play does not provide a separate caption field for phone screenshots. Use this order so the listing explains the core flow:

1. Home — nearby score summary and search.
2. Browse — native score bands, filters and source attribution.
3. Detail — inspection result, date, source, watch and directions actions.
4. Coverage — honest state-by-state integration status and pack downloads.
5. Map — verified-address pins, clustering and saved-area marker.
