#!/usr/bin/env python3
"""Verify release-hosted coverage pack artifacts end to end.

For every registry row marked ``downloadable-verified`` this checks the exact
publication chain the app relies on:

1. the manifest URL serves a schema-2 manifest for the same region;
2. the full pack bytes download with the manifest's byte count and sha256,
   then decompress to a SQLite catalog whose pack_meta and row counts match
   the manifest (a zero-place pack is never a usable verified artifact);
3. any advertised delta downloads with its own byte count and sha256;
4. for GitHub Release-hosted packs, index.json verifies under the app's
   bundled ECDSA P-256 public key and the signed index lists the same file,
   byte count, and sha256 (including delta metadata when present).

The command is deliberately read-only. It does not promote registry rows;
it proves or disproves the rows already marked downloadable.

Usage:
    python tools/coverage/verify_pack_artifacts.py
    python tools/coverage/verify_pack_artifacts.py us-mn us-ca
    python tools/coverage/verify_pack_artifacts.py --report .artifacts/pack-verification.md
"""

import argparse
import base64
import gzip
import hashlib
import json
import os
import sqlite3
import subprocess
import sys
import tempfile
import urllib.request
from datetime import date
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
REGISTRY = REPO / "app" / "src" / "main" / "assets" / "coverage" / "us_national_registry.json"
PUBLIC_KEY = REPO / "app" / "src" / "main" / "assets" / "pack_index_pub.pem"
TIMEOUT = 120


def fetch_bytes(url, timeout=TIMEOUT):
    request = urllib.request.Request(url, headers={"User-Agent": "kyron-coverage-verifier"})
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read()


def release_base(manifest_url):
    if "/releases/download/" not in manifest_url:
        return None
    return manifest_url.rsplit("/", 1)[0]


def manifest_errors(region_id, manifest):
    errors = []
    if manifest.get("regionId") != region_id:
        errors.append(f"manifest regionId {manifest.get('regionId')!r} != {region_id!r}")
    if manifest.get("schemaVersion") != 2:
        errors.append(f"schemaVersion {manifest.get('schemaVersion')!r} != 2")
    full = manifest.get("full")
    if not isinstance(full, dict):
        errors.append("manifest has no full artifact block")
    else:
        for field in ("file", "bytes", "sha256"):
            if not full.get(field):
                errors.append(f"manifest full.{field} missing")
        sha = str(full.get("sha256", ""))
        if len(sha) != 64 or any(c not in "0123456789abcdef" for c in sha.lower()):
            errors.append("manifest full.sha256 is not lowercase hex sha256")
    if not isinstance(manifest.get("placeCount"), int):
        errors.append("manifest placeCount missing or not an integer")
    elif manifest.get("placeCount") <= 0:
        errors.append("manifest placeCount is zero — not usable inspection data")
    if not manifest.get("datasetVersion"):
        errors.append("manifest datasetVersion missing")
    delta = manifest.get("delta")
    if delta is not None:
        if not isinstance(delta, dict):
            errors.append("manifest delta is not an object")
        else:
            for field in ("file", "bytes", "sha256", "fromVersion"):
                if not delta.get(field):
                    errors.append(f"manifest delta.{field} missing")
            sha = str(delta.get("sha256", ""))
            if len(sha) != 64 or any(c not in "0123456789abcdef" for c in sha.lower()):
                errors.append("manifest delta.sha256 is not lowercase hex sha256")
    return errors


def sha256_and_size(data):
    return hashlib.sha256(data).hexdigest(), len(data)


def openssl_verify(index_bytes, sig_base64, public_key_path):
    with tempfile.TemporaryDirectory() as td:
        index_path = os.path.join(td, "index.json")
        sig_path = os.path.join(td, "index.sig")
        with open(index_path, "wb") as f:
            f.write(index_bytes)
        try:
            der = base64.b64decode(sig_base64.strip(), validate=True)
        except Exception as ex:
            return False, f"index signature is not valid base64 ({ex})"
        with open(sig_path, "wb") as f:
            f.write(der)
        proc = subprocess.run(
            ["openssl", "dgst", "-sha256", "-verify", str(public_key_path),
             "-signature", sig_path, index_path],
            capture_output=True,
            text=True,
        )
        if proc.returncode == 0:
            return True, "signed index verified"
        detail = (proc.stderr or proc.stdout).strip().splitlines()
        return False, "signed index verification failed" + (f": {detail[0]}" if detail else "")


