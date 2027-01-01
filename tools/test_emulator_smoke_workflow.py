import unittest
from pathlib import Path


ROOT = Path(__file__).parent.parent
WORKFLOW = ROOT / ".github" / "workflows" / "emulator-smoke.yml"
CI = ROOT / ".github" / "workflows" / "ci.yml"


class EmulatorSmokeWorkflowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.content = WORKFLOW.read_text(encoding="utf-8")

    def test_pull_request_smoke_uses_api_36(self):
        self.assertIn("api-level: 36", self.content)
        self.assertIn("target: google_apis", self.content)
        self.assertIn("arch: x86_64", self.content)

    def test_smoke_invokes_the_committed_flow_driver(self):
        self.assertIn(
            "python3 tools/api36_emulator_smoke.py app/build/outputs/apk/debug/app-debug.apk --artifact-dir smoke --expect-api 36",
            self.content,
        )

    def test_runtime_permissions_are_not_pregranted(self):
        self.assertNotIn("pm grant com.kyronapp.kyron android.permission.POST_NOTIFICATIONS", self.content)
        self.assertNotIn("pm grant com.kyronapp.kyron android.permission.ACCESS_FINE_LOCATION", self.content)

    def test_fixed_sleep_is_not_the_synchronization_mechanism(self):
        self.assertNotIn("sleep 75", self.content)

    def test_smoke_artifacts_are_uploaded_for_review(self):
        self.assertIn("uses: actions/upload-artifact@v4", self.content)
        self.assertIn("path: smoke/", self.content)
        self.assertIn("if: always()", self.content)

    def test_parser_tests_are_part_of_ci_release_tooling_tests(self):
        ci = CI.read_text(encoding="utf-8")
        self.assertIn("tools/test_api36_emulator_smoke.py", ci)
        self.assertIn("tools/test_emulator_smoke_workflow.py", ci)


if __name__ == "__main__":
    unittest.main()
