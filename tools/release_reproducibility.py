import argparse
import hashlib
import struct
import zipfile
from pathlib import Path


SIGNATURE_BLOCK_EXTENSIONS = (".RSA", ".DSA", ".EC")


def is_signature_block(name: str) -> bool:
    upper = name.upper()
    return upper.startswith("META-INF/") and upper.endswith(SIGNATURE_BLOCK_EXTENSIONS)


def canonical_zip_sha256(path: Path) -> str:
    """Hash an archive payload, excluding only JAR signature blocks.

    Jarsigner embeds the signing time in the RSA block even when the key,
    certificate, source tree, and payload are unchanged. MANIFEST.MF and the
    .SF digest file remain part of the hash because they cover every payload
    entry and must therefore remain stable across a reproducible build.
    """
    digest = hashlib.sha256()
    with zipfile.ZipFile(path) as archive:
        bad = archive.testzip()
        if bad is not None:
            raise ValueError(f"{path} has a corrupt zip entry: {bad}")
        entries = sorted(archive.infolist(), key=lambda item: item.filename)
        for index, info in enumerate(entries):
            if is_signature_block(info.filename):
                continue
            payload = archive.read(info.filename)
            digest.update(info.filename.encode("utf-8"))
            digest.update(struct.pack("<8H", info.compress_type, info.flag_bits, *info.date_time))
            digest.update(struct.pack("<QII", len(payload), info.CRC, index))
            digest.update(hashlib.sha256(payload).digest())
    return digest.hexdigest()


def compare_archives(first: Path, second: Path) -> bool:
    return canonical_zip_sha256(first) == canonical_zip_sha256(second)


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("canonical-hash", "compare"))
    parser.add_argument("archives", nargs="+", type=Path)
    ns = parser.parse_args()

    if ns.command == "canonical-hash" and len(ns.archives) == 1:
        print(canonical_zip_sha256(ns.archives[0]))
        return 0
    if ns.command == "compare" and len(ns.archives) == 2:
        first = canonical_zip_sha256(ns.archives[0])
        second = canonical_zip_sha256(ns.archives[1])
        print(f"first_canonical_sha256={first}")
        print(f"second_canonical_sha256={second}")
        if first == second:
            print("AAB canonical payload reproducible: yes")
            return 0
        print("AAB canonical payload reproducible: no")
        return 1
    parser.error("canonical-hash ARCHIVE or compare FIRST SECOND")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