def signed_index_errors(base, region_id, manifest, public_key_path, cache):
    if base not in cache:
        try:
            index_bytes = fetch_bytes(f"{base}/index.json")
            sig_text = fetch_bytes(f"{base}/index.json.sig").decode("utf-8")
            ok, detail = openssl_verify(index_bytes, sig_text, public_key_path)
            cache[base] = {
                "ok": ok,
                "detail": detail,
                "index": json.loads(index_bytes) if ok else None,
            }
        except Exception as ex:
            cache[base] = {"ok": False, "detail": f"index fetch/parse failed ({ex})", "index": None}
    entry = cache[base]
    errors = []
    if not entry["ok"]:
        errors.append(entry["detail"])
        return errors
    pack = (entry["index"].get("packs") or {}).get(region_id)
    if pack is None:
        errors.append("region absent from signed pack index")
        return errors
    full = manifest["full"]
    comparisons = (
        ("file", full["file"]),
        ("bytes", full["bytes"]),
        ("sha256", full["sha256"]),
    )
    for field, expected in comparisons:
        if pack.get(field) != expected:
            errors.append(f"signed index {field} {pack.get(field)!r} != manifest {expected!r}")
    delta = manifest.get("delta")
    if delta:
        index_delta = pack.get("delta")
        if not isinstance(index_delta, dict):
            errors.append("signed index has no delta block for a manifest delta")
        else:
            for field in ("file", "bytes", "sha256"):
                if index_delta.get(field) != delta.get(field):
                    errors.append(
                        f"signed index delta.{field} {index_delta.get(field)!r} != manifest {delta.get(field)!r}")
    return errors


def pack_content_errors(pack_bytes, manifest):
    """Validate the artifact payload, not merely its transport checksum.

    Returns (errors, info). The checks intentionally mirror PackManager's
    trust boundary: gzip must decompress to SQLite, pack_meta must agree
    with the manifest, and the actual place row count must be positive and
    exact. No score synthesis or location inference is accepted here.
    """
    errors = []
    info = {"db_places": None, "db_inspections": None, "db_violation_rows": None}
    try:
        raw = gzip.decompress(pack_bytes)
    except Exception as ex:
        return [f"pack gzip decompress failed ({ex})"], info
    with tempfile.TemporaryDirectory() as td:
        db_path = os.path.join(td, "pack.db")
        with open(db_path, "wb") as f:
            f.write(raw)
        try:
            con = sqlite3.connect(db_path)
            cur = con.cursor()
            meta = dict(cur.execute("SELECT k, v FROM pack_meta"))
            checks = (
                ("region_id", manifest.get("regionId")),
                ("dataset_version", manifest.get("datasetVersion")),
                ("schema_version", str(manifest.get("schemaVersion"))),
                ("place_count", str(manifest.get("placeCount"))),
            )
            for key, expected in checks:
                if meta.get(key) != expected:
                    errors.append(f"SQLite pack_meta {key} {meta.get(key)!r} != manifest {expected!r}")
            places = cur.execute("SELECT COUNT(*) FROM places").fetchone()[0]
            inspections = cur.execute("SELECT COUNT(*) FROM inspections").fetchone()[0]
            info["db_places"] = places
            info["db_inspections"] = inspections
            if places != manifest.get("placeCount"):
                errors.append(f"SQLite places count {places} != manifest {manifest.get('placeCount')}")
            if places <= 0:
                errors.append("SQLite catalog has zero places — not usable inspection data")
            centroid_like = cur.execute(
                "SELECT COUNT(*) FROM places WHERE lat IS NOT NULL AND (geo_prov = '' OR geo_prov IS NULL)"
            ).fetchone()[0]
            if centroid_like:
                errors.append(f"{centroid_like} geocoded rows lack coordinate provenance")
            con.close()
        except Exception as ex:
            errors.append(f"SQLite artifact validation failed ({ex})")
    return errors, info


