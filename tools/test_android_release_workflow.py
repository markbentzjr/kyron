import unittest
from pathlib import Path


WORKFLOW = Path(__file__).parent.parent / ".github" / "workflows" / "android-release.yml"


class AndroidReleaseWorkflowTests(unittest.TestCase):
    def test_release_gate_requires_a_version_tag_and_all_signing_secrets(self):
        content = WORKFLOW.read_text(encoding="utf-8")
        gate_name = "- name: Validate release ref and signing secrets"
        decode_name = "- name: Decode upload keystore"
        self.assertIn(gate_name, content)
        gate_start = content.index(gate_name)
        decode_start = content.index(decode_name)
        self.assertLess(gate_start, decode_start)
        gate = content[gate_start:decode_start]

        self.assertIn("refs/tags/v*", gate)
        for secret in (
            "KYRON_KEYSTORE_B64",
            "KYRON_KEYSTORE_PASSWORD",
            "KYRON_KEY_ALIAS",
            "KYRON_KEY_PASSWORD",
        ):
            with self.subTest(secret=secret):
                self.assertIn(secret, gate)
                self.assertIn(f"test -n \"${{{secret}:-}}\"", gate)

    def test_draft_release_attaches_checksums_for_both_artifacts(self):
        content = WORKFLOW.read_text(encoding="utf-8")
        checksum_name = "- name: Generate SHA-256 checksums"
        release_name = "- name: Draft GitHub release"
        self.assertIn(checksum_name, content)
        checksum_start = content.index(checksum_name)
        release_start = content.index(release_name)
        self.assertLess(checksum_start, release_start)
        checksum_step = content[checksum_start:release_start]

        self.assertIn("cd app/build/outputs/apk/release && sha256sum app-release.apk", checksum_step)
        self.assertIn(
            "cd app/build/outputs/bundle/release && sha256sum app-release.aab",
            checksum_step,
        )
        self.assertIn("> SHA256SUMS", checksum_step)
        self.assertIn("SHA256SUMS", content[release_start:])

    def test_existing_draft_upload_does_not_clobber_assets_or_published_release(self):
        content = WORKFLOW.read_text(encoding="utf-8")
        release_start = content.index("- name: Draft GitHub release")
        release_step = content[release_start:]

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

    def test_release_build_decodes_and_validates_the_keystore_alias(self):
        content = WORKFLOW.read_text(encoding="utf-8")

        self.assertIn(
            "python3 tools/decode_release_keystore.py \"$RUNNER_TEMP/upload.jks\"",
            content,
        )
        self.assertIn(
            'keytool -list -keystore "$RUNNER_TEMP/upload.jks"',
            content,
        )
        self.assertIn('-alias "$KYRON_KEY_ALIAS"', content)


if __name__ == "__main__":
    unittest.main()
