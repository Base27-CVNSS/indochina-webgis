"""The command line: see modules.py."""

from __future__ import annotations
import sys
from . import modules


def main(argv: list[str] | None = None) -> int:
    return modules.main(list(sys.argv[1:] if argv is None else argv))


if __name__ == "__main__":
    sys.exit(main())
