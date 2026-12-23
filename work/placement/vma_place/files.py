"""What a file is to a run: its hash, and whether it belongs to the run's own folders."""

from __future__ import annotations
import hashlib, os
from pathlib import Path
from .paths import MAIN, REPO

_SEEN: dict = {}


def sha256(path: Path) -> str:
    """Hashed once per process while size and time stay the same."""
    st = os.stat(path)
    k = (os.path.realpath(path), st.st_size, st.st_mtime_ns)
    if k not in _SEEN:
        with open(path, "rb") as f:
            _SEEN[k] = hashlib.file_digest(f, "sha256").hexdigest()
    return _SEEN[k]


def machine_file(p: str) -> bool:
    """Compiled Python and installed packages: they differ by machine, so they are not recorded as inputs."""
    return "/__pycache__/" in p or "/site-packages/" in p or "/.venv" in p or p.endswith(".pyc")


def outside(paths: list[str]) -> list[str]:
    """Data read from outside the run's folders. Allowed: installed packages, and code or environments a copy links
    to."""
    folders = [r / d for r in (REPO, MAIN) for d in ("work/ocr", "work/core")]
    linked = tuple(str(f.resolve()) + "/" for f in folders if f.exists())
    return [
        p for p in paths if not machine_file(p) and not p.endswith("/.env") and not p.startswith(linked or ("\0",))
    ]
