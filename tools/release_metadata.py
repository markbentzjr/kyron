import argparse
import re
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class ReleaseMetadata:
    version_name: str
    version_code: int


def load_metadata(gradle_file: Path) -> ReleaseMetadata:
    text = gradle_file.read_text(encoding="utf-8")
    name = re.search(r'versionName\s*=\s*"([^"]+)"', text)
    code = re.search(r"versionCode\s*=\s*(\d+)", text)
    if not name or not code:
        raise ValueError(f"Could not parse versionName/versionCode from {gradle_file}")
    return ReleaseMetadata(version_name=name.group(1), version_code=int(code.group(1)))


def artifact_names(meta: ReleaseMetadata) -> dict[str, str]:
    base = f"Kyron-{meta.version_name}-release"
    return {
        "apk": f"{base}.apk",
        "aab": f"{base}.aab",
        "checksums": f"Kyron-{meta.version_name}-SHA256SUMS",
        "notes": f"Kyron-{meta.version_name}-release-notes.md",
        "verification": f"Kyron-{meta.version_name}-verification.json",
    }


def validate_tag(tag: str, meta: ReleaseMetadata) -> None:
    expected = f"v{meta.version_name}"
    if tag != expected:
        raise ValueError(
            f"Release tag {tag!r} does not match versionName {meta.version_name!r}; expected {expected!r}."
        )


def extract_release_notes(changelog_file: Path, version_name: str) -> str:
    lines = changelog_file.read_text(encoding="utf-8").splitlines()
    header = re.compile(rf"^## \[{re.escape(version_name)}\]\s+-")
    start = next((i for i, line in enumerate(lines) if header.match(line)), None)
    if start is None:
        raise ValueError(f"No changelog section found for version {version_name}")
    end = next(
        (i for i in range(start + 1, len(lines)) if lines[i].startswith("## [")),
        len(lines),
    )
    body = "\n".join(lines[start + 1:end]).strip()
    if not body:
        raise ValueError(f"Changelog section for version {version_name} is empty")
    return body + "\n"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("command", choices=("print", "check-tag", "write-notes"))
    parser.add_argument("args", nargs="*")
    parser.add_argument("--gradle", type=Path, default=Path("app/build.gradle.kts"))
    parser.add_argument("--changelog", type=Path, default=Path("CHANGELOG.md"))
    ns = parser.parse_args()
    meta = load_metadata(ns.gradle)

    if ns.command == "print":
        names = artifact_names(meta)
        print(f"version_name={meta.version_name}")
        print(f"version_code={meta.version_code}")
        for key, value in names.items():
            print(f"artifact_{key}={value}")
        return 0

    if len(ns.args) != 1:
        parser.error("check-tag TAG or write-notes OUTPUT")
    if ns.command == "check-tag":
        validate_tag(ns.args[0], meta)
        print(f"Release tag matches versionName {meta.version_name}.")
    else:
        output = Path(ns.args[0])
        output.write_text(extract_release_notes(ns.changelog, meta.version_name), encoding="utf-8")
        print(f"Wrote release notes for {meta.version_name} to {output}.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
