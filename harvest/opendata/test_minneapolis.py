import importlib.util
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location("opendata_harvest", ROOT / "harvest.py")
harvest = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(harvest)


def row(**kw):
    base = {
        "HealthFacilityIDNumber": "LIC1",
        "FacilityCategory": "RESTAURANT",
        "BusinessName": "TEST CAFE",
        "FullAddress": "100 MAIN ST",
        "City": "Minneapolis",
        "ZipCode": "55401",
        "County": "Hennepin",
        "InspectionType": "Routine",
        "InspectionResult": "Complete",
        "DateOfInspection": 1672531200000,
        "InspectionIDNumber": 42,
        "InspectionScore": 96,
        "ViolationIDNumber": -1,
        "ViolationPoints": 0,
        "Latitude": 44.98,
        "Longitude": -93.27,
    }
    base.update(kw)
    return {"attributes": base}


class MinneapolisNormalizeTest(unittest.TestCase):
    def test_groups_native_score_result_violations_and_source_coordinates(self):
        cfg = harvest.SOURCES["minneapolis"]
        places = harvest.normalize_minneapolis([
            row(),
            row(ViolationIDNumber=7, ViolationPoints=2,
                ViolationPriority="Priority1", ViolationStatus="Observed",
                FoodCodeItem="MN Rule 1", FoodCodeText="Wash hands",
                InspectorComments="Observed violation"),
            row(ViolationIDNumber=8, ViolationPoints=0,
                ViolationPriority="Priority3", ViolationStatus="Corrected on-site",
                FoodCodeItem="MN Rule 2", FoodCodeText="Label food"),
        ], cfg)

        self.assertEqual(1, len(places))
        place = places[0]
        self.assertEqual(96, place["s"])
        self.assertEqual("Complete", place["disp"])
        self.assertEqual((44.98, -93.27), (place["lat"], place["lng"]))
        self.assertEqual("mn-minneapolis-arcgis-latlng", place["gp"])
        self.assertEqual("arcgis-Food_Inspections", place["origin"])
        self.assertEqual(1, len(place["insp"]))
        violations = place["insp"][0]["v"]
        self.assertEqual(2, len(violations))
        self.assertEqual(2, violations[0]["p"])
        self.assertTrue(violations[0]["c"])
        self.assertIn("Wash hands", violations[0]["r"])
        self.assertIn("Inspector comments: Observed violation", violations[0]["r"])
        self.assertFalse(violations[1]["c"])

    def test_config_is_cc0_official_minneapolis_source(self):
        cfg = harvest.SOURCES["minneapolis"]
        self.assertEqual("us-mn", cfg["region"])
        self.assertEqual("SCORE_100_HIGH", cfg["model"])
        self.assertIn("CC0", cfg["attribution"])
        self.assertIn("minneapolismn.gov", cfg["detail"])


if __name__ == "__main__":
    unittest.main()
