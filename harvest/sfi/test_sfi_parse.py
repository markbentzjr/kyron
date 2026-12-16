import unittest

from harvest.sfi.sfi_parse import parse_results_page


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


if __name__ == "__main__":
    unittest.main()
