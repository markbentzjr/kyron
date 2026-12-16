import base64
import binascii
import os
import re
import sys
from pathlib import Path


JKS_MAGIC = b"\xfe\xed\xfe\xed"
PEM_BEGIN = re.compile(rb"-----BEGIN ([A-Z0-9 ]+)-----")
PEM_END = re.compile(rb"-----END ([A-Z0-9 ]+)-----")


def _decode_base64(value: bytes) -> bytes:
    compact = re.sub(rb"\s+", b"", value)
    try:
        return base64.b64decode(compact, validate=True)
    except (binascii.Error, ValueError) as exc:
        raise ValueError("The upload keystore secret is not valid base64.") from exc


def _unwrap_pem(value: bytes) -> bytes | None:
    lines = [line.strip() for line in value.strip().splitlines() if line.strip()]
    if not lines or not lines[0].startswith(b"-----BEGIN "):
        return None

    begin = PEM_BEGIN.fullmatch(lines[0])
    end = PEM_END.fullmatch(lines[-1])
    if begin is None or end is None or begin.group(1) != end.group(1) or len(lines) < 3:
        raise ValueError("The decoded PEM wrapper is malformed.")

    return _decode_base64(b"".join(lines[1:-1]))


def decode_keystore(secret: str) -> bytes:
    value = secret.encode("ascii")
    decoded = _unwrap_pem(value)
    if decoded is None:
        decoded = _decode_base64(value)
        wrapped = _unwrap_pem(decoded)
        if wrapped is not None:
            decoded = wrapped

    if decoded.startswith(JKS_MAGIC) or decoded.startswith(b"\x30"):
        return decoded
    raise ValueError("Decoded data is not a JKS or PKCS12 upload keystore.")


def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: decode_release_keystore.py OUTPUT_PATH", file=sys.stderr)
        return 2

    secret = os.environ.get("KEYSTORE_B64", "")
    if not secret:
        print("::error::Missing KEYSTORE_B64.", file=sys.stderr)
        return 1

    try:
        keystore = decode_keystore(secret)
    except (UnicodeEncodeError, ValueError) as exc:
        print(f"::error::{exc}", file=sys.stderr)
        return 1

    output = Path(sys.argv[1])
    output.write_bytes(keystore)
    os.chmod(output, 0o600)
    print("Decoded upload keystore bytes; validating container and alias with keytool.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
