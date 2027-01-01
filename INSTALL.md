# Installing Kyron on Android

This guide covers direct installation of a signed APK from a published GitHub
release. The app is not currently listed on Google Play. Do not distribute or
install local debug builds as release artifacts.

## Quick Start

1. Go to the [Kyron Releases page](https://github.com/markbentzjr/kyron/releases)
2. Download the APK asset named `Kyron-<version>-release.apk` from the latest published release (older releases may use `app-release.apk`)
3. Install the APK on your Android device
4. Open Kyron and start browsing restaurant health scores

If no published release has an APK asset, there is no release installer to
download yet. Build outputs in this repository are not a substitute for a
production-signed release.

## Detailed Instructions

### Step 1: Download the APK

#### From Your Android Phone (Recommended)

1. Open your web browser on your Android phone
2. Navigate to: `https://github.com/markbentzjr/kyron/releases`
3. Tap on the latest release (the one at the top with the highest version number)
4. Scroll down to the "Assets" section
5. Tap on the APK asset ending in `-release.apk` to download it
6. Wait for the download to complete; file size varies by release

#### From Your Computer

1. Open your web browser on your computer
2. Navigate to: `https://github.com/markbentzjr/kyron/releases`
3. Click on the latest release
4. Scroll down to the "Assets" section
5. Click on the APK asset ending in `-release.apk` to download it
6. Transfer the APK file to your Android phone

### Step 2: Enable Installation from Unknown Sources

Before you can install the APK, you need to allow your phone to install apps from sources other than the Google Play Store.

**Note:** The exact steps vary by Android version and phone manufacturer. These are general instructions.

#### For Android 13 and later:

1. Open your phone's **Settings** app
2. Go to **Security & privacy** (or **Security**)
3. Tap on **Install unknown apps** (or **Unknown sources**)
4. Find your web browser (Chrome, Firefox, etc.) in the list
5. Tap on it and enable **Allow from this source**

#### For Android 8–12:

1. Open your phone's **Settings** app
2. Go to **Apps & notifications** (or **Apps**)
3. Tap on **Special app access** (or **Advanced** > **Special app access**)
4. Tap on **Install unknown apps**
5. Find your web browser and enable it

#### For Android 7 and earlier:

1. Open your phone's **Settings** app
2. Go to **Security**
3. Enable **Unknown sources** (or **Allow installation from unknown sources**)

### Step 3: Install the APK

#### If you downloaded on your phone:

1. Open your **Files** app (or **Downloads** app)
2. Navigate to your **Downloads** folder
3. Tap on the downloaded APK ending in `-release.apk`
4. You may see a warning about installing from unknown sources - tap **Install anyway** or **Settings** to allow it
5. Wait for the installation to complete
6. Tap **Open** or **Done**

#### If you downloaded on your computer:

1. Transfer the APK file to your phone (USB, cloud storage, email, etc.)
2. On your phone, open your **Files** app
3. Navigate to where you saved the APK
4. Tap on the downloaded APK ending in `-release.apk`
5. Follow the same installation steps as above

### Step 4: First Launch

1. Tap the **Kyron** icon in your app drawer
2. You'll see a welcome dialog explaining the app's features
3. Tap **Start exploring** to begin
4. The app will load the bundled Alabama restaurant data (this may take a few seconds)
5. Browse, search, or use the map to find restaurant health scores

## Troubleshooting

### "Install blocked" or "Unknown sources" error

**Problem:** Your phone is blocking installation from unknown sources.

**Solution:**
- Follow Step 2 above to enable installation from unknown sources for your browser
- Make sure you're using the browser you enabled (not a different app)

### "Package parse error" or "There was a problem parsing the package"

**Problem:** The APK file may be corrupted or incomplete.

**Solution:**
- Delete the downloaded APK and download it again
- Make sure the download completed fully and matches the APK entry in the release's `SHA256SUMS` asset
- Try downloading from a different browser or from your computer

### "App not installed" error

**Problem:** An older version of Kyron may already be installed.

**Solution:**
- Go to **Settings** > **Apps** > **Kyron**
- Tap **Uninstall**
- Try installing the new APK again

### "Insufficient storage" error

**Problem:** Your phone doesn't have enough storage space.

**Solution:**
- Free up space by deleting unused apps or files
- Kyron requires approximately 20-30 MB of free space for installation and data

### Maps not showing pins

**Problem:** The map view doesn't show restaurant pins.

**Solution:**
- Make sure you have an internet connection (maps tiles are downloaded on demand)
- Zoom in to an area with restaurants
- Some restaurants don't have verified addresses and won't show pins (they're still in Browse)

### App crashes on launch

**Problem:** The app crashes immediately after opening.

**Solution:**
- Make sure you're running Android 9 (API level 29) or later
- Clear the app data: **Settings** > **Apps** > **Kyron** > **Storage** > **Clear data**
- Uninstall and reinstall the app
- Report the issue on GitHub with your Android version and phone model

## Permissions

Kyron requires the following permissions:

- **Internet:** To fetch restaurant health inspection data from official health department websites
- **Network state:** To check if you have an internet connection
- **Notifications:** To send you alerts when your favorite places receive new inspection scores
- **Location (coarse and fine):** To set your home location for area alerts and to show your position on the map
- **Wake lock:** To run background sync when your phone is asleep
- **Boot completed:** To schedule background sync after your phone restarts

Notifications and location are optional. Permission prompts are shown by
Android, and declining either permission leaves the rest of the app usable.

## Data Usage

- Previously loaded inspection data can remain available offline. Refreshes,
  region-pack downloads, and map tiles need an internet connection.
- Background refresh is scheduled about every 12 hours, subject to Android's
  background-work limits. The app has no in-app switch to disable this
  schedule; use Android settings to restrict background data if needed.
- Data use varies by selected region, source responses, and map area.

Kyron requests inspection data from official source and pack hosts, and map
tiles from third-party providers. Providers receive request metadata. Tapping
Directions can open Google Maps with a place query.

## Updates

To update Kyron to a new version:

1. Download the new APK from the [Releases page](https://github.com/markbentzjr/kyron/releases)
2. Install it (it will automatically update the existing installation)
3. Your favorites, alerts, and settings will be preserved

## Uninstalling

To uninstall Kyron:

1. Open **Settings** > **Apps** > **Kyron**
2. Tap **Uninstall**
3. Confirm the uninstall

**Note:** Uninstalling will delete app data including favorites and alert settings. Export a backup from the Account tab before uninstalling if you want to preserve it.

## Safety and Security

Download APKs only from a published release. Verify the checksum against the
attached `SHA256SUMS` asset and the signing certificate against the release
notes. Source code is available at
https://github.com/markbentzjr/kyron.

### Google Play availability

Kyron has not been submitted to Google Play from this release-readiness work.
A local AAB is unsigned and is not suitable for Play upload. Play availability
depends on the owner completing signing, privacy, Data Safety, listing, and
review steps.

### Data and network use

Kyron does not require an account. Inspection refreshes and region-pack
downloads contact public-source hosts; map tiles come from ArcGIS and
OpenStreetMap endpoints; Directions can open Google Maps. Those providers
receive their requests and associated connection metadata. Favorites, alert
rules, and preferences are stored locally, and Android backup may include the
user database and preferences when enabled. A public privacy-policy URL and
Play Data Safety declaration still need owner review.

See the [Security Policy](SECURITY.md) for the current source-level notes.

## System Requirements

- **Android version:** 9.0 (API level 29) or later
- **Storage:** 20-30 MB free space
- **Internet:** Needed for refreshes, region-pack downloads, and map tiles; previously loaded data can remain available offline
- **GPS:** Optional (for location-based alerts and map positioning)

## Getting Help

If you encounter issues not covered in this guide:

1. Check the [Troubleshooting section](#troubleshooting) above
2. Search existing [GitHub Issues](https://github.com/markbentzjr/kyron/issues)
3. [Open a new issue](https://github.com/markbentzjr/kyron/issues/new) with:
   - Your Android version
   - Your phone model
   - A detailed description of the problem
   - Steps to reproduce the issue

## Alternative Installation Methods

### From Source Code

If you're a developer and want to build Kyron from source:

1. Clone the repository: `git clone https://github.com/markbentzjr/kyron.git`
2. Follow the build instructions in [CONTRIBUTING.md](CONTRIBUTING.md)
3. Install the resulting APK on your device

### Other app stores

No F-Droid or other third-party app-store release is configured.

## Verification

To verify a published release APK:

1. Compare the APK signer with the identity stated in the release notes
2. Verify the APK's SHA-256 checksum against the matching `-release.apk` entry in the attached versioned `Kyron-<version>-SHA256SUMS` asset
3. If the GitHub APK and Play build use different signing certificates, Android cannot update one installation with the other; uninstalling may be required when switching channels. Verify the certificates before switching.

On Android, you can verify the signature with:
```bash
apksigner verify --print-certs Kyron-<version>-release.apk
```

On Linux/Mac, verify the APK against the downloaded `SHA256SUMS` asset with:
```bash
grep ' Kyron-<version>-release.apk$' Kyron-<version>-SHA256SUMS | shasum -a 256 -c -
```

On Windows (PowerShell), compare the hash to the first column of the
matching `-release.apk` line in the versioned checksum asset:
```powershell
Get-FileHash Kyron-<version>-release.apk -Algorithm SHA256
```

## What's Next?

After installing Kyron:

1. **Browse restaurants:** Search for places or filter by county and score
2. **Check the map:** See restaurant locations with color-coded score pins
3. **Read available details:** Tap a place to see its source-specific result and any violation details the publishing agency provides
4. **Watch favorites:** Star places you care about to get alerts
5. **Set up area alerts:** Get notified when new low scores appear near you
6. **Explore coverage:** Check each jurisdiction's status in the Coverage tab; registry listing does not mean data is integrated or downloadable

For more information about Kyron's features, see the [README](README.md).
