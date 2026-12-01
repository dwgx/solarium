from __future__ import annotations

import hashlib
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DIST = ROOT / "dist"
NAME = "SOLARIUM-Archive-Source.zip"
EXCLUDED_PARTS = {".git", "__pycache__", ".pytest_cache", "dist"}


def include(path: Path) -> bool:
    relative = path.relative_to(ROOT)
    if any(part in EXCLUDED_PARTS for part in relative.parts):
        return False
    if path.suffix in {".pyc", ".log"}:
        return False
    return path.is_file()


def main() -> None:
    DIST.mkdir(exist_ok=True)
    archive = DIST / NAME
    with zipfile.ZipFile(archive, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for path in sorted(ROOT.rglob("*")):
            if include(path):
                zf.write(path, path.relative_to(ROOT).as_posix())
    digest = hashlib.sha256(archive.read_bytes()).hexdigest()
    sums = DIST / "SHA256SUMS.txt"
    sums.write_text(f"{digest}  {NAME}\n", encoding="utf-8")
    print(archive)
    print(sums)


if __name__ == "__main__":
    main()
