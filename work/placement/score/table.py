"""The table behind the paper's count: every sheet, its edge, and placed or why not (RUN/sheets.tsv), from a run's saved results.

    python3 work/placement/score/table.py work/placement/runs/NAME            compare with the table that is there
    python3 work/placement/score/table.py work/placement/runs/NAME --write    write it

edge_module is what the program said; edge_checked puts right the sheets a person saw differently (inputs/edge-checked.json)."""

import csv, io, json, sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from vma_place import modules

LAST = {"1st": ("verdict", "own_print"), "2nd": ("verdict", "second", "decide")}  # the step that decides, newest first: older runs lack the later ones
COLUMNS = ("sheet", "edition", "edge_checked", "edge_module", "decision", "reason", "size")  # size: scan_groups.py, runs since 21 Dec


def rows(run: Path) -> list[tuple]:
    seen, out = json.loads((HERE / "inputs/edge-checked.json").read_text())["sheets"], []
    size = json.loads((run / "scan-groups.json").read_text())["sheets"] if (run / "scan-groups.json").exists() else {}
    again = json.loads((run / "second-look.json").read_text()) if (run / "second-look.json").exists() else {}  # vma_place/second_look.py
    size.update({k: v for k, v in again.items() if v and v.get("size")})
    lines = json.loads((run / "line-check.json").read_text()) if (run / "line-check.json").exists() else {}  # vma_place/line_check.py
    for ed, steps in LAST.items():
        base = [run / "second-look", run / "results"] + ([Path((run / "under.txt").read_text().strip())] if (run / "under.txt").exists() else [])  # a run on top of another
        at = lambda m, i: next(p for b in base if (p := b / ed / m / f"{i}.json").exists())
        step = next(m for m in steps if any((b / ed / m).is_dir() for b in base))
        read = lambda m, i: json.loads(at(m, i).read_text())
        for sheet in modules.sheets(modules.edition(ed), None):  # a sheet without a result stops this, it is not left out
            edge, r = read("type", sheet)["answer"]["type"], read(step, sheet)
            placed = bool(r["answer"]) and not r["declined"]
            why = "" if placed else r["declined"] or "no method for this edge"  # runs before 21 Dec 2026 left this one empty
            if placed and lines.get(f"{ed}/{sheet}", {}).get("says") == "objects":
                placed, why = False, "the printed meridians and parallels object"
            out.append((sheet, ed, seen.get(sheet, {"edge": edge})["edge"], edge, "placed" if placed else "to a person", why, size.get(f"{ed}/{sheet}", {}).get("size", "")))
    return out


if __name__ == "__main__":
    run = Path(sys.argv[1]); R = rows(run); f = run / "sheets.tsv"; text = io.StringIO()
    w = csv.writer(text, delimiter="\t", lineterminator="\n"); w.writerow(COLUMNS); w.writerows(R)
    for edge in ("single", "double", "odd"):
        n = Counter(r[4] for r in R if r[2] == edge); print(f"{edge:7}{n['placed']} of {sum(n.values())} placed")
    print(f"all    {sum(r[4] == 'placed' for r in R)} of {len(R)} placed")
    if "--write" in sys.argv: f.write_text(text.getvalue()); print("written:", f)
    elif not f.exists(): sys.exit("no table there yet: --write")
    else:
        same = f.read_text() == text.getvalue(); print("the table there is the same" if same else "THE TABLE THERE DIFFERS"); sys.exit(not same)
