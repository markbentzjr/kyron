import importlib.util
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[2]
PIPELINE_PATH = ROOT / "tools" / "coverage" / "coverage_pipeline.py"
SPEC = importlib.util.spec_from_file_location("coverage_pipeline", PIPELINE_PATH)
coverage_pipeline = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(coverage_pipeline)


class CoveragePipelineTest(unittest.TestCase):
    def test_registry_build_preserves_existing_pack_verification(self):
        asset = json.loads(coverage_pipeline.ASSET.read_text(encoding="utf-8"))
        generated = coverage_pipeline.registry()
        generated_by_region = {
            row["regionId"]: row for row in generated
        }
        pack_fields = (
            "pack_status",
            "pack_manifest_url",
            "pack_availability",
            "artifact_verified",
            "pack_host_status",
            "pack_host_checked",
            "summary",
        )

        for current in asset["jurisdictions"]:
            if current["pack_availability"] == "none":
                continue
            with self.subTest(region=current["regionId"]):
                rebuilt = generated_by_region[current["regionId"]]
                self.assertEqual(
                    {key: current.get(key) for key in pack_fields},
                    {key: rebuilt.get(key) for key in pack_fields},
                )

    def test_check_matrix_rejects_stale_generated_content(self):
        payload = json.loads(coverage_pipeline.ASSET.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as temp_dir:
            matrix = Path(temp_dir) / "matrix.md"
            matrix.write_text("stale content\n", encoding="utf-8")
            with patch.object(coverage_pipeline, "MATRIX", matrix):
                self.assertFalse(coverage_pipeline.check_matrix(payload))


if __name__ == "__main__":
    unittest.main()
