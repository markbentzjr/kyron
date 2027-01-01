import gzip
import importlib.util
import os
import sqlite3
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PATH = ROOT / "tools" / "coverage" / "verify_pack_artifacts.py"
SPEC = importlib.util.spec_from_file_location("verify_pack_artifacts", PATH)
verifier = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(verifier)


def manifest(sha="a" * 64):
    return {
        "regionId": "us-mn",
        "schemaVersion": 2,
        "placeCount": 1,
        "datasetVersion": "2027-01-01.1",
        "full": {"file": "us-mn.db.gz", "bytes": 10, "sha256": sha},
    }


def sqlite_pack_bytes(region="us-mn", version="2027-01-01.1", place_count=1):
    with tempfile.TemporaryDirectory() as td:
        db_path = os.path.join(td, "pack.db")
        con = sqlite3.connect(db_path)
        cur = con.cursor()
        cur.execute("CREATE TABLE pack_meta(k TEXT PRIMARY KEY, v TEXT)")
        cur.executemany("INSERT INTO pack_meta VALUES (?,?)", [
            ("region_id", region), ("dataset_version", version),
            ("schema_version", "2"), ("place_count", str(place_count)),
        ])
        cur.execute("CREATE TABLE places(id TEXT, lat REAL, geo_prov TEXT)")
        cur.execute("CREATE TABLE inspections(place_id TEXT)")
        for i in range(place_count):
            cur.execute("INSERT INTO places VALUES (?,?,?)", (f"p{i}", 1.0, "test-source"))
        con.commit(); con.close()
        with open(db_path, "rb") as f:
            return gzip.compress(f.read(), mtime=0)


