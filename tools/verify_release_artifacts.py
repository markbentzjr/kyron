import argparse
import hashlib
import json
import re
import subprocess
import struct
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

try:
    from tools.release_reproducibility import canonical_zip_sha256
except ModuleNotFoundError:  # direct execution as python tools/verify_release_artifacts.py
    from release_reproducibility import canonical_zip_sha256

ANDROID = "{http://schemas.android.com/apk/res/android}"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def run(command: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(command, text=True, capture_output=True, check=False)


def require_ok(result: subprocess.CompletedProcess[str], label: str, errors: list[str]) -> str:
    output = (result.stdout or "") + (result.stderr or "")
    if result.returncode != 0:
        errors.append(f"{label} failed with exit {result.returncode}: {output.strip()}")
    return output


def zip_integrity(path: Path) -> bool:
    try:
        with zipfile.ZipFile(path) as archive:
            return archive.testzip() is None
    except zipfile.BadZipFile:
        return False


def parse_aapt_badging(output: str) -> dict:
    package = re.search(
        r"package: name='([^']+)' versionCode='(\d+)' versionName='([^']+)'", output
    )
    if not package:
        raise ValueError("aapt2 badging did not contain package/version metadata")
    sdk = re.search(r"(?:minSdkVersion|sdkVersion):'(\d+)'", output)
    target = re.search(r"targetSdkVersion:'(\d+)'", output)
    permissions = sorted(set(re.findall(r"uses-permission: name='([^']+)'", output)))
    return {
        "package": package.group(1),
        "versionCode": int(package.group(2)),
        "versionName": package.group(3),
        "minSdk": int(sdk.group(1)) if sdk else None,
        "targetSdk": int(target.group(1)) if target else None,
        "permissions": permissions,
    }


def parse_aab_manifest(output: str) -> dict:
    root = ET.fromstring(output)
    uses_sdk = root.find("uses-sdk")
    permissions = sorted(
        node.attrib.get(f"{ANDROID}name", "")
        for node in root.findall("uses-permission")
        if node.attrib.get(f"{ANDROID}name")
    )
    exported = []
    non_exported = []
    for tag in ("activity", "service", "receiver", "provider"):
        for node in root.findall(f"application/{tag}"):
            name = node.attrib.get(f"{ANDROID}name", "")
            if not name:
                continue
            if node.attrib.get(f"{ANDROID}exported") == "true":
                exported.append(name)
            elif node.attrib.get(f"{ANDROID}exported") == "false":
                non_exported.append(name)
    return {
        "package": root.attrib.get("package"),
        "versionCode": int(root.attrib.get(f"{ANDROID}versionCode", "0")),
        "versionName": root.attrib.get(f"{ANDROID}versionName", ""),
        "minSdk": int(uses_sdk.attrib.get(f"{ANDROID}minSdkVersion", "0")) if uses_sdk is not None else None,
        "targetSdk": int(uses_sdk.attrib.get(f"{ANDROID}targetSdkVersion", "0")) if uses_sdk is not None else None,
        "permissions": permissions,
        "exportedComponents": sorted(exported),
        "nonExportedComponents": sorted(non_exported),
    }


def parse_apksigner_sha256(output: str) -> str | None:
    # build-tools releases have used both "Signer #1 certificate ..." and
    # scheme-prefixed forms such as "V2 Signer: certificate ...". Collapse
    # duplicate scheme lines, but refuse contradictory signer certificates.
    matches = re.findall(
        r"(?im)^(?:Signer #\d+|V\d+(?:\.\d+)? Signer):? certificate SHA-256 (?:fingerprint|digest):\s*([0-9a-fA-F]+)\s*$",
        output,
    )
    unique = list(dict.fromkeys(match.lower() for match in matches))
    return unique[0] if len(unique) == 1 else None


def parse_keytool_sha256(output: str) -> str | None:
    match = re.search(r"SHA256:\s*([0-9A-Fa-f:]+)", output)
    return match.group(1).replace(":", "").lower() if match else None


def _length_prefixed(data: bytes, offset: int) -> tuple[bytes, int]:
    if offset + 4 > len(data):
        raise ValueError("truncated length-prefixed value")
    length = struct.unpack_from("<I", data, offset)[0]
    start = offset + 4
    end = start + length
    if end > len(data):
        raise ValueError("truncated length-prefixed payload")
    return data[start:end], end


def _apk_signature_block_certificate_sha256(value: bytes) -> str:
    """Extract the first signer certificate digest from a v2/v3 signature block.

    The APK Signature Scheme block is nested length-prefixed data. Keeping this
    small parser here makes signer evidence independent of apksigner's
    human-readable output spelling, which has changed across build-tools
    releases. apksigner remains the validity gate; this parser only recovers
    the certificate fingerprint for comparison/reporting.
    """
    signers, _ = _length_prefixed(value, 0)
    signer, _ = _length_prefixed(signers, 0)
    signed_data, _ = _length_prefixed(signer, 0)
    _digests, offset = _length_prefixed(signed_data, 0)
    certificates, _offset = _length_prefixed(signed_data, offset)
    certificate, _ = _length_prefixed(certificates, 0)
    return hashlib.sha256(certificate).hexdigest()


def extract_apk_signer_sha256(path: Path) -> str | None:
    """Read the first v2/v3 signer certificate SHA-256 from an APK."""
    data = path.read_bytes()
    eocd = data.rfind(bytes.fromhex("504b0506"), max(0, len(data) - 65557))
    if eocd < 0 or eocd + 22 > len(data):
        return None
    central_directory = struct.unpack_from("<I", data, eocd + 16)[0]
    if central_directory < 24 or central_directory > len(data):
        return None
    footer_size = struct.unpack_from("<Q", data, central_directory - 24)[0]
    if data[central_directory - 16:central_directory] != b"APK Sig Block 42":
        return None
    start = central_directory - (footer_size + 8)
    if start < 0 or struct.unpack_from("<Q", data, start)[0] != footer_size:
        return None

    offset = start + 8
    end = central_directory - 24
    signature_ids = {0x7109871A, 0xF05368C0, 0x1B93AD61}  # v2, v3, v3.1
    while offset + 12 <= end:
        pair_length = struct.unpack_from("<Q", data, offset)[0]
        pair_end = offset + 8 + pair_length
        if pair_length < 4 or pair_end > end:
            return None
        block_id = struct.unpack_from("<I", data, offset + 8)[0]
        value = data[offset + 12:pair_end]
        if block_id in signature_ids:
            try:
                return _apk_signature_block_certificate_sha256(value)
            except (IndexError, ValueError, struct.error):
                return None
        offset = pair_end
    return None


def equal_or_error(errors: list[str], label: str, actual, expected) -> bool:
    if actual != expected:
        errors.append(f"{label}: expected {expected!r}, got {actual!r}")
        return False
    return True


def verify(args: argparse.Namespace) -> tuple[dict, list[str]]:
    apk = Path(args.apk)
    aab = Path(args.aab)
    errors: list[str] = []
    report: dict = {"apk": {}, "aab": {}, "checks": {}}

    for label, path in (("apk", apk), ("aab", aab)):
        if not path.exists():
            errors.append(f"Missing {label}: {path}")
            return report, errors
        report[label]["path"] = str(path)
        report[label]["sizeBytes"] = path.stat().st_size
        report[label]["sha256"] = sha256_file(path)
        report[label]["zipIntegrity"] = zip_integrity(path)
        if not report[label]["zipIntegrity"]:
            errors.append(f"{label} fails ZIP integrity: {path}")

    badging_result = run([args.aapt2, "dump", "badging", str(apk)])
    badging_output = require_ok(badging_result, "aapt2 dump badging", errors)
    try:
        apk_meta = parse_aapt_badging(badging_output)
    except ValueError as exc:
        apk_meta = {}
        errors.append(str(exc))
    report["apk"]["badging"] = apk_meta

    sign_result = run([args.apksigner, "verify", "--print-certs", str(apk)])
    sign_output = require_ok(sign_result, "apksigner verify", errors)
    report["apk"]["apksignerOutput"] = sign_output.strip()[:4000]
    apk_cert = parse_apksigner_sha256(sign_output)
    report["apk"]["signerSource"] = "apksigner" if apk_cert else None
    if not apk_cert:
        apk_cert = extract_apk_signer_sha256(apk)
        report["apk"]["signerSource"] = "apk-signature-block" if apk_cert else None
    report["apk"]["signerSha256"] = apk_cert
    if not apk_cert:
        errors.append("APK signer certificate fingerprint was not found")

    jarsigner_result = run([args.jarsigner, "-verify", str(aab)])
    jarsigner_output = require_ok(jarsigner_result, "jarsigner verify", errors)
    report["aab"]["jarsignerOutput"] = jarsigner_output.strip()
    keytool_result = run([args.keytool, "-printcert", "-jarfile", str(aab)])
    keytool_output = require_ok(keytool_result, "keytool printcert", errors)
    aab_cert = parse_keytool_sha256(keytool_output)
    report["aab"]["signerSha256"] = aab_cert
    if not aab_cert:
        errors.append("AAB signer certificate fingerprint was not found")
    elif apk_cert and aab_cert != apk_cert:
        errors.append(f"APK/AAB signer mismatch: APK {apk_cert}, AAB {aab_cert}")

    manifest_result = run([
        args.java,
        "-jar",
        args.bundletool,
        "dump",
        "manifest",
        "--bundle",
        str(aab),
    ])
    manifest_output = require_ok(manifest_result, "bundletool dump manifest", errors)
    try:
        aab_meta = parse_aab_manifest(manifest_output)
    except (ET.ParseError, ValueError) as exc:
        aab_meta = {}
        errors.append(f"Could not parse AAB manifest: {exc}")
    report["aab"]["manifest"] = aab_meta
    report["aab"]["canonicalPayloadSha256"] = canonical_zip_sha256(aab)

    expected_permissions = sorted(
        permission.strip()
        for permission in args.expected_permissions.split(",")
        if permission.strip()
    )
    expected = {
        "package": args.package,
        "versionCode": args.version_code,
        "versionName": args.version_name,
        "minSdk": args.min_sdk,
        "targetSdk": args.target_sdk,
        "permissions": expected_permissions,
    }
    for source, meta in (("APK badging", apk_meta), ("AAB manifest", aab_meta)):
        for key, expected_value in expected.items():
            if key == "permissions":
                continue
            equal_or_error(errors, f"{source} {key}", meta.get(key), expected_value)
    if apk_meta.get("permissions") != aab_meta.get("permissions"):
        errors.append(
            "APK/AAB permission sets differ: "
            f"APK {apk_meta.get('permissions')}, AAB {aab_meta.get('permissions')}"
        )
    for source, meta in (("APK badging", apk_meta), ("AAB manifest", aab_meta)):
        equal_or_error(errors, f"{source} permissions", meta.get("permissions"), expected_permissions)

    report["expected"] = expected
    report["checks"] = {
        "zipIntegrity": report["apk"].get("zipIntegrity") and report["aab"].get("zipIntegrity"),
        "signatureVerified": bool(apk_cert and aab_cert and apk_cert == aab_cert),
        "metadataMatched": not errors,
    }
    return report, errors


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--apk", required=True)
    parser.add_argument("--aab", required=True)
    parser.add_argument("--aapt2", required=True)
    parser.add_argument("--apksigner", required=True)
    parser.add_argument("--bundletool", required=True)
    parser.add_argument("--java", default="java")
    parser.add_argument("--jarsigner", default="jarsigner")
    parser.add_argument("--keytool", default="keytool")
    parser.add_argument("--package", default="com.kyronapp.kyron")
    parser.add_argument("--version-code", required=True, type=int)
    parser.add_argument("--version-name", required=True)
    parser.add_argument("--min-sdk", default=29, type=int)
    parser.add_argument("--target-sdk", default=36, type=int)
    parser.add_argument(
        "--expected-permissions",
        default=(
            "android.permission.ACCESS_COARSE_LOCATION,"
            "android.permission.ACCESS_FINE_LOCATION,"
            "android.permission.ACCESS_NETWORK_STATE,"
            "android.permission.FOREGROUND_SERVICE,"
            "android.permission.INTERNET,"
            "android.permission.POST_NOTIFICATIONS,"
            "android.permission.RECEIVE_BOOT_COMPLETED,"
            "android.permission.WAKE_LOCK,"
            "com.kyronapp.kyron.DYNAMIC_RECEIVER_NOT_EXPORTED_PERMISSION"
        ),
    )
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()

    report, errors = verify(args)
    report["status"] = "pass" if not errors else "fail"
    report["errors"] = errors
    if args.report:
        args.report.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, sort_keys=True))
    if errors:
        for error in errors:
            print(f"::error::{error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
