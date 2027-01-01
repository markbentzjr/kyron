import contextlib
import importlib.util
import io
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
            fields = (
                tuple(field for field in pack_fields if field != "summary")
                if current["pack_availability"] == "staged-local"
                else pack_fields
            )
            with self.subTest(region=current["regionId"]):
                rebuilt = generated_by_region[current["regionId"]]
                self.assertEqual(
                    {key: current.get(key) for key in fields},
                    {key: rebuilt.get(key) for key in fields},
                )

    def test_check_matrix_rejects_stale_generated_content(self):
        payload = json.loads(coverage_pipeline.ASSET.read_text(encoding="utf-8"))
        with tempfile.TemporaryDirectory() as temp_dir:
            matrix = Path(temp_dir) / "matrix.md"
            matrix.write_text("stale content\n", encoding="utf-8")
            with patch.object(coverage_pipeline, "MATRIX", matrix):
                self.assertFalse(coverage_pipeline.check_matrix(payload))

    def test_sfi_local_packs_are_staged_and_scoped_honestly(self):
        rows = {
            row["state"]: row for row in coverage_pipeline.registry()
        }
        for state, source_id in (("ND", "nd-doh"), ("WY", "wy-wda")):
            with self.subTest(state=state):
                row = rows[state]
                source = next(
                    s for s in row["sources"] if s["id"] == source_id
                )
                self.assertEqual("built", row["pack_status"])
                self.assertEqual("staged-local", row["pack_availability"])
                self.assertIsNone(row["pack_manifest_url"])
                self.assertEqual("", row["artifact_verified"])
                self.assertEqual("not-published", row["pack_host_status"])
                self.assertEqual("source-verified", source["status"])
                self.assertIn("Partial", row["summary"])
                self.assertIn("not downloadable", row["summary"])

        nd_source = next(
            s for s in rows["ND"]["sources"] if s["id"] == "nd-doh"
        )
        self.assertIn("PublicInspectionSearch.aspx", nd_source["website"])
        self.assertIn("five local health units", nd_source["coverage"])

        wy_source = next(
            s for s in rows["WY"]["sources"] if s["id"] == "wy-wda"
        )
        self.assertIn("City of Laramie", wy_source["coverage"])
        self.assertIn("Routine inspections only", wy_source["restrictions"])

    def test_wyoming_scope_restrictions_and_staged_pack_are_exact(self):
        expected_coverage = (
            "WDA-administered areas; excludes local health departments in "
            "Laramie, Natrona, Sublette, Sweetwater and Teton Counties, and "
            "the City of Laramie"
        )
        expected_restrictions = (
            "Routine inspections only; follow-up and other inspection types "
            "are not included. No redistribution terms verified; "
            "address-level geocodes are unresolved."
        )
        asset = json.loads(coverage_pipeline.ASSET.read_text(encoding="utf-8"))
        registries = {
            "generated": coverage_pipeline.registry(),
            "checked-in asset": asset["jurisdictions"],
        }

        for label, rows in registries.items():
            with self.subTest(registry=label):
                row = next(row for row in rows if row["state"] == "WY")
                source = next(
                    s for s in row["sources"] if s["id"] == "wy-wda"
                )
                self.assertEqual(expected_coverage, source["coverage"])
                self.assertEqual(expected_restrictions, source["restrictions"])
                self.assertIn(
                    "follow-up and other inspection types are not included",
                    source["restrictions"],
                )
                self.assertEqual("built", row["pack_status"])
                self.assertEqual("staged-local", row["pack_availability"])
                self.assertIsNone(row["pack_manifest_url"])
                self.assertEqual("", row["artifact_verified"])
                self.assertEqual("not-published", row["pack_host_status"])
                self.assertIn("not downloadable", row["summary"])
                self.assertIn("not downloadable", source["notes"])

        matrix = coverage_pipeline.render_matrix_text(asset)
        wyoming_section = matrix.split("## Wyoming (WY)", 1)[1].split("\n## ", 1)[0]
        self.assertIn(expected_coverage, wyoming_section)
        self.assertIn(expected_restrictions, wyoming_section)

    def test_registry_generation_keeps_city_pack_sources(self):
        generated = {
            source["id"]: source
            for row in coverage_pipeline.registry()
            for source in row["sources"]
        }
        self.assertTrue(
            {"mi-detroit", "ky-louisville", "oh-cincinnati"} <= generated.keys()
        )
        for source_id in (
            "mi-detroit",
            "ky-louisville",
            "oh-cincinnati",
            "il-chicago",
        ):
            with self.subTest(source=source_id):
                self.assertEqual("pack-built", generated[source_id]["status"])

    def test_registry_generation_matches_checked_in_source_ids(self):
        asset = json.loads(coverage_pipeline.ASSET.read_text(encoding="utf-8"))
        checked_in = {
            source["id"]
            for row in asset["jurisdictions"]
            for source in row["sources"]
        }
        generated = {
            source["id"]
            for row in coverage_pipeline.registry()
            for source in row["sources"]
        }
        self.assertEqual(checked_in, generated)

    def test_unavailable_sources_use_unknown_models_and_specific_next_steps(self):
        unavailable = [
            source
            for row in coverage_pipeline.registry()
            for source in row["sources"]
            if source["status"] in {"official-link-only", "blocked"}
        ]

        self.assertTrue(unavailable)
        for source in unavailable:
            with self.subTest(source=source["id"]):
                self.assertEqual("UNKNOWN", source["result_model"])
                self.assertTrue(source["next_step"])
                self.assertNotEqual(
                    coverage_pipeline.source_next_step(source),
                    "Verify a reproducible official feed or document the records-request path; "
                    "do not offer data before that.",
                )

    def test_kentucky_registry_uses_official_sources_and_records_license(self):
        kentucky = next(
            row for row in coverage_pipeline.registry() if row["state"] == "KY"
        )
        fragmented = next(s for s in kentucky["sources"] if s["id"] == "ky-fragmented")
        louisville = next(s for s in kentucky["sources"] if s["id"] == "ky-louisville")

        self.assertEqual(
            "https://www.chfs.ky.gov/agencies/dph/dphps/fsb/Pages/retailfoodprogram.aspx",
            fragmented["website"],
        )
        self.assertEqual("2027-01-01", fragmented["verified"])
        self.assertEqual("UNKNOWN", fragmented["result_model"])
        self.assertIn("CDPEHS", fragmented["next_step"])
        self.assertIn("PDDL", louisville["notes"])
        self.assertIn("permits copying", louisville["notes"])
        self.assertIn("hub.arcgis.com/datasets/LOJIC::", louisville["website"])
        self.assertEqual("2027-01-01", louisville["verified"])
        self.assertEqual("SCORE_100_HIGH", louisville["result_model"])
        minnesota_matrix = coverage_pipeline.render_matrix_text(
            {
                "generated": "2027-01-01",
                "jurisdictions": coverage_pipeline.registry(),
            }
        )
        self.assertIn(
            "Next step: Identify delegated local health agencies outside Minneapolis",
            minnesota_matrix,
        )

    def test_artifact_scope_counts_are_derived_from_canonical_registry(self):
        payload = {"jurisdictions": coverage_pipeline.registry()}

        counts = coverage_pipeline.coverage_counts(payload)

        self.assertEqual(29, counts["downloadable"])
        self.assertEqual(30, counts["installable"])
        self.assertEqual(9, counts["statewide"])
        self.assertEqual(8, counts["statewide_downloadable"])
        self.assertEqual(1, counts["statewide_bundled"])
        self.assertEqual(17, counts["partial"])
        self.assertEqual(4, counts["proof"])
        self.assertEqual(2, counts["staged_partial"])
        self.assertEqual(18, counts["no_pack"])
        self.assertEqual(20, counts["without_installable"])

    def test_matrix_renders_derived_scope_counts_and_warnings(self):
        matrix = coverage_pipeline.render_matrix_text(
            {
                "generated": "2026-12-16",
                "jurisdictions": coverage_pipeline.registry(),
            }
        )

        self.assertIn("**29** states have a verified downloadable pack.", matrix)
        self.assertIn("**30 of 50** states have artifact-backed data", matrix)
        self.assertIn("**9 statewide**", matrix)
        self.assertIn("**1** integrated/bundled state plus **8** verified downloadable statewide packs", matrix)
        self.assertIn("**17 partial-jurisdiction**", matrix)
        self.assertIn("**4 bounded proof**", matrix)
        self.assertIn("**18** states have no integrated or downloadable artifact", matrix)
        self.assertIn("partial — NOT statewide coverage", matrix)
        self.assertIn("bounded proof/sample — NOT statewide or full-source coverage", matrix)

    def count_claim_text(self, counts):
        return (
            f"{counts['downloadable']} states have verified downloadable packs. "
            f"{counts['installable']} of 50 states have artifact-backed data: "
            f"{counts['statewide']} statewide, {counts['partial']} partial, "
            f"{counts['proof']} bounded proof. "
            f"{counts['staged_partial']} more states have partial staged-local packs. "
            f"{counts['no_pack']} states have no integrated or downloadable artifact. "
            f"{counts['without_installable']} states have no installable artifact."
        )

    def write_public_count_docs(self, temp_dir, readme_text, changelog_text):
        readme = Path(temp_dir) / "README.md"
        changelog = Path(temp_dir) / "CHANGELOG.md"
        readme.write_text(readme_text, encoding="utf-8")
        changelog.write_text(changelog_text, encoding="utf-8")
        return readme, changelog

    def test_public_count_claims_match_canonical_registry(self):
        payload = json.loads(coverage_pipeline.ASSET.read_text(encoding="utf-8"))

        with contextlib.redirect_stdout(io.StringIO()):
            result = coverage_pipeline.check_public_count_claims(payload)

        self.assertTrue(result)

    def test_public_count_claims_reject_stale_and_contradictory_counts(self):
        payload = {"jurisdictions": coverage_pipeline.registry()}
        counts = coverage_pipeline.coverage_counts(payload)
        claim_text = self.count_claim_text(counts)
        readme_text = (
            claim_text
            + "\n\n18 states have no installable artifact.\n"
            + "9 statewide, 16 partial, 4 bounded proof.\n"
        )
        changelog_text = (
            "## [Unreleased]\n\n### Changed\n- Current coverage count: "
            + claim_text
            + "\n\n## [2.5.2] - 2027-01-01\n"
        )

        with tempfile.TemporaryDirectory() as temp_dir:
            readme, changelog = self.write_public_count_docs(
                temp_dir,
                readme_text,
                changelog_text,
            )
            output = io.StringIO()
            with patch.object(coverage_pipeline, "README", readme):
                with patch.object(coverage_pipeline, "CHANGELOG", changelog):
                    with contextlib.redirect_stdout(output):
                        result = coverage_pipeline.check_public_count_claims(payload)

        self.assertFalse(result)
        self.assertIn("states without installable artifacts count drifted", output.getvalue())
        self.assertIn("expected 20, found 20, 18", output.getvalue())
        self.assertIn(
            "statewide/partial/proof artifact-backed split count drifted",
            output.getvalue(),
        )

    def test_public_count_claims_ignore_released_changelog_history(self):
        payload = {"jurisdictions": coverage_pipeline.registry()}
        counts = coverage_pipeline.coverage_counts(payload)
        claim_text = self.count_claim_text(counts)
        changelog_text = (
            "## [Unreleased]\n\n### Changed\n- Current coverage count: "
            + claim_text
            + "\n\n## [2.3.0] - 2026-11-18\n\n"
            + "29 of 50 states have artifact-backed data: 9 statewide, "
            + "16 partial, 4 bounded proof. 18 states have no installable artifact.\n"
        )

        with tempfile.TemporaryDirectory() as temp_dir:
            readme, changelog = self.write_public_count_docs(
                temp_dir,
                self.count_claim_text(counts),
                changelog_text,
            )
            with patch.object(coverage_pipeline, "README", readme):
                with patch.object(coverage_pipeline, "CHANGELOG", changelog):
                    with contextlib.redirect_stdout(io.StringIO()):
                        result = coverage_pipeline.check_public_count_claims(payload)

        self.assertTrue(result)

    def test_gate_rejects_scope_availability_mismatch(self):
        rows = coverage_pipeline.registry()
        alabama = next(row for row in rows if row["state"] == "AL")
        alabama["pack_scope"] = "none"

        with contextlib.redirect_stdout(io.StringIO()):
            result = coverage_pipeline.gate({"jurisdictions": rows})

        self.assertEqual(1, result)

    def test_gate_accepts_published_pack_disabled_after_verification_failure(self):
        rows = coverage_pipeline.registry()
        florida = next(row for row in rows if row["state"] == "FL")
        florida["pack_availability"] = "declared-only"
        florida["artifact_verified"] = ""
        florida["pack_host_status"] = "verification-failed"
        florida["pack_host_checked"] = "2027-01-01"
        self.assertIn(
            "artifact not verified; NOT counted as coverage",
            coverage_pipeline.pack_scope_label(florida),
        )

        with contextlib.redirect_stdout(io.StringIO()):
            result = coverage_pipeline.gate({"jurisdictions": rows})

        self.assertEqual(0, result)

    def test_declared_pack_host_reachability_does_not_claim_artifact_verification(self):
        rows = coverage_pipeline.registry()
        florida = next(row for row in rows if row["state"] == "FL")
        florida["pack_availability"] = "declared-only"
        florida["artifact_verified"] = ""
        florida["pack_host_status"] = "reachable"
        florida["pack_host_checked"] = "2027-01-01"

        with contextlib.redirect_stdout(io.StringIO()):
            result = coverage_pipeline.gate({"jurisdictions": rows})
        self.assertEqual(0, result)

        florida["artifact_verified"] = "2027-01-01"
        with contextlib.redirect_stdout(io.StringIO()):
            result = coverage_pipeline.gate({"jurisdictions": rows})
        self.assertEqual(1, result)

    def test_matrix_omits_blank_host_check_date(self):
        matrix = coverage_pipeline.render_matrix_text(
            {
                "generated": "2026-12-16",
                "jurisdictions": coverage_pipeline.registry(),
            }
        )
        self.assertIn("Pack host:** not-published", matrix)
        self.assertNotIn("not-published (checked )", matrix)

    def test_staged_local_metadata_does_not_override_curated_source_status(self):
        payload = json.loads(coverage_pipeline.ASSET.read_text(encoding="utf-8"))
        nd = next(row for row in payload["jurisdictions"] if row["state"] == "ND")
        nd["summary"] = "stale staged summary"
        nd_source = next(s for s in nd["sources"] if s["id"] == "nd-doh")
        nd_source["status"] = "pack-built"
        with tempfile.TemporaryDirectory() as temp_dir:
            asset = Path(temp_dir) / "registry.json"
            asset.write_text(json.dumps(payload), encoding="utf-8")
            with patch.object(coverage_pipeline, "ASSET", asset):
                rebuilt = next(
                    row for row in coverage_pipeline.registry()
                    if row["state"] == "ND"
                )

        source = next(s for s in rebuilt["sources"] if s["id"] == "nd-doh")
        self.assertNotEqual("stale staged summary", rebuilt["summary"])
        self.assertEqual("source-verified", source["status"])

    def test_curated_chicago_source_remains_pack_built_without_promotion(self):
        payload = json.loads(coverage_pipeline.ASSET.read_text(encoding="utf-8"))
        il = next(row for row in payload["jurisdictions"] if row["state"] == "IL")
        il["pack_availability"] = "none"
        with tempfile.TemporaryDirectory() as temp_dir:
            asset = Path(temp_dir) / "registry.json"
            asset.write_text(json.dumps(payload), encoding="utf-8")
            with patch.object(coverage_pipeline, "ASSET", asset):
                rebuilt = next(
                    row for row in coverage_pipeline.registry()
                    if row["state"] == "IL"
                )

        source = next(s for s in rebuilt["sources"] if s["id"] == "il-chicago")
        self.assertEqual("pack-built", source["status"])

    def test_detroit_source_uses_its_native_numeric_result_model(self):
        michigan = next(
            row for row in coverage_pipeline.registry() if row["state"] == "MI"
        )
        detroit = next(
            source for source in michigan["sources"] if source["id"] == "mi-detroit"
        )

        self.assertEqual("VIOLATIONS_ONLY", michigan["result_model"])
        self.assertEqual("SCORE_100_HIGH", detroit["result_model"])

    def test_matrix_records_source_audit_provenance_model_url_and_next_step(self):
        matrix = coverage_pipeline.render_matrix_text(
            {
                "generated": "2026-12-31",
                "jurisdictions": coverage_pipeline.registry(),
            }
        )

        self.assertIn("Official jurisdiction / URL", matrix)
        self.assertIn("Access / provenance", matrix)
        self.assertIn("Native model", matrix)
        self.assertIn("official source → harvest pipeline → verified pack artifact", matrix)
        self.assertIn("([official link](https://services.arcgis.com/afSMGVsC7QlRK1kZ/", matrix)
        self.assertIn("Next step:", matrix)

    def test_minneapolis_pack_is_partial_cc0_native_score_coverage(self):
        row = next(row for row in coverage_pipeline.registry() if row["state"] == "MN")
        source = next(s for s in row["sources"] if s["id"] == "mn-minneapolis")

        self.assertEqual("partial", row["pack_scope"])
        self.assertEqual("downloadable-verified", row["pack_availability"])
        self.assertEqual("SCORE_100_HIGH", source["result_model"])
        self.assertEqual("pack-built", source["status"])
        self.assertIn("CC0", source["notes"])
        self.assertIn("Minneapolis only", source["restrictions"])
        self.assertIn("markbentzjr/kyron", row["pack_manifest_url"])



if __name__ == "__main__":
    unittest.main()
