import json
import tempfile
import unittest
from pathlib import Path

from harvest.sfi import sfi_fetch


class FetchResumeTests(unittest.TestCase):
    def test_error_and_detail_error_markers_are_not_complete(self):
        with tempfile.TemporaryDirectory() as tmp:
            marker = Path(tmp) / "window.done"

            marker.write_text(json.dumps({"error": "timeout"}), encoding="utf-8")
            self.assertFalse(sfi_fetch.window_is_complete(marker))

            marker.write_text(
                json.dumps({"pages": 1, "detail_errors": 1}), encoding="utf-8"
            )
            self.assertFalse(sfi_fetch.window_is_complete(marker))

            marker.write_text(
                json.dumps({"pages": 1, "rows": 1, "detail_errors": 0}),
                encoding="utf-8",
            )
            self.assertTrue(sfi_fetch.window_is_complete(marker))

    def test_empty_window_requires_an_explicit_zero_result_count(self):
        with tempfile.TemporaryDirectory() as tmp:
            marker = Path(tmp) / "window.done"

            marker.write_text(
                json.dumps({"pages": 1, "rows": 0, "detail_errors": 0}),
                encoding="utf-8",
            )
            self.assertFalse(sfi_fetch.window_is_complete(marker))

            marker.write_text(
                json.dumps(
                    {
                        "pages": 1,
                        "rows": 1,
                        "records_found": 0,
                        "detail_errors": 0,
                    }
                ),
                encoding="utf-8",
            )
            self.assertFalse(sfi_fetch.window_is_complete(marker))

            marker.write_text(
                json.dumps(
                    {
                        "pages": 1,
                        "rows": 0,
                        "records_found": 0,
                        "detail_errors": 0,
                    }
                ),
                encoding="utf-8",
            )
            self.assertTrue(sfi_fetch.window_is_complete(marker))

    def test_search_response_must_be_parseable_or_explicitly_empty(self):
        self.assertFalse(sfi_fetch._search_response_valid("session expired", 0))
        self.assertFalse(
            sfi_fetch._search_response_valid("12 record(s) found", 0)
        )
        self.assertTrue(sfi_fetch._search_response_valid("0 record(s) found", 0))
        self.assertFalse(sfi_fetch._search_response_valid("0 record(s) found", 1))
        self.assertTrue(sfi_fetch._search_response_valid("12 rows", 1))

    def test_replacing_an_incomplete_search_page_preserves_original(self):
        with tempfile.TemporaryDirectory() as tmp:
            page = Path(tmp) / "p001.html"
            page.write_text("previous snapshot", encoding="utf-8")

            changed = sfi_fetch.write_search_page(page, "resumed snapshot")

            self.assertTrue(changed)
            self.assertEqual("resumed snapshot", page.read_text(encoding="utf-8"))
            backup = Path(str(page) + ".pre_resume")
            self.assertEqual("previous snapshot", backup.read_text(encoding="utf-8"))

    def test_unchanged_search_page_does_not_create_backup(self):
        with tempfile.TemporaryDirectory() as tmp:
            page = Path(tmp) / "p001.html"
            page.write_text("same snapshot", encoding="utf-8")

            changed = sfi_fetch.write_search_page(page, "same snapshot")

            self.assertFalse(changed)
            self.assertFalse(Path(str(page) + ".pre_resume").exists())


if __name__ == "__main__":
    unittest.main()
