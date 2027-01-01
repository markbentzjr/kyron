import tempfile
import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_pack as bp  # noqa: E402


class BuildPackTest(unittest.TestCase):
    def test_zero_place_pack_is_refused(self):
        with tempfile.TemporaryDirectory() as td:
            with self.assertRaisesRegex(ValueError, "zero-place pack"):
                bp.write_pack(
                    region="us-test", state="TS", name="Test", model="VIOLATIONS_ONLY",
                    source_label="test", places=[], generated_at="2027-01-01T00:00:00Z",
                    out_dir=td, jurisdictions=[])


if __name__ == "__main__":
    unittest.main()
