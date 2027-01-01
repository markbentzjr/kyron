import argparse
import re
import struct
import sys
from pathlib import Path

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"

EXPECTED_GRAPHICS = {
    "play-icon-512.png": (512, 512),
    "feature-graphic-1024x500.png": (1024, 500),
    "phone-01-home.png": (1080, 2400),
    "phone-02-browse.png": (1080, 2400),
    "phone-03-detail.png": (1080, 2400),
    "phone-04-coverage.png": (1080, 2400),
    "phone-05-map.png": (1080, 2400),
}


def png_dimensions(path: Path) -> tuple[int, int]:
    data = path.read_bytes()
    if len(data) < 24 or not data.startswith(PNG_SIGNATURE) or data[12:16] != b"IHDR":
        raise ValueError(f"{path} is not a PNG with an IHDR header")
    return struct.unpack(">II", data[16:24])


def markdown_section(text: str, title: str) -> str:
    pattern = re.compile(rf"^## {re.escape(title)}\s*$", re.MULTILINE)
    match = pattern.search(text)
    if not match:
        raise ValueError(f"store listing is missing section: {title}")
    start = match.end()
    end = re.search(r"^## ", text[start:], re.MULTILINE)
    return text[start:start + end.start() if end else len(text)].strip()


def field_value(section: str, field: str) -> str:
    match = re.search(rf"^- \*\*{re.escape(field)}:\*\*\s*(.+?)\s*$", section, re.MULTILINE)
    if not match:
        raise ValueError(f"store listing is missing field: {field}")
    value = match.group(1).strip()
    if " — " in value:
        value = value.split(" — ", 1)[0].strip()
    return value


def validate(root: Path) -> list[str]:
    errors: list[str] = []
    listing_path = root / "play" / "store-listing.md"
    notes_path = root / "play" / "release-notes.txt"
    privacy_path = root / "play" / "privacy-policy.md"
    safety_path = root / "play" / "data-safety.md"

    for path in (listing_path, notes_path, privacy_path, safety_path):
        if not path.exists():
            errors.append(f"missing {path}")
    if errors:
        return errors

    listing = listing_path.read_text(encoding="utf-8")
    try:
        fields = markdown_section(listing, "Store presence fields")
        app_name = field_value(fields, "App name")
        privacy_url = field_value(fields, "Privacy policy URL")
        if not app_name or len(app_name) > 30:
            errors.append(f"app name must be 1-30 characters, got {len(app_name)}")
        if privacy_url != "https://github.com/markbentzjr/kyron/blob/main/play/privacy-policy.md":
            errors.append("privacy policy URL does not match play/privacy-policy.md on main")
        short = markdown_section(listing, "Short description")
        full = markdown_section(listing, "Full description")
        if not short or len(short) > 80:
            errors.append(f"short description must be 1-80 characters, got {len(short)}")
        if not full or len(full) > 4000:
            errors.append(f"full description must be 1-4000 characters, got {len(full)}")
        for required_phrase in (
            "does not mean inspection data is integrated",
            "not invented",
            "does not require sign-in",
            "not affiliated with a government agency",
        ):
            if required_phrase not in full:
                errors.append(f"full description missing honesty phrase: {required_phrase}")
    except ValueError as exc:
        errors.append(str(exc))

    notes = notes_path.read_text(encoding="utf-8").strip()
    if not notes or len(notes) > 500:
        errors.append(f"Play release notes must be 1-500 characters, got {len(notes)}")

    privacy = privacy_path.read_text(encoding="utf-8")
    if not privacy.startswith("# Kyron Privacy Policy"):
        errors.append("privacy policy must be clearly titled as a privacy policy")
    for phrase in ("Effective date:", "Contact", "Data retention and deletion", "Network requests"):
        if phrase not in privacy:
            errors.append(f"privacy policy missing required topical section/phrase: {phrase}")

    for name, expected in EXPECTED_GRAPHICS.items():
        path = root / "play" / "assets" / name
        if not path.exists():
            errors.append(f"missing graphic asset {path}")
            continue
        try:
            actual = png_dimensions(path)
            if actual != expected:
                errors.append(f"{name} dimensions {actual[0]}x{actual[1]}, expected {expected[0]}x{expected[1]}")
        except ValueError as exc:
            errors.append(str(exc))
    return errors


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--root", type=Path, default=Path.cwd())
    args = parser.parse_args()
    errors = validate(args.root)
    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1
    print("Play listing package validation passed")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
