from __future__ import annotations

from pathlib import Path

BINARY_SUFFIXES = {
    ".gif",
    ".ico",
    ".jpeg",
    ".jpg",
    ".pdf",
    ".png",
    ".webp",
    ".zip",
}


def canonical_bytes(path: Path) -> bytes:
    """Return the bytes Git publishes under the repository's LF policy.

    The repository declares ``* text=auto eol=lf`` and explicit binary image/
    archive patterns. Old Windows worktrees may still contain CRLF while Git
    considers them clean. Normalizing text here keeps metadata and release
    packages identical to a fresh checkout without modifying the worktree.
    """
    path = Path(path)
    data = path.read_bytes()
    if path.suffix.lower() in BINARY_SUFFIXES or b"\x00" in data:
        return data
    return data.replace(b"\r\n", b"\n")


def canonical_size(path: Path) -> int:
    return len(canonical_bytes(path))

def stable_path_key(value: str) -> tuple[str, str]:
    """Return a platform-independent key for repository-relative paths."""
    posix = value.replace("\\", "/")
    return (posix.casefold(), posix)
