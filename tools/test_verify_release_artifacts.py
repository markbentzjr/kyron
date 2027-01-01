import hashlib
import struct
import tempfile
import unittest
import zipfile
from pathlib import Path

from tools.verify_release_artifacts import (
    _apk_signature_block_certificate_sha256,
    extract_apk_signer_sha256,
    parse_aab_manifest,
    parse_aapt_badging,
    parse_keytool_sha256,
    parse_apksigner_sha256,
)


BADGING = """package: name='com.kyronapp.kyron' versionCode='17' versionName='2.5.1' compileSdkVersion='36' compileSdkVersionCodename='16'
sdkVersion:'29'
targetSdkVersion:'36'
uses-permission: name='android.permission.INTERNET'
"""

AAB_MANIFEST = '''<manifest xmlns:android="http://schemas.android.com/apk/res/android" android:versionCode="17" android:versionName="2.5.1" package="com.kyronapp.kyron">
  <uses-sdk android:minSdkVersion="29" android:targetSdkVersion="36"/>
  <uses-permission android:name="android.permission.INTERNET"/>
  <application>
    <activity android:name="com.kyronapp.kyron.MainActivity" android:exported="true"/>
    <activity android:name="com.kyronapp.kyron.ui.DetailActivity" android:exported="false"/>
  </application>
</manifest>'''


class VerifyReleaseArtifactParsingTests(unittest.TestCase):
    def test_parse_aapt_badging(self):
        parsed = parse_aapt_badging(BADGING)
        self.assertEqual("com.kyronapp.kyron", parsed["package"])
        self.assertEqual(17, parsed["versionCode"])
        self.assertEqual("2.5.1", parsed["versionName"])
        self.assertEqual(29, parsed["minSdk"])
        self.assertEqual(36, parsed["targetSdk"])

    def test_parse_modern_aapt_min_sdk_badging_label(self):
        parsed = parse_aapt_badging(BADGING.replace("sdkVersion:'29'", "minSdkVersion:'29'"))
        self.assertEqual(29, parsed["minSdk"])

    def test_parse_aab_manifest(self):
        parsed = parse_aab_manifest(AAB_MANIFEST)
        self.assertEqual("com.kyronapp.kyron", parsed["package"])
        self.assertEqual(17, parsed["versionCode"])
        self.assertEqual("2.5.1", parsed["versionName"])
        self.assertEqual(29, parsed["minSdk"])
        self.assertEqual(36, parsed["targetSdk"])
        self.assertIn("android.permission.INTERNET", parsed["permissions"])
        self.assertEqual(
            {"com.kyronapp.kyron.ui.DetailActivity"},
            set(parsed["nonExportedComponents"]),
        )

    def test_parse_certificate_fingerprints(self):
        self.assertEqual(
            "aabbcc",
            parse_apksigner_sha256("Signer #1 certificate SHA-256 fingerprint: AABBCC\n"),
        )
        self.assertEqual(
            "aabbcc",
            parse_apksigner_sha256("Signer #1 certificate SHA-256 digest: AABBCC\n"),
        )
        self.assertEqual(
            "aabbcc",
            parse_keytool_sha256("SHA256: AA:BB:CC\n"),
        )

    def test_parse_scheme_prefixed_apksigner_certificate_fingerprint(self):
        output = (
            "V2 Signer: certificate SHA-256 digest: AABBCC\n"
            "V3 Signer: certificate SHA-256 digest: aabbcc\n"
        )

        self.assertEqual("aabbcc", parse_apksigner_sha256(output))

    def test_contradictory_apksigner_certificates_are_not_accepted(self):
        output = (
            "V2 Signer: certificate SHA-256 digest: AABBCC\n"
            "V3 Signer: certificate SHA-256 digest: DDEEFF\n"
        )

        self.assertIsNone(parse_apksigner_sha256(output))

    def test_parse_v2_signature_block_signer_certificate(self):
        def lp(payload: bytes) -> bytes:
            return struct.pack("<I", len(payload)) + payload

        certificate = b"test x509 certificate bytes"
        digests = lp(lp(b"digest"))
        certificates = lp(lp(certificate))
        attributes = lp(b"")
        signed_data = digests + certificates + attributes
        signer = lp(signed_data) + lp(b"signatures") + lp(b"public key")
        block_value = lp(lp(signer))

        self.assertEqual(
            hashlib.sha256(certificate).hexdigest(),
            _apk_signature_block_certificate_sha256(block_value),
        )

    def test_unsigned_zip_has_no_apk_signature_block_certificate(self):
        with tempfile.TemporaryDirectory() as td:
            apk = Path(td) / "unsigned.apk"
            with zipfile.ZipFile(apk, "w") as archive:
                archive.writestr("classes.dex", b"dex")

            self.assertIsNone(extract_apk_signer_sha256(apk))


if __name__ == "__main__":
    unittest.main()
