# Security Policy

## Supported Versions

Kyron does not publish a formal security-support window. The current source
configuration is version `2.5.2`; verify the latest published release before
installing and keep the app updated. Older versions have no support guarantee.

## Reporting a Vulnerability

If you discover a security vulnerability in Kyron, please report it responsibly.

**Do not open a public issue with vulnerability details.** Use GitHub's private
vulnerability reporting for `markbentzjr/kyron` if it is enabled. Otherwise,
contact the maintainer through their GitHub profile without posting details
publicly.

### How to Report

Include:
- A description of the vulnerability
- Steps to reproduce the issue
- Potential impact assessment
- Any suggested fixes (if known)

No response-time commitment is published.

### What to Expect

- The maintainer may acknowledge receipt and coordinate follow-up
- The maintainer will validate the vulnerability
- A fix will be developed and tested
- A security advisory will be published
- Credit will be given to the reporter (if desired)

## Security Guidelines for Contributors

### Never Commit Secrets

- **API keys:** Never commit API keys, tokens, or credentials to the repository
- **Passwords:** Never hardcode passwords or authentication credentials
- **Certificates:** Never commit signing certificates or private keys

### Input Validation

- **External data:** All data from health department sources must be validated
- **User input:** Sanitize all user input before processing
- **URL parameters:** Validate and sanitize any URL parameters

### Data Handling

- **User data:** Keep favorites, alert rules, and preferences local unless a user explicitly exports them
- **Sensitive logs:** Redact sensitive information from logs and error messages
- **Local storage:** User data is stored in an app database and preferences. Android backup rules include the user database and preferences when device backup is enabled.

### Network Security

- **HTTPS only:** All network requests must use HTTPS
- **Certificate pinning:** Consider certificate pinning for critical endpoints
- **TLS verification:** Never disable TLS verification

### Dependencies

- **Review licenses:** Ensure all dependencies have compatible licenses
- **Update regularly:** Keep dependencies updated for security patches
- **Audit dependencies:** Periodically audit dependency security

## Current Security Practices

### Free/Open-Source Requirements

The current app source has these observable properties:

1. **No mandatory accounts:** All features work without sign-up
2. **No ads or analytics SDK found:** This is a source/dependency review, not a guarantee about third-party network logs
3. **Local user store:** Favorites, alert rules, and preferences are stored locally; Android backup may transfer included data when enabled
4. **Network requests:** The app retrieves public inspection data and region packs and requests map tiles
5. **External directions:** The Directions action can open Google Maps with a place query

### API Key Policy

- **No embedded keys:** Production builds contain no API keys
- **Pipeline-only keys:** Geocoding keys are used only in the data pipeline, not in the app
- **User-provided keys:** If future features require keys, users provide them explicitly

### Data Sources

- **Official sources only:** Data comes from official health department websites
- **Read-only access:** No modification of source data
- App network requests also include region-pack hosts and map-tile providers
- Source-specific pacing and availability vary; do not treat pipeline limits as a guarantee for every app request

### Android Permissions

Current permissions (from AndroidManifest.xml):
- `INTERNET` - Fetching health department data
- `ACCESS_NETWORK_STATE` - Checking connectivity
- `POST_NOTIFICATIONS` - Alert notifications
- `ACCESS_COARSE_LOCATION` / `ACCESS_FINE_LOCATION` - Optional map centering, area-alert setup, and coverage suggestions
- `WAKE_LOCK` - Background sync
- `RECEIVE_BOOT_COMPLETED` - Sync scheduling
- `FOREGROUND_SERVICE` - Present in the merged WorkManager manifest; current app workers do not call `setForeground`

Location and notification access are optional at runtime. The repository now
contains a proposed privacy policy and evidence-backed Play Data safety
worksheet under `play/`; they become effective only after owner review, merge,
and public publication. The owner must still confirm permissions, backup
behavior, source requests, map tiles, and external directions before Play
submission.

### Data Storage

- **SQLite catalog:** Local database of places and inspections
- **User preferences:** Stored in SharedPreferences
- **User store:** Separate database for favorites, alerts, and user data
- **Backup rules:** Configured via `backup_rules.xml` and `data_extraction_rules.xml`

### Data Validation Gates

The build pipeline includes automated gates that prevent data quality issues:
- **Vector pathData validation:** Prevents malformed drawable crashes
- **Seed dataset validation:** Ensures all scores have valid place data
- **Canary completeness:** Verifies known establishments are present

## Known Security Considerations

### Web Scraping

Kyron scrapes public health department websites. This approach:
- Relies on page structure remaining stable
- Could break if sources change their formats
- Is covered by local adapter tests where fixtures are available; this is not a guarantee that every source is monitored continuously

### Current Third-Party Requests

The app requests public inspection data and region packs over HTTPS. Map tiles
are requested from ArcGIS and OpenStreetMap endpoints. Tapping Directions can
open Google Maps with a place query. Map providers receive the requested tile
coordinates and standard connection metadata. Optional location is used for
local map/area setup; review its relationship to map requests in any Play Data
Safety declaration.

### Third-Party Libraries

Current dependencies include:
- AndroidX libraries (official Android components)
- OkHttp (networking)
- Jsoup (HTML parsing)
- osmdroid (OpenStreetMap maps)
- Kotlin coroutines

All are from reputable sources with active maintenance.

## Security Update Process

When a security vulnerability is fixed:

1. **Develop fix:** Create a fix branch with the security patch
2. **Test thoroughly:** Run full test suite and validation gates
3. **Update changelog:** Document the security fix (without exposing the vulnerability)
4. **Release update:** Publish a new version with the fix
5. **Security advisory:** Publish a security advisory if the issue is public
6. **Coordinate disclosure:** If coordinated disclosure is in progress, follow agreed timeline

## Reaching the Maintainer

For security-related questions, use the private vulnerability reporting
channel described above when available. Do not include sensitive details in a
public issue.

For general security discussions or improvements, please open an issue with the "security" label.
