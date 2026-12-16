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


if __name__ == "__main__":
    unittest.main()
