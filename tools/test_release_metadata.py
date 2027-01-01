import tempfile
import unittest
from pathlib import Path

from tools.release_metadata import (
    artifact_names,
    extract_release_notes,
    load_metadata,
    validate_tag,
)


GRADLE = '''
android {
    defaultConfig {
        versionCode = 18
        versionName = "2.5.2"
    }
}
'''

CHANGELOG = '''# Changelog

## [Unreleased]

## [2.5.2] - 2027-01-01

### Added
- Release packaging evidence.

## [2.4.2] - 2026-12-16

### Fixed
- Older entry.
'''


class ReleaseMetadataTests(unittest.TestCase):
    def test_loads_version_and_derives_versioned_artifact_names(self):
        with tempfile.TemporaryDirectory() as td:
            gradle = Path(td) / "build.gradle.kts"
            gradle.write_text(GRADLE, encoding="utf-8")

            meta = load_metadata(gradle)

        self.assertEqual("2.5.2", meta.version_name)
        self.assertEqual(18, meta.version_code)
        self.assertEqual(
            {
                "apk": "Kyron-2.5.2-release.apk",
                "aab": "Kyron-2.5.2-release.aab",
                "checksums": "Kyron-2.5.2-SHA256SUMS",
                "notes": "Kyron-2.5.2-release-notes.md",
                "verification": "Kyron-2.5.2-verification.json",
            },
            artifact_names(meta),
        )

    def test_tag_must_match_version_name_exactly(self):
        with tempfile.TemporaryDirectory() as td:
            gradle = Path(td) / "build.gradle.kts"
            gradle.write_text(GRADLE, encoding="utf-8")
            meta = load_metadata(gradle)

        validate_tag("v2.5.2", meta)
        with self.assertRaisesRegex(ValueError, "does not match"):
            validate_tag("v2.4.2", meta)
        with self.assertRaisesRegex(ValueError, "does not match"):
            validate_tag("2.5.2", meta)

    def test_extracts_only_the_requested_changelog_section(self):
        with tempfile.TemporaryDirectory() as td:
            changelog = Path(td) / "CHANGELOG.md"
            changelog.write_text(CHANGELOG, encoding="utf-8")

            notes = extract_release_notes(changelog, "2.5.2")

        self.assertIn("### Added\n- Release packaging evidence.", notes)
        self.assertNotIn("Older entry", notes)
        self.assertNotIn("[Unreleased]", notes)

    def test_missing_changelog_section_is_an_error(self):
        with tempfile.TemporaryDirectory() as td:
            changelog = Path(td) / "CHANGELOG.md"
            changelog.write_text(CHANGELOG, encoding="utf-8")

            with self.assertRaisesRegex(ValueError, "No changelog section"):
                extract_release_notes(changelog, "9.9.9")


if __name__ == "__main__":
    unittest.main()