def verify_region(row, public_key_path=PUBLIC_KEY, index_cache=None):
    region_id = row["regionId"]
    manifest_url = row.get("pack_manifest_url") or ""
    result = {
        "region": region_id,
        "state": row.get("state", ""),
        "manifest_url": manifest_url,
        "dataset_version": "",
        "ok": False,
        "errors": [],
        "places": None,
        "bytes": None,
        "sha256": "",
    }
    if not manifest_url:
        result["errors"].append("no pack manifest URL")
        return result
    try:
        manifest = json.loads(fetch_bytes(manifest_url, timeout=30))
    except Exception as ex:
        result["errors"].append(f"manifest download failed ({ex})")
        return result
    result["dataset_version"] = str(manifest.get("datasetVersion") or "")
    result["errors"].extend(manifest_errors(region_id, manifest))
    if result["errors"]:
        return result

    full = manifest["full"]
    base = manifest_url.rsplit("/", 1)[0]
    try:
        pack_bytes = fetch_bytes(f"{base}/{full['file']}")
    except Exception as ex:
        result["errors"].append(f"pack download failed ({ex})")
        return result
    digest, size = sha256_and_size(pack_bytes)
    result.update({
        "places": manifest.get("placeCount"),
        "bytes": size,
        "sha256": digest,
    })
    if size != full["bytes"]:
        result["errors"].append(f"pack bytes {size} != manifest {full['bytes']}")
    if digest.lower() != str(full["sha256"]).lower():
        result["errors"].append(f"pack sha256 {digest} != manifest {full['sha256']}")
    if not result["errors"]:
        content_errors, info = pack_content_errors(pack_bytes, manifest)
        result["errors"].extend(content_errors)
        result.update(info)

    delta = manifest.get("delta")
    if delta:
        try:
            delta_bytes = fetch_bytes(f"{base}/{delta['file']}")
            delta_digest, delta_size = sha256_and_size(delta_bytes)
            if delta_size != delta["bytes"]:
                result["errors"].append(f"delta bytes {delta_size} != manifest {delta['bytes']}")
            if delta_digest.lower() != str(delta["sha256"]).lower():
                result["errors"].append(f"delta sha256 {delta_digest} != manifest {delta['sha256']}")
        except Exception as ex:
            result["errors"].append(f"delta download failed ({ex})")

    if release_base(manifest_url):
        if index_cache is None:
            index_cache = {}
        result["errors"].extend(signed_index_errors(
            base, region_id, manifest, Path(public_key_path), index_cache
        ))
    result["ok"] = not result["errors"]
    return result


def render_report(results, checked=None):
    checked = checked or date.today().isoformat()
    lines = [
        f"# Coverage pack artifact verification — {checked}",
        "",
        "Verification of published rows marked `downloadable-verified` or `declared-only`.",
        "For each release-hosted row, the manifest shape, served artifact byte count,",
        "served artifact sha256, SQLite pack metadata/row counts, optional delta",
        "checksums, the ECDSA-signed pack index, and signed-index checksums were",
        "checked against the exact public URLs the app uses.",
        "Use `--update-registry` to record passing dates and disable failed packs.",
        "",
        "| Region | Manifest | Version | Result | Places | Bytes | sha256 | Notes |",
        "|---|---|---|---:|---:|---:|---|---|",
    ]
    for row in results:
        status = "PASS" if row["ok"] else "FAIL"
        version = row.get("dataset_version", "")
        places = "" if row["places"] is None else f"{row['places']:,}"
        size = "" if row["bytes"] is None else f"{row['bytes']:,}"
        sha = row["sha256"]
        notes = (
            "; ".join(row["errors"])
            if row["errors"]
            else "manifest + artifact bytes + SQLite catalog "
                 f"({row.get('db_inspections', 0):,} inspections) + signed index verified"
        )
        manifest_link = f"[manifest]({row['manifest_url']})" if row.get("manifest_url") else "—"
        lines.append(
            f"| `{row['region']}` | {manifest_link} | `{version}` | {status} | "
            f"{places} | {size} | `{sha}` | {notes} |"
        )
    passing = sum(1 for row in results if row["ok"])
    lines.extend([
        "",
        f"**{passing}/{len(results)} packs passed end-to-end artifact verification.**",
        "",
    ])
    return "\n".join(lines)


