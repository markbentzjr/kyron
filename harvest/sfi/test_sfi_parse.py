import unittest
from pathlib import Path

from harvest.sfi.sfi_parse import (
    has_explicit_zero_results, parse_results_page,
)


TESTDATA = Path(__file__).with_name("testdata")
ZERO_RESULTS_FIXTURES = {
    "nd": (TESTDATA / "nd_zero_results_grid.html").read_text(encoding="utf-8"),
    "wy": (TESTDATA / "wy_zero_results_grid.html").read_text(encoding="utf-8"),
}


def results_html(headers, cells):
    header_cells = "".join(f"<th>{header}</th>" for header in headers)
    data_cells = "".join(f"<td>{cell}</td>" for cell in cells)
    return (
        '<table id="MainContent_gvInspections">'
        f'<tr class="GridHeader">{header_cells}</tr>'
        '<tr NonFormattedNameAddress="TEST CAFE" Key="123" '
        'InspectionSequenceKey="7">'
        f"{data_cells}</tr></table>"
    )


class ResultsHeaderMappingTests(unittest.TestCase):
    def test_nd_jurisdiction_is_not_misreported_as_result(self):
        page = results_html(
            [
                "Name / Address",
                "Most Recent Inspection",
                "Inspection Type",
                "Jurisdiction",
                "Total Violations",
            ],
            [
                "TEST CAFE",
                "08/02/2025",
                "Routine",
                "Central Valley Health District",
                "0",
            ],
        )

        row = parse_results_page(page)["rows"][0]["latest"]

        self.assertEqual("", row["result"])
        self.assertEqual("Central Valley Health District", row["jurisdiction"])

    def test_wy_compliance_and_jurisdiction_follow_their_headers(self):
        page = results_html(
            [
                "Name / Address",
                "Most Recent Inspection",
                "Inspection Type",
                "Compliance",
                "Jurisdiction",
            ],
            [
                "TEST CAFE",
                "08/02/2025",
                "Routine",
                "Out",
                "WYAG",
            ],
        )

        row = parse_results_page(page)["rows"][0]["latest"]

        self.assertEqual("Out", row["result"])
        self.assertEqual("WYAG", row["jurisdiction"])


class ExplicitZeroResultsTests(unittest.TestCase):
    def test_nd_and_wy_zero_grids_are_explicitly_empty(self):
        for state, zero_html in ZERO_RESULTS_FIXTURES.items():
            with self.subTest(state=state):
                self.assertTrue(has_explicit_zero_results(zero_html))
                page = parse_results_page(zero_html)
                self.assertEqual([], page["rows"])
                self.assertIn("Name / Address", page["headers"])

    def test_empty_text_outside_the_results_grid_is_not_explicit_zero(self):
        self.assertFalse(
            has_explicit_zero_results("There are no records to display")
        )

    def test_portal_shell_is_not_explicit_zero(self):
        shell = (
            '<form method="post" action="PublicInspectionSearch.aspx">'
            '<input type="hidden" id="__VIEWSTATE" value="shell" />'
            '<input type="submit" name="ctl00$MainContent$btnSearch" '
            'value="Search" />'
            '</form>'
        )

        self.assertFalse(has_explicit_zero_results(shell))


if __name__ == "__main__":
    unittest.main()