class VerifyPackArtifactsTest(unittest.TestCase):
    def test_manifest_shape_accepts_schema2_full_block(self):
        self.assertEqual([], verifier.manifest_errors("us-mn", manifest()))

    def test_manifest_shape_rejects_missing_or_wrong_chain_fields(self):
        broken = manifest()
        broken["regionId"] = "us-ca"
        broken["schemaVersion"] = 1
        broken["full"]["sha256"] = "not-a-sha"
        errors = verifier.manifest_errors("us-mn", broken)
        self.assertTrue(any("regionId" in e for e in errors))
        self.assertTrue(any("schemaVersion" in e for e in errors))
        self.assertTrue(any("sha256" in e for e in errors))

    def test_zero_place_manifest_is_not_usable_verified_data(self):
        errors = verifier.manifest_errors("us-mn", manifest())
        self.assertEqual([], errors)
        empty = manifest()
        empty["placeCount"] = 0
        self.assertTrue(any("zero" in e for e in verifier.manifest_errors("us-mn", empty)))

    def test_signed_index_delta_must_match_manifest_delta(self):
        base = "https://github.com/example/kyron/releases/download/data-packs"
        m = manifest()
        m["delta"] = {"file": "delta.json.gz", "bytes": 5, "sha256": "c" * 64,
                      "fromVersion": "2026-01-01.1"}
        cache = {base: {"ok": True, "detail": "signed index verified", "index": {"packs": {"us-mn": {
            "file": "us-mn.db.gz", "bytes": 10, "sha256": "a" * 64,
            "delta": {"file": "delta.json.gz", "bytes": 5, "sha256": "d" * 64},
        }}}}}
        errors = verifier.signed_index_errors(base, "us-mn", m, "unused.pem", cache)
        self.assertEqual(1, len(errors))
        self.assertIn("delta.sha256", errors[0])

    def test_sqlite_payload_must_match_manifest_and_positive_count(self):
        m = manifest()
        errors, info = verifier.pack_content_errors(sqlite_pack_bytes(), m)
        self.assertEqual([], errors)
        self.assertEqual(1, info["db_places"])
        mismatch = manifest()
        mismatch["placeCount"] = 2
        errors, _info = verifier.pack_content_errors(sqlite_pack_bytes(), mismatch)
        self.assertTrue(any("place_count" in e for e in errors))
        self.assertTrue(any("places count" in e for e in errors))

    def test_release_base_only_applies_to_release_asset_urls(self):
        url = "https://github.com/markbentzjr/kyron/releases/download/data-packs/us-mn.manifest.json"
        self.assertEqual(
            "https://github.com/markbentzjr/kyron/releases/download/data-packs",
            verifier.release_base(url),
        )
        self.assertIsNone(verifier.release_base("https://example.test/us-mn.manifest.json"))

    def test_signed_index_entry_must_match_manifest_checksum(self):
        base = "https://github.com/example/kyron/releases/download/data-packs"
        cache = {
            base: {
                "ok": True,
                "detail": "signed index verified",
                "index": {"packs": {"us-mn": {
                    "file": "us-mn.db.gz", "bytes": 10, "sha256": "b" * 64,
                }}},
            }
        }
        errors = verifier.signed_index_errors(base, "us-mn", manifest(), "unused.pem", cache)
        self.assertEqual(1, len(errors))
        self.assertIn("sha256", errors[0])

    def test_report_states_pass_count(self):
        report = verifier.render_report([
            {
                "region": "us-mn",
                "manifest_url": "https://example.test/us-mn.manifest.json",
                "dataset_version": "2027-01-01.1",
                "ok": True,
                "errors": [],
                "places": 1,
                "bytes": 2,
                "sha256": "a" * 64,
            },
            {"region": "us-ca", "ok": False, "errors": ["bad"], "places": None, "bytes": None, "sha256": ""},
        ], checked="2027-01-01")
        self.assertIn("**1/2 packs passed", report)
        self.assertIn("`us-mn`", report)
        self.assertIn("| Region | Manifest | Version | Result |", report)
        self.assertIn("`2027-01-01.1`", report)
        self.assertIn("[manifest](https://example.test/us-mn.manifest.json)", report)
        self.assertIn(f"`{'a' * 64}`", report)

    def test_failed_pack_rows_remain_eligible_for_reverification(self):
        payload = {
            "jurisdictions": [
                {
                    "regionId": "us-mn",
                    "pack_status": "published",
                    "pack_manifest_url": "https://example.test/us-mn.manifest.json",
                    "pack_availability": "downloadable-verified",
                },
                {
                    "regionId": "us-ca",
                    "pack_status": "published",
                    "pack_manifest_url": "https://example.test/us-ca.manifest.json",
                    "pack_availability": "declared-only",
                    "pack_host_status": "verification-failed",
                },
                {
                    "regionId": "us-nv",
                    "pack_status": "published",
                    "pack_manifest_url": "https://example.test/us-nv.manifest.json",
                    "pack_availability": "declared-only",
                    "pack_host_status": "unreachable",
                },
            ]
        }

        rows, missing = verifier.eligible_pack_rows(payload)
        self.assertEqual(["us-mn", "us-ca", "us-nv"], [row["regionId"] for row in rows])
        self.assertEqual(set(), missing)

        rows, missing = verifier.eligible_pack_rows(payload, ["us-ca", "us-nv"])
        self.assertEqual(["us-ca", "us-nv"], [row["regionId"] for row in rows])
        self.assertEqual(set(), missing)

    def test_verification_refreshes_dates_and_disables_failed_downloads(self):
        payload = {
            "jurisdictions": [
                {
                    "regionId": "us-mn",
                    "pack_availability": "downloadable-verified",
                    "artifact_verified": "2026-12-31",
                    "pack_host_status": "reachable",
                },
                {
                    "regionId": "us-ca",
                    "pack_availability": "downloadable-verified",
                    "artifact_verified": "2026-12-31",
                    "pack_host_status": "reachable",
                },
            ]
        }

        updated = verifier.apply_verification_results(
            payload,
            [
                {"region": "us-mn", "ok": True, "places": 5_118, "db_inspections": 11_682},
                {"region": "us-ca", "ok": False},
            ],
            checked="2027-01-01",
        )

        self.assertEqual(2, updated)
        self.assertEqual("downloadable-verified", payload["jurisdictions"][0]["pack_availability"])
        self.assertEqual("2027-01-01", payload["jurisdictions"][0]["artifact_verified"])
        self.assertEqual("reachable", payload["jurisdictions"][0]["pack_host_status"])
        self.assertIn("2027-01-01", payload["jurisdictions"][0]["summary"])
        self.assertIn("5,118 places, 11,682 inspections", payload["jurisdictions"][0]["summary"])
        self.assertEqual("declared-only", payload["jurisdictions"][1]["pack_availability"])
        self.assertEqual("", payload["jurisdictions"][1]["artifact_verified"])
        self.assertEqual("verification-failed", payload["jurisdictions"][1]["pack_host_status"])
        self.assertIn("download disabled", payload["jurisdictions"][1]["summary"])


if __name__ == "__main__":
    unittest.main()
