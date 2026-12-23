"""One results folder for a run made on top of another, for the scores that read a single folder: links, no copies.
The order is table.py's: second look, then the run's own results, then the run underneath.

    python3 work/placement/score/merged.py RUN OUT"""
import sys
from pathlib import Path

run, out = Path(sys.argv[1]).resolve(), Path(sys.argv[2])
base = [run / "second-look", run / "results"] + ([Path((run / "under.txt").read_text().strip())] if (run / "under.txt").exists() else [])
n = [0] * len(base)
if out.exists():
    sys.exit(f"{out} exists")
for k, b in enumerate(base):
    for p in sorted(b.glob("*/*/*.json")):
        to = out / p.relative_to(b)
        if not to.is_symlink():
            to.parent.mkdir(parents=True, exist_ok=True); to.symlink_to(p); n[k] += 1
print(dict(zip([str(b.relative_to(run.parent)) for b in base], n)))
