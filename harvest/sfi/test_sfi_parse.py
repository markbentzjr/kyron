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


def nested_history_html(headers, rows):
    header_cells = "".join(f"<th>{header}</th>" for header in headers)
    body_rows = "".join(
        "<tr>" + "".join(f"<td>{cell}</td>" for cell in row) + "</tr>"
        for row in rows
    )
    return (
        '<table id="MainContent_gvInspections_gvPastInspections_0">'
        f'<tr class="GridHeader">{header_cells}</tr>'
        f"{body_rows}</table>"
    )


def results_html(headers, cells, history_headers=None, history_rows=None):
    header_cells = "".join(f"<th>{header}</th>" for header in headers)
    cells = list(cells)
    if history_headers is not None:
        cells[-1] += nested_history_html(history_headers, history_rows or [])
    data_cells = "".join(f"<td>{cell}</td>" for cell in cells)
    return (
        '<table id="MainContent_gvInspections">'
        f'<tr class="GridHeader">{header_cells}</tr>'
        '<tr NonFormattedNameAddress="TEST CAFE" Key="123" '
        'InspectionSequenceKey="7">'
        f"{data_cells}</tr></table>"
    )


ND_HEADERS = [
    "Name / Address",
    "Most Recent Inspection",
    "Inspection Type",
    "Jurisdiction",
    "Total Violations",
    "",
    "Inspection History",
]
ND_CELLS = [
    "TEST CAFE",
    "08/02/2025",
    "Routine",
    "Central Valley Health District",
    "0",
    "",
    "",
]
WY_HEADERS = [
    "Name / Address",
    "Most Recent Inspection",
    "Inspection Type",
    "Compliance",
    "Jurisdiction",
    "",
    "",
    "",
]
WY_CELLS = [
    "TEST CAFE",
    "08/02/2025",
    "Routine",
    "Out",
    "WYAG",
    "",
    "",
    "",
]


class ResultsHeaderMappingTests(unittest.TestCase):
    def test_nd_jurisdiction_is_not_misreported_as_result(self):
        page = results_html(ND_HEADERS, ND_CELLS)

        row = parse_results_page(page)["rows"][0]["latest"]

        self.assertEqual("", row["result"])
        self.assertEqual("Central Valley Health District", row["jurisdiction"])

    def test_wy_compliance_and_jurisdiction_follow_their_headers(self):
        page = results_html(WY_HEADERS, WY_CELLS)

        row = parse_results_page(page)["rows"][0]["latest"]

        self.assertEqual("Out", row["result"])
        self.assertEqual("WYAG", row["jurisdiction"])

    def test_nd_history_has_no_result_column_to_map(self):
        page = results_html(
            ND_HEADERS,
            ND_CELLS,
            history_headers=[
                "Most Recent Inspection",
                "Inspection Type",
                "",
                "",
            ],
            history_rows=[["07/01/2024", "Routine", "Violation(s) 1", ""]],
        )

        row = parse_results_page(page)["rows"][0]

        self.assertEqual("", row["latest"]["result"])
        self.assertEqual("", row["past"][0]["result"])
        self.assertEqual(
            "Central Valley Health District", row["latest"]["jurisdiction"]
        )

    def test_pager_rows_never_emit_page_numbers_as_results(self):
        page = results_html(WY_HEADERS, WY_CELLS)
        pager_row = (
            '<tr class="GridPager"><td colspan="8"><table><tr>'
            '<td><span>1</span></td><td><a href="javascript:__doPostBack'
            '(&#39;ctl00$MainContent$gvInspections&#39;,&#39;Page$2&#39;)">2</a></td>'
            '<td><a href="javascript:__doPostBack'
            '(&#39;ctl00$MainContent$gvInspections&#39;,&#39;Page$3&#39;)">3</a></td>'
            '<td><a href="javascript:__doPostBack'
            '(&#39;ctl00$MainContent$gvInspections&#39;,&#39;Page$4&#39;)">4</a></td>'
            '<td><a href="javascript:__doPostBack'
            '(&#39;ctl00$MainContent$gvInspections&#39;,&#39;Page$5&#39;)">5</a></td>'
            '</tr></table></td></tr>'
        )
        page = page.replace("</table>", pager_row + "</table>")

        rows = parse_results_page(page)["rows"]

        self.assertEqual(1, len(rows))
        self.assertEqual("Out", rows[0]["latest"]["result"])

    def test_wy_history_compliance_values_remain_source_native(self):
        page = results_html(
            WY_HEADERS,
            WY_CELLS,
            history_headers=[
                "Most Recent Inspection",
                "Inspection Type",
                "In Compliance",
                "",
                "",
            ],
            history_rows=[
                ["07/01/2024", "Routine", "In", "", ""],
                ["06/01/2023", "Routine", "Out", "", ""],
            ],
        )

        row = parse_results_page(page)["rows"][0]

        self.assertEqual("Out", row["latest"]["result"])
        self.assertEqual(["In", "Out"], [past["result"] for past in row["past"]])
        self.assertEqual("WYAG", row["latest"]["jurisdiction"])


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
