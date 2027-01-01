import unittest
from pathlib import Path


WORKFLOW = Path(__file__).parent.parent / ".github" / "workflows" / "android-release.yml"


class AndroidReleaseWorkflowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.content = WORKFLOW.read_text(encoding="utf-8")

    def test_release_gate_requires_a_version_tag_metadata_match_and_all_signing_secrets(self):
        gate_name = "- name: Validate release tag, metadata, and signing secrets"
        decode_name = "- name: Decode upload keystore"
        self.assertIn(gate_name, self.content)
        gate_start = self.content.index(gate_name)
        decode_start = self.content.index(decode_name)
        self.assertLess(gate_start, decode_start)
        gate = self.content[gate_start:decode_start]

        self.assertIn("refs/tags/v*", gate)
        self.assertIn('python3 tools/release_metadata.py check-tag "$GITHUB_REF_NAME"', gate)
        for secret in (
            "KYRON_KEYSTORE_B64",
            "KYRON_KEYSTORE_PASSWORD",
            "KYRON_KEY_ALIAS",
            "KYRON_KEY_PASSWORD",
        ):
            with self.subTest(secret=secret):
                self.assertIn(secret, gate)
                self.assertIn(f"test -n \"${{{secret}:-}}\"", gate)
        self.assertNotIn("workflow_dispatch:", self.content)

    def test_versioned_artifacts_reproducibility_and_exact_verification_are_gates(self):
        for needle in (
            'cp app/build/outputs/apk/release/app-release.apk "release-dist/$artifact_apk"',
            'cp app/build/outputs/bundle/release/app-release.aab "release-dist/$artifact_aab"',
            "python3 tools/release_reproducibility.py compare",
            "--report \"release-dist/$artifact_verification\"",
            "--version-code \"$version_code\"",
            "--version-name \"$version_name\"",
            "--target-sdk 36",
            "--expected-permissions \"android.permission.ACCESS_COARSE_LOCATION,android.permission.ACCESS_FINE_LOCATION,android.permission.ACCESS_NETWORK_STATE,android.permission.FOREGROUND_SERVICE,android.permission.INTERNET,android.permission.POST_NOTIFICATIONS,android.permission.RECEIVE_BOOT_COMPLETED,android.permission.WAKE_LOCK,com.kyronapp.kyron.DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION\"",
        ):
            with self.subTest(needle=needle):
                self.assertIn(needle, self.content)

    def test_install_upgrade_gate_uses_exact_aab_and_previous_release(self):
        for needle in (
            "java -jar \"$RUNNER_TEMP/bundletool.jar\" build-apks",
            "--mode=universal",
            "--jq '.[] | select(.isDraft == false) | .tagName'",
            "gh release list --limit 100 --json tagName,isDraft",
            "gh release download \"$previous_tag\" --pattern '*.apk'",
            "bash tools/verify_release_install_upgrade.sh",
            "release-dist/install-upgrade-verification.txt",
        ):
            with self.subTest(needle=needle):
                self.assertIn(needle, self.content)

    def test_upgrade_baseline_requires_a_release_not_a_bare_git_tag(self):
        baseline_name = "- name: Download the previous released APK upgrade baseline"
        baseline_start = self.content.index(baseline_name)
        next_step = self.content.index("- name: Enable KVM", baseline_start)
        baseline = self.content[baseline_start:next_step]

        self.assertIn("gh release list --limit 100 --json tagName,isDraft", baseline)
        self.assertIn("select(.isDraft == false)", baseline)
        self.assertNotIn("git ls-remote --tags", baseline)

    def test_install_upgrade_script_reads_version_beyond_dumpsys_header_noise(self):
        script = (WORKFLOW.parents[2] / "tools" / "verify_release_install_upgrade.sh").read_text(encoding="utf-8")

        self.assertNotIn("dumpsys package \"$package\" | sed -n '1,35p'", script)
        self.assertIn('current_dump=$(adb shell dumpsys package "$package")', script)
        self.assertIn("versionCode=", script)
        self.assertIn("versionName=", script)

    def test_emulator_script_avoids_line_continuations_split_by_runner(self):
        step_name = "- name: Verify install and upgrade behavior on Android"
        step_start = self.content.index(step_name)
        next_step = self.content.index("- name: Generate release notes", step_start)
        step = self.content[step_start:next_step]
        script = step.split("script: |", 1)[1]
        continued = [line for line in script.splitlines() if line.rstrip().endswith("\\")]

        self.assertEqual([], continued)
        self.assertIn('bash tools/verify_release_install_upgrade.sh "$RUNNER_TEMP/previous-release.apk"', script)

    def test_draft_release_attaches_versioned_artifacts_checksums_notes_and_verification(self):
        checksum_name = "- name: Generate release notes and SHA-256 checksums"
        release_name = "- name: Draft GitHub release"
        self.assertIn(checksum_name, self.content)
        checksum_start = self.content.index(checksum_name)
        release_start = self.content.index(release_name)
        self.assertLess(checksum_start, release_start)
        checksum_step = self.content[checksum_start:release_start]

        self.assertIn('write-notes "release-dist/$artifact_notes"', checksum_step)
        self.assertIn('sha256sum "$artifact_apk" "$artifact_aab" "$artifact_notes" "$artifact_verification" install-upgrade-verification.txt', checksum_step)
        release_step = self.content[release_start:]
        for needle in (
            '"release-dist/$artifact_apk"',
            '"release-dist/$artifact_aab"',
            '"release-dist/$artifact_checksums"',
            '"release-dist/$artifact_verification"',
            '--notes-file "release-dist/$artifact_notes"',
        ):
            with self.subTest(needle=needle):
                self.assertIn(needle, release_step)

    def test_existing_draft_upload_does_not_clobber_assets_or_published_release(self):
        release_start = self.content.index("- name: Draft GitHub release")
        release_step = self.content[release_start:]

        self.assertIn(
            'gh release view "${GITHUB_REF_NAME}" --json isDraft --jq .isDraft',
            release_step,
        )
        self.assertIn(
            'gh release upload "${GITHUB_REF_NAME}"',
            release_step,
        )
        self.assertNotIn("--clobber", release_step)
        self.assertIn("Refusing to overwrite an existing published release", release_step)

    def test_release_build_decodes_validates_keystore_and_pins_bundletool(self):
        self.assertIn(
            "python3 tools/decode_release_keystore.py \"$RUNNER_TEMP/upload.jks\"",
            self.content,
        )
        self.assertIn(
            'keytool -list -keystore "$RUNNER_TEMP/upload.jks"',
            self.content,
        )
        self.assertIn('-alias "$KYRON_KEY_ALIAS"', self.content)
        self.assertIn("bundletool-all-1.18.3.jar", self.content)
        self.assertIn("a099cfa1543f55593bc2ed16a70a7c67fe54b1747bb7301f37fdfd6d91028e29", self.content)


if __name__ == "__main__":
    unittest.main()
