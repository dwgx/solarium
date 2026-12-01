from __future__ import annotations

import argparse
import hashlib
import json
import zipfile
from pathlib import Path

try:
    from tools.archive_bytes import canonical_bytes, stable_path_key
except ModuleNotFoundError:  # Direct execution from tools/.
    from archive_bytes import canonical_bytes, stable_path_key

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_DIST = ROOT / "dist"
SOURCE_NAME = "SOLARIUM-Archive-Source.zip"
BAG_NAME = "SOLARIUM-BagIt.zip"
BAG_ROOT = "SOLARIUM-BagIt"
FIXED_ZIP_TIME = (2026, 12, 1, 0, 0, 0)
EXCLUDED_PARTS = {
    ".git",
    "__pycache__",
    ".pytest_cache",
    ".venv",
    "node_modules",
    "test-results",
    "dist",
}
EXCLUDED_SUFFIXES = {".pyc", ".log"}


def include(path: Path) -> bool:
    relative = path.relative_to(ROOT)
    if any(part in EXCLUDED_PARTS for part in relative.parts):
        return False
    if path.suffix.lower() in EXCLUDED_SUFFIXES:
        return False
    return path.is_file()


def archive_files() -> list[Path]:
    return sorted(
        (path for path in ROOT.rglob("*") if include(path)),
        key=lambda path: stable_path_key(path.relative_to(ROOT).as_posix()),
    )


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def archive_version() -> str:
    package = json.loads((ROOT / "package.json").read_text(encoding="utf-8"))
    version = package.get("version")
    if not isinstance(version, str) or not version:
        raise ValueError("package.json must contain a non-empty string version")
    return version


def write_zip_member(zf: zipfile.ZipFile, name: str, data: bytes) -> None:
    info = zipfile.ZipInfo(name, FIXED_ZIP_TIME)
    info.compress_type = zipfile.ZIP_DEFLATED
    info.create_system = 3
    info.external_attr = 0o100644 << 16
    info.flag_bits |= 0x800
    zf.writestr(info, data, compress_type=zipfile.ZIP_DEFLATED, compresslevel=9)


def build_source_zip(files: list[Path], destination: Path) -> None:
    with zipfile.ZipFile(destination, "w") as zf:
        for path in files:
            write_zip_member(zf, path.relative_to(ROOT).as_posix(), canonical_bytes(path))


def build_bagit_zip(files: list[Path], destination: Path) -> None:
    payload: list[tuple[str, bytes]] = []
    for path in files:
        relative = path.relative_to(ROOT).as_posix()
        payload.append((f"data/{relative}", canonical_bytes(path)))

    manifest = "".join(f"{sha256(data)}  {name}\n" for name, data in payload).encode("utf-8")
    payload_bytes = sum(len(data) for _, data in payload)
    bagit = b"BagIt-Version: 1.0\nTag-File-Character-Encoding: UTF-8\n"
    version = archive_version()
    bag_info = (
        "Source-Organization: SOLARIUM independent archive project (operated by DWGX)\n"
        f"External-Identifier: https://github.com/dwgx/solarium/releases/tag/v{version}\n"
        "Bagging-Date: 2026-12-01\n"
        "Bag-Software-Agent: SOLARIUM tools/package_archive.py\n"
        f"Bag-Group-Identifier: SOLARIUM-v{version}\n"
        "Bag-Count: 1 of 1\n"
        f"Payload-Oxum: {payload_bytes}.{len(payload)}\n"
    ).encode("utf-8")
    tags = [
        ("bagit.txt", bagit),
        ("bag-info.txt", bag_info),
        ("manifest-sha256.txt", manifest),
    ]
    tagmanifest = "".join(f"{sha256(data)}  {name}\n" for name, data in tags).encode("utf-8")

    with zipfile.ZipFile(destination, "w") as zf:
        for name, data in tags:
            write_zip_member(zf, f"{BAG_ROOT}/{name}", data)
        write_zip_member(zf, f"{BAG_ROOT}/tagmanifest-sha256.txt", tagmanifest)
        for name, data in payload:
            write_zip_member(zf, f"{BAG_ROOT}/{name}", data)


def write_checksums(paths: list[Path], destination: Path) -> None:
    lines = [f"{sha256(path.read_bytes())}  {path.name}\n" for path in paths]
    destination.write_text("".join(lines), encoding="utf-8", newline="\n")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build deterministic SOLARIUM source and BagIt archives.")
    parser.add_argument("--dist", type=Path, default=DEFAULT_DIST, help="Output directory")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    dist = args.dist.resolve()
    dist.mkdir(parents=True, exist_ok=True)
    files = archive_files()
    source = dist / SOURCE_NAME
    bag = dist / BAG_NAME
    build_source_zip(files, source)
    build_bagit_zip(files, bag)
    sums = dist / "SHA256SUMS.txt"
    write_checksums([source, bag], sums)
    print(source)
    print(bag)
    print(sums)


if __name__ == "__main__":
    main()