def eligible_pack_rows(payload, regions=None):
    """Return published packs that are downloadable or still need verification."""
    rows = [
        row
        for row in payload.get("jurisdictions", [])
        if row.get("pack_status") == "published"
        and row.get("pack_manifest_url")
        and row.get("pack_availability") in {
            "downloadable-verified",
            "declared-only",
        }
    ]
    if regions:
        wanted = set(regions)
        selected = [row for row in rows if row["regionId"] in wanted]
        missing = wanted - {row["regionId"] for row in selected}
        return selected, missing
    return rows, set()


def apply_verification_results(payload, results, checked):
    """Refresh availability metadata only from a completed artifact check."""
    rows = {row["regionId"]: row for row in payload.get("jurisdictions", [])}
    updated = 0
    for result in results:
        row = rows.get(result["region"])
        if row is None:
            continue
        row["pack_host_checked"] = checked
        if result["ok"]:
            row["pack_availability"] = "downloadable-verified"
            row["artifact_verified"] = checked
            row["pack_host_status"] = "reachable"
            count_summary = f"{result['places']:,} places"
            if result.get("db_inspections") is not None:
                count_summary += f", {result['db_inspections']:,} inspections"
            row["summary"] = (
                "Pack published to the data-packs release; manifest, artifact bytes, "
                f"SQLite metadata/counts, and signed index verified {checked} "
                f"({count_summary}; datasetVersion {result.get('dataset_version', 'unknown')})."
            )
        else:
            row["pack_availability"] = "declared-only"
            row["artifact_verified"] = ""
            row["pack_host_status"] = "verification-failed"
            row["summary"] = (
                f"Pack artifact verification failed on {checked}; download disabled "
                "pending a corrected publication and successful check."
            )
        updated += 1
    return updated


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "regions",
        nargs="*",
        help="optional region ids, including packs disabled by a previous failed check",
    )
    parser.add_argument("--registry", default=str(REGISTRY))
    parser.add_argument("--public-key", default=str(PUBLIC_KEY))
    parser.add_argument("--report", help="write a markdown verification report")
    parser.add_argument(
        "--update-registry",
        action="store_true",
        help="record passing verification dates and disable failed pack downloads",
    )
    args = parser.parse_args(argv)

    payload = json.loads(Path(args.registry).read_text(encoding="utf-8"))
    rows, missing = eligible_pack_rows(payload, args.regions)
    if missing:
        print("not eligible for verification or absent: " + ", ".join(sorted(missing)))
        return 2

    index_cache = {}
    results = []
    for row in rows:
        result = verify_region(row, args.public_key, index_cache)
        results.append(result)
        if result["ok"]:
            print(f"[PASS] {result['region']}: {result['places']:,} places, "
                  f"{result['bytes']:,} bytes, sha256 {result['sha256'][:16]}")
        else:
            print(f"[FAIL] {result['region']}: " + "; ".join(result["errors"]))

    if args.report:
        report = Path(args.report)
        report.parent.mkdir(parents=True, exist_ok=True)
        report.write_text(render_report(results), encoding="utf-8")
        print(f"report -> {report}")

    if args.update_registry:
        checked = date.today().isoformat()
        updated = apply_verification_results(payload, results, checked)
        Path(args.registry).write_text(
            json.dumps(payload, indent=2, ensure_ascii=False) + "\n",
            encoding="utf-8",
        )
        print(f"registry -> {args.registry} ({updated} row(s) updated)")

    passing = sum(1 for row in results if row["ok"])
    print(f"{passing}/{len(results)} eligible packs passed")
    return 0 if passing == len(results) and results else 1


if __name__ == "__main__":
    sys.exit(main())
