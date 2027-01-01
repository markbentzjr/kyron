# Release Notes Template

The tag-driven `android-release.yml` workflow generates draft GitHub release notes from `CHANGELOG.md` and attaches the versioned release evidence automatically. Use this template only when a maintainer needs to edit or reconstruct those notes for a specific version. Replace every bracketed placeholder and remove sections that do not apply.

---

## Kyron [VERSION] - [DATE]

### What's New

[Brief 1-2 sentence summary of this release]

### Installation

**Quick install:**
1. Download `Kyron-[VERSION]-release.apk` from the Assets section below
2. Install the APK on your Android device
3. Open Kyron and start browsing

The `Kyron-[VERSION]-release.aab` asset is the Google Play upload candidate, not a direct-install APK. Do not distribute local debug or manual-pipeline builds as release artifacts.

**For detailed instructions:** See [INSTALL.md](https://github.com/markbentzjr/kyron/blob/main/INSTALL.md)

**System requirements:**
- Android 9.0 (API level 29) or later
- Sufficient free storage for the current APK and downloaded region packs
- Internet connection for initial sync, region-pack downloads, and map tiles

### Changes in This Release

#### Added
- [Feature 1]
- [Feature 2]

#### Changed
- [Change 1]
- [Change 2]

#### Fixed
- [Bug fix 1]
- [Bug fix 2]

#### Data Updates
- [New places added]
- [Data quality improvements]
- [Geocoding coverage improvements]

### Known Issues

- [Known issue 1]
- [Known issue 2]

### Upgrading from Previous Version

- Favorites, alerts, and settings are preserved when upgrading with the same signing key.
- Install the new signed APK over the previous installation; do not uninstall first unless support instructions explicitly require it.

### Data Sources

This release includes data from the publishing health departments and region packs documented in the app and `docs/Kyron-National-Coverage-Matrix.md`. Coverage registry entries do not by themselves mean that a jurisdiction's inspection data is integrated.

Bundled-place count: [NUMBER]

### Verification

The release workflow attaches `Kyron-[VERSION]-SHA256SUMS`, `Kyron-[VERSION]-verification.json`, and `install-upgrade-verification.txt`. Use those exact assets instead of copying unchecked values into the notes.

**APK information:**
- File: `Kyron-[VERSION]-release.apk`
- SHA-256: [APK_SHA256]
- Package: `com.kyronapp.kyron`
- Version code: [VERSION_CODE]
- Minimum SDK: [MIN_SDK]
- Target SDK: [TARGET_SDK]

**AAB information:**
- File: `Kyron-[VERSION]-release.aab`
- SHA-256: [AAB_SHA256]
- Canonical payload SHA-256: [AAB_CANONICAL_PAYLOAD_SHA256]
- Upload-key certificate SHA-256: [UPLOAD_KEY_CERTIFICATE_SHA256]

You can verify the SHA-256 checksum of the downloaded APK:
- **Linux/Mac:** `shasum -a 256 Kyron-[VERSION]-release.apk`
- **Windows (PowerShell):** `Get-FileHash Kyron-[VERSION]-release.apk -Algorithm SHA256`

### Privacy and Security

- No accounts or sign-up required
- Favorites, alert rules, optional profile information, and preferences are stored locally
- No advertising or analytics SDK is present in the reviewed build
- Network requests are made for public inspection data, region packs, and map tiles; those providers can see the requests and standard connection metadata needed to provide the data
- Android backup or a user-initiated export can copy local app data off the device under the destination provider's terms

See [play/privacy-policy.md](https://github.com/markbentzjr/kyron/blob/main/play/privacy-policy.md), [play/data-safety.md](https://github.com/markbentzjr/kyron/blob/main/play/data-safety.md), and [SECURITY.md](https://github.com/markbentzjr/kyron/blob/main/SECURITY.md) for details.

### Getting Help

- **Installation issues:** See [INSTALL.md](https://github.com/markbentzjr/kyron/blob/main/INSTALL.md)
- **Troubleshooting:** Check [INSTALL.md](https://github.com/markbentzjr/kyron/blob/main/INSTALL.md#troubleshooting)
- **Report bugs:** [Open an issue](https://github.com/markbentzjr/kyron/issues/new)
- **Feature requests:** [Open an issue](https://github.com/markbentzjr/kyron/issues/new)

### Acknowledgments

- Health inspection data belongs to the publishing health departments.
- Map data and tiles are provided by the sources documented in the privacy policy.
- Built with Kotlin, AndroidX, and open-source libraries.

---

## Changelog

For a complete history of changes, see [CHANGELOG.md](https://github.com/markbentzjr/kyron/blob/main/CHANGELOG.md).
