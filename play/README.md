# Kyron Google Play Release Package

**Candidate:** Kyron 2.5.2 / version code 18
**Package:** `com.kyronapp.kyron`
**Status:** prepared and verifiable; no Play Console upload, publication, submission, or rollout has been performed.

**Tag note:** `v2.5.0` and `v2.5.1` are burned verification-only tags with no GitHub release or Play artifact. Do not reuse or rewrite them; use the exact `v2.5.2` candidate tag/commit for this package.

This directory is the owner-facing Play release package. It contains the listing copy, privacy policy, Data safety worksheet, manifest/permission audit, graphical assets, and the human-only console checklist. The machine-generated signed artifacts are produced by `.github/workflows/android-release.yml` and attached to the draft GitHub release for the exact matching tag.

## Prepared files

| File | Purpose |
| --- | --- |
| `store-listing.md` | en-US title, short/full description, asset inventory, contact/privacy fields and owner-fill items |
| `release-notes.txt` | Concise Play "What's new" text for 2.5.2 |
| `privacy-policy.md` | Public privacy policy source; must be reachable at the URL in the listing before submission |
| `data-safety.md` | Evidence-backed conservative Data safety worksheet and open owner judgment |
| `manifest-permissions-audit.md` | Merged-manifest, permission, exported-component, backup and network audit |
| `assets/` | 512x512 high-res icon, 1024x500 feature graphic, and five 1080x2400 phone screenshots |

## Release artifact contract

The only supported release path is the tag-driven Gradle workflow. Manual shell/Python build scripts are legacy local development tooling and are not a release path.

For a tag `v2.5.2`, the workflow requires all four signing secrets and produces:

- `Kyron-2.5.2-release.aab` — Play upload candidate
- `Kyron-2.5.2-release.apk` — GitHub/direct-install companion artifact
- `Kyron-2.5.2-SHA256SUMS` — checksums for the release artifacts and evidence files
- `Kyron-2.5.2-release-notes.md` — notes extracted from `CHANGELOG.md`
- `Kyron-2.5.2-verification.json` — machine-readable signature/metadata/permission evidence
- `install-upgrade-verification.txt` — emulator install/upgrade log using a universal APK generated from the exact AAB

The workflow fails before release creation if any signing secret is absent, the tag does not exactly match `versionName`, the AAB canonical payload is not reproducible across two clean builds, the signer/package/version/SDK/permission evidence does not match, or the install/upgrade smoke test fails.

Signing secrets remain in GitHub repository secrets only:

- `KYRON_KEYSTORE_B64`
- `KYRON_KEYSTORE_PASSWORD`
- `KYRON_KEY_ALIAS`
- `KYRON_KEY_PASSWORD`

Do not commit the keystore, passwords, or exported key material. Do not upload the APK to Play; Play requires the AAB.

## Owner-only Play Console checklist

These steps require the owner's accounts, decisions, legal review, and Play Console access.

1. **Review and merge the release PR.** Confirm the intended version is still 2.5.2 / code 18 and that the privacy policy URL in `store-listing.md` is publicly reachable after merge.
2. **Create or confirm the release tag.** The workflow runs only on an exact `v{versionName}` tag. If the tag already exists from candidate verification, confirm it points at the commit the owner intends to release. Treat public tags as immutable: if the intended release commit differs, do not rewrite the tag; bump the patch version and tag the new candidate instead.
3. **Confirm the GitHub draft release.** Open the workflow run and draft release, download `Kyron-2.5.2-release.aab`, verification JSON, checksums, and install/upgrade log, and confirm the upload-key certificate fingerprint is the intended one.
4. **Play developer account.** Use or create the owner's Google Play developer account and pay/confirm any required registration. This cannot be done by the repository automation.
5. **Create the Play app.** Choose the final developer display name, default language, app/game type, free/paid status, and package `com.kyronapp.kyron`. Package IDs cannot be reused or changed later, so verify the name before the first upload.
6. **Enroll in Play App Signing.** Follow Play Console's app-signing enrollment flow. Keep the upload key secret and confirm that the certificate fingerprint Play shows for the upload key matches the verification report before relying on upgrade continuity.
7. **Fill the store listing.** Copy the listing text and upload the graphical assets from this directory. Enter the public support email and any required contact details; those owner-specific values are not invented here.
8. **Privacy policy.** Publish/verify the privacy policy at the listing URL, then enter that URL in Play Console. Confirm it is publicly reachable worldwide, is not a PDF, and matches the Data safety answers.
9. **App content declarations.** Complete privacy policy, ads, app access, target audience/content, content rating, news/government-related questions, sensitive/high-risk permission declarations if Play asks, and Data safety. Use `data-safety.md` as evidence, but the owner must make the final legal/policy selections.
10. **Foreground service review.** The merged manifest carries WorkManager's `FOREGROUND_SERVICE` permission, while the app's current worker does not call `setForeground` and declares no foreground-service type. Answer any Console prompt from that exact behavior; do not claim an active foreground-service use case.
11. **Create an internal or closed test release first.** Upload only `Kyron-2.5.2-release.aab`, copy `release-notes.txt`, and resolve any version-code, signing, permission, or declaration warnings shown by Play.
12. **Run Play pre-launch review.** Review the pre-launch report, accessibility/crash/performance findings, and the exact device/signer upgrade path. Test at least one physical device if available.
13. **Human release decision.** Only the owner decides whether to submit for review, promote tracks, or roll out production. Monitor staged rollout and vitals if released.

## Explicit non-goals already enforced

- No Play Console upload or publication was performed by this preparation work.
- No signing secret is committed or printed.
- The workflow creates or updates only a draft GitHub release; it does not publish a GitHub release or contact Google Play.
