"""Does a run give the same answers as an earlier one? Compares, sheet by sheet: the row of sheets.tsv, every verdict
(answer and declined), the second look and the line check. Prints each difference; exit 0 if none, 1 otherwise.
  python3 work/placement/score/same_as.py work/placement/runs/NEW work/placement/runs/all-581-trial"""
import csv, json, sys
from pathlib import Path


def rows(r: Path) -> dict:
    return {x["sheet"]: x for x in csv.DictReader((r / "sheets.tsv").open(), delimiter="\t")}


def verdicts(r: Path) -> dict:
    out = {}
    for f in (r / "results").glob("*/verdict/*.json"):
        v = json.loads(f.read_text()); out[f.parent.parent.name, f.stem] = (v.get("answer"), v.get("declined"))
    return out


def main(new: str, old: str) -> int:
    N, O = Path(new), Path(old); bad = []
    a, b = rows(N), rows(O)
    bad += [f"sheets.tsv: {s} only in {'new' if s in a else 'old'}" for s in sorted(set(a) ^ set(b))]
    bad += [f"sheets.tsv: {s} {k}: {b[s][k]} -> {a[s][k]}" for s in sorted(set(a) & set(b)) for k in b[s] if a[s].get(k) != b[s][k]]
    va, vb = verdicts(N), verdicts(O)
    bad += [f"verdict {e} {s}: {'missing' if (e, s) not in va else va[e, s]} (was {vb.get((e, s), 'missing')})" for e, s in sorted(set(va) | set(vb)) if va.get((e, s)) != vb.get((e, s))]
    for f in ("second-look.json", "line-check.json"):
        if (O / f).exists() and json.loads((N / f).read_text()) != json.loads((O / f).read_text()): bad.append(f"{f} differs")
    placed = sum(r["decision"] == "placed" for r in a.values())
    print(f"{N.name} against {O.name}: {len(a)} sheets, {placed} placed automatically, {len(va)} verdicts; {len(bad)} differences")
    print("\n".join(bad[:60]))
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(*sys.argv[1:3]))
