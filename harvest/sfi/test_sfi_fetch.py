import datetime
import json
import tempfile
import unittest
from pathlib import Path

from harvest.sfi import sfi_fetch


TESTDATA = Path(__file__).with_name("testdata")
ZERO_RESULTS_FIXTURES = {
    "nd": (TESTDATA / "nd_zero_results_grid.html").read_text(encoding="utf-8"),
    "wy": (TESTDATA / "wy_zero_results_grid.html").read_text(encoding="utf-8"),
}


def results_html(next_page=False):
    page_link = (
        '<a href="javascript:__doPostBack(\'ctl00$MainContent$gvInspections\','
        '\'Page$2\')">2</a>'
        if next_page else ""
    )
    return (
        "<span>1 record(s) found</span>"
        '<table id="MainContent_gvInspections">'
        '<tr class="GridHeader"><th>Name / Address</th>'
        "<th>Most Recent Inspection</th><th>Inspection Type</th></tr>"
        '<tr NonFormattedNameAddress="TEST CAFE" Key="123" '
        'InspectionSequenceKey="7">'
        "<td>TEST CAFE<br/><i>1 MAIN ST  TEST, ND 58102</i></td>"
        "<td>01/15/2026</td><td>Routine</td></tr></table>"
        + page_link
    )


class FakeSession:
    base = "https://example.test/PublicInspectionSearch.aspx"

    def __init__(self, responses):
        self.responses = list(responses)
        self.last_html = ""

    def post(self, fields):
        self.last_html = self.responses.pop(0)
        return self.last_html


class FetchResumeTests(unittest.TestCase):
    def test_error_and_detail_error_markers_are_not_complete(self):
        with tempfile.TemporaryDirectory() as tmp:
            marker = Path(tmp) / "window.done"

            marker.write_text(json.dumps({"error": "timeout"}), encoding="utf-8")
            self.assertFalse(sfi_fetch.window_is_complete(marker))

            marker.write_text(
                json.dumps({"pages": 1, "rows": 1, "detail_errors": 1}),
                encoding="utf-8",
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
                        "detail_errors": 1,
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
        for zero_html in ZERO_RESULTS_FIXTURES.values():
            self.assertTrue(sfi_fetch._search_response_valid(zero_html, 0))
            self.assertFalse(sfi_fetch._search_response_valid(zero_html, 1))
        self.assertFalse(
            sfi_fetch._search_response_valid(
                "There are no records to display outside the results grid", 0
            )
        )
        self.assertTrue(sfi_fetch._search_response_valid("12 rows", 1))

    def test_malformed_completion_marker_counts_are_retryable(self):
        with tempfile.TemporaryDirectory() as tmp:
            marker = Path(tmp) / "window.done"
            payloads = [
                {"pages": 1, "rows": "1", "detail_errors": 0},
                {
                    "pages": 1,
                    "rows": 0,
                    "records_found": "0",
                    "detail_errors": 0,
                },
                {"pages": 1, "rows": 1, "detail_errors": True},
            ]
            for payload in payloads:
                with self.subTest(payload=payload):
                    marker.write_text(json.dumps(payload), encoding="utf-8")
                    self.assertFalse(sfi_fetch.window_is_complete(marker))

    def test_invalid_initial_response_does_not_replace_saved_page(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            raw = root / "raw"
            work = root / "work"
            work.mkdir()
            wfrom = datetime.date(2026, 1, 1)
            wto = datetime.date(2026, 1, 31)
            wkey = f"{wfrom.isoformat()}_{wto.isoformat()}"
            wdir = raw / "search" / wkey
            wdir.mkdir(parents=True)
            saved = wdir / "p001.html"
            saved.write_text("previous snapshot", encoding="utf-8")
            sess = FakeSession([
                "portal shell without a result count or rows",
            ])

            with self.assertRaises(RuntimeError):
                sfi_fetch.fetch_window(
                    sess, {}, str(raw), str(work), str(work / "fetch_log.tsv"),
                    wfrom, wto, False,
                )

            self.assertEqual(
                "previous snapshot", saved.read_text(encoding="utf-8")
            )
            self.assertFalse(Path(str(saved) + ".pre_resume").exists())

    def test_explicit_zero_response_is_complete(self):
        for state, zero_html in ZERO_RESULTS_FIXTURES.items():
            with self.subTest(state=state):
                with tempfile.TemporaryDirectory() as tmp:
                    root = Path(tmp)
                    raw = root / "raw"
                    work = root / "work"
                    work.mkdir()
                    sess = FakeSession([zero_html])

                    stats = sfi_fetch.fetch_window(
                        sess, {}, str(raw), str(work),
                        str(work / "fetch_log.tsv"),
                        datetime.date(2026, 1, 1), datetime.date(2026, 1, 31),
                        False,
                    )

                    self.assertEqual(0, stats["rows"])
                    self.assertEqual(0, stats["records_found"])
                    self.assertTrue(sfi_fetch._complete_window_result(stats))

    def test_invalid_paged_response_does_not_replace_saved_page(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            raw = root / "raw"
            work = root / "work"
            work.mkdir()
            wfrom = datetime.date(2026, 1, 1)
            wto = datetime.date(2026, 1, 31)
            wkey = f"{wfrom.isoformat()}_{wto.isoformat()}"
            wdir = raw / "search" / wkey
            wdir.mkdir(parents=True)
            saved = wdir / "p002.html"
            saved.write_text("previous snapshot", encoding="utf-8")
            sess = FakeSession([
                results_html(next_page=True),
                "portal shell without a result count or rows",
            ])

            with self.assertRaises(RuntimeError):
                sfi_fetch.fetch_window(
                    sess, {}, str(raw), str(work), str(work / "fetch_log.tsv"),
                    wfrom, wto, False,
                )

            self.assertEqual(
                "previous snapshot", saved.read_text(encoding="utf-8")
            )
            self.assertFalse(Path(str(saved) + ".pre_resume").exists())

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
