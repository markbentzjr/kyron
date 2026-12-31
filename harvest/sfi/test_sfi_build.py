import json
import os
import tempfile
import unittest
from unittest.mock import patch

from harvest.sfi import sfi_build
from harvest.sfi.sfi_states import STATES
from tools.packs.build_pack_sfi import convert as convert_pack_place
from harvest.sfi.test_sfi_parse import (
    ND_HEADERS,
    WY_HEADERS,
    nested_history_html,
)


def place_cell(city, state, zip_code):
    return (
        'TEST CAFE<BR><div style="font-size:9px; font-style:italic">'
        f"123 MAIN ST  {city}, {state} {zip_code} "
        '</div> <div style="font-size:9px; font-style:italic">'
        "701-555-0100 </div>"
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


def write_search_fixture(root, key, page_html):
    fixture_dir = os.path.join(
        root, "raw", key, "search", "2025-01-01_2025-12-31"
    )
    os.makedirs(fixture_dir)
    with open(os.path.join(fixture_dir, "p001.html"), "w", encoding="utf-8") as f:
        f.write(page_html)


def build_fixture(root, key, page_html):
    write_search_fixture(root, key, page_html)
    with patch.object(sfi_build, "ROOT", root):
        sfi_build.build_state(key, dict(STATES[key]))
    with open(
        os.path.join(root, "out", key, "places.json"), encoding="utf-8"
    ) as f:
        return json.load(f)


class BuildSemanticsTests(unittest.TestCase):
    def test_nd_jurisdiction_is_neither_result_nor_county(self):
        cells = [
            place_cell("BISMARCK", "ND", "58501"),
            "08/02/2025",
            "Routine",
            "Central Valley Health District",
            "0",
            "",
            "",
        ]
        page = results_html(
            ND_HEADERS,
            cells,
            history_headers=[
                "Most Recent Inspection",
                "Inspection Type",
                "",
                "",
            ],
            history_rows=[["07/01/2024", "Routine", "Violation(s) 1", ""]],
        )

        with tempfile.TemporaryDirectory() as tmp:
            places = build_fixture(tmp, "nd", page)

        self.assertEqual(1, len(places))
        place = places[0]
        self.assertEqual("", place["ct"])
        self.assertEqual("", place["disp"])
        self.assertEqual([-1, -1], [ins["s"] for ins in place["insp"]])
        self.assertEqual(["", ""], [ins["disp"] for ins in place["insp"]])
        packed = convert_pack_place(place, STATES["nd"])
        self.assertEqual("", packed["county"])
        self.assertEqual("", packed["result_text"])

    def test_wy_compliance_stays_source_native_in_builder_output(self):
        cells = [
            place_cell("RIVERTON", "WY", "82501"),
            "08/02/2025",
            "Routine",
            "Out",
            "WYAG",
            "",
            "",
            "",
        ]
        page = results_html(
            WY_HEADERS,
            cells,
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

        with tempfile.TemporaryDirectory() as tmp:
            places = build_fixture(tmp, "wy", page)

        self.assertEqual(1, len(places))
        place = places[0]
        self.assertEqual("", place["ct"])
        self.assertEqual("Out", place["disp"])
        self.assertEqual([-1, -1, -1], [ins["s"] for ins in place["insp"]])
        self.assertEqual(
            ["Out", "In", "Out"], [ins["disp"] for ins in place["insp"]]
        )
        packed = convert_pack_place(place, STATES["wy"])
        self.assertEqual("", packed["county"])
        self.assertEqual("Out", packed["result_text"])
        self.assertEqual(
            ["Out", "In", "Out"],
            [ins["result_text"] for ins in packed["inspections"]],
        )
        self.assertEqual(
            [-1, -1, -1], [ins["score"] for ins in packed["inspections"]]
        )


if __name__ == "__main__":
    unittest.main()
