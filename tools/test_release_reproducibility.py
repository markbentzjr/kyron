import tempfile
import unittest
import zipfile
from pathlib import Path

from tools.release_reproducibility import canonical_zip_sha256, compare_archives


def write_zip(path: Path, entries: dict[str, bytes]):
    with zipfile.ZipFile(path, "w") as z:
        for name, payload in entries.items():
            z.writestr(name, payload)


class ReleaseReproducibilityTests(unittest.TestCase):
    def test_signature_block_bytes_are_excluded_from_canonical_hash(self):
        with tempfile.TemporaryDirectory() as td:
            one = Path(td) / "one.aab"
            two = Path(td) / "two.aab"
            common = {
                "manifest/AndroidManifest.xml": b"manifest",
                "META-INF/MANIFEST.MF": b"same digests",
                "META-INF/UPLOAD.SF": b"same signature digests",
            }
            write_zip(one, common | {"META-INF/UPLOAD.RSA": b"signature at time one"})
            write_zip(two, common | {"META-INF/UPLOAD.RSA": b"signature at time two"})

            self.assertEqual(canonical_zip_sha256(one), canonical_zip_sha256(two))
            self.assertTrue(compare_archives(one, two))

    def test_payload_difference_is_not_reproducible(self):
        with tempfile.TemporaryDirectory() as td:
            one = Path(td) / "one.aab"
            two = Path(td) / "two.aab"
            write_zip(one, {"classes.dex": b"one"})
            write_zip(two, {"classes.dex": b"two"})

            self.assertNotEqual(canonical_zip_sha256(one), canonical_zip_sha256(two))
            self.assertFalse(compare_archives(one, two))


if __name__ == "__main__":
    unittest.main()
