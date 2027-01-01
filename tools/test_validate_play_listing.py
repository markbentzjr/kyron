import unittest
from pathlib import Path

from tools.validate_play_listing import EXPECTED_GRAPHICS, png_dimensions, validate


class PlayListingValidationTests(unittest.TestCase):
    def test_repository_play_package_is_complete_and_valid(self):
        self.assertEqual([], validate(Path.cwd()))

    def test_png_dimensions_are_read_without_imaging_dependencies(self):
        asset = Path("play/assets/play-icon-512.png")
        self.assertEqual(EXPECTED_GRAPHICS[asset.name], png_dimensions(asset))


if __name__ == "__main__":
    unittest.main()
