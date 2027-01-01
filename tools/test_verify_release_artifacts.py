import unittest

from tools.verify_release_artifacts import (
    parse_aab_manifest,
    parse_aapt_badging,
    parse_keytool_sha256,
    parse_apksigner_sha256,
)


BADGING = """package: name='com.kyronapp.kyron' versionCode='16' versionName='2.5.0' compileSdkVersion='36' compileSdkVersionCodename='16'
sdkVersion:'29'
targetSdkVersion:'36'
uses-permission: name='android.permission.INTERNET'
"""

AAB_MANIFEST = '''<manifest xmlns:android="http://schemas.android.com/apk/res/android" android:versionCode="16" android:versionName="2.5.0" package="com.kyronapp.kyron">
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
        self.assertEqual(16, parsed["versionCode"])
        self.assertEqual("2.5.0", parsed["versionName"])
        self.assertEqual(29, parsed["minSdk"])
        self.assertEqual(36, parsed["targetSdk"])

    def test_parse_modern_aapt_min_sdk_badging_label(self):
        parsed = parse_aapt_badging(BADGING.replace("sdkVersion:'29'", "minSdkVersion:'29'"))
        self.assertEqual(29, parsed["minSdk"])

    def test_parse_aab_manifest(self):
        parsed = parse_aab_manifest(AAB_MANIFEST)
        self.assertEqual("com.kyronapp.kyron", parsed["package"])
        self.assertEqual(16, parsed["versionCode"])
        self.assertEqual("2.5.0", parsed["versionName"])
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


if __name__ == "__main__":
    unittest.main()
