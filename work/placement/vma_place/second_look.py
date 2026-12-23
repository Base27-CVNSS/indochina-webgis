"""One bad corner: the other three say where to look, the sheet's own finder measures (docs/research/second-look.md).

    python3 -m vma_place.second_look RUN      after the last step of a run: every sheet whose corners are not a rectangle

The run's own results stay as they are: a corner measured again, and every step that follows from it for that sheet, goes into
RUN/second-look/ (as a person's answers go into RUN/helped/). RUN/second-look.json says what each try found."""

from __future__ import annotations
import json, math, os, subprocess, sys
from pathlib import Path
from . import corners, cut, modules, net_corners, record, store
from .frame_fix import ORDER, fourth
from .scan_groups import label, measure
from .shape import SERIES, uneven
from .store import Waiting

ANGLE, NEAR_PX, SIDES, SKEW = 0.5, 30.0, 0.0045, 0.01


def three_hold(q: dict, k: str, groups: list) -> bool:
    """The corners other than k meet at a right angle, and a side has the length of a cell."""
    i = ORDER.index(k)
    a, b, c = (q[ORDER[(i + n) % 4]] for n in (1, 2, 3))
    u, v = (a[0] - b[0], a[1] - b[1]), (c[0] - b[0], c[1] - b[1])
    lean = (u[0] * v[0] + u[1] * v[1]) / (math.hypot(*u) * math.hypot(*v) or 1)
    if abs(math.degrees(math.asin(max(-1, min(1, lean))))) > ANGLE:
        return False
    return label(measure({**q, k: fourth(q, k)}, SERIES["cell_km"]), groups, SERIES["cell_km"]) != "fits no scan group"


def read(sid: str, scan: list, k: str, at: list, network: bool, fold: int) -> tuple[list, str]:
    n = net_corners.SIZE
    box = [int(min(max(0, round(at[j]) - n // 2), scan[j] - n)) for j in (0, 1)] + [n, n]
    try:
        im = cut.picture(sid, cut.cut(sid, {"w": (box, n)})["w"])
    except Waiting as e:
        return at, f"none: {e}"
    if network:
        x, y, spread = net_corners.look(im, k, fold)
        return [box[0] + x, box[1] + y], ("" if spread <= net_corners.SPREAD else "none: ") + f"network, spread {spread:.2f}"
    return corners.by_lines(im, *box[:2], at, k)


def second_look(sid: str, scan: list, found: dict, groups: list, fold: int) -> tuple[dict | None, list]:
    """({corner: {px, why}} with one corner measured again, or None; what each try said)."""
    q, said, ok = {c: v["px"] for c, v in found.items()}, [], []
    network = any("network" in v["why"] for v in found.values())
    for k in ORDER:
        if any(found[c]["why"].startswith("none") for c in ORDER if c != k) or not three_hold(q, k, groups):
            continue
        at = fourth(q, k)
        px, why = read(sid, scan, k, at, network, fold)
        off = math.dist(px, at)
        good = not why.startswith("none") and off <= NEAR_PX and not uneven({**q, k: px}, SIDES, SKEW)
        said.append(f"{k}: {why}, {off:.0f} px from where the three put it" + ("" if good else ", not taken"))
        if good:
            ok.append((k, [round(float(v), 2) for v in px], why))
    if len(ok) != 1:
        return None, said
    k, px, why = ok[0]
    return {**found, k: {"px": px, "why": f"second look: {why}"}}, said


def command(run: str) -> int:
    base = Path(run).resolve()
    given = json.loads((base / "scan-groups.json").read_text())
    under = [base / "results"] + ([Path((base / "under.txt").read_text().strip())] if (base / "under.txt").exists() else [])
    own = lambda ed, m, i: json.loads(next(p for b in under if (p := b / ed / m / f"{i}.json").exists()).read_text())["answer"]
    os.environ.update(VMA_RESULTS=str(base / "second-look"), VMA_RESULTS_UNDER=str(under[-1]), VMA_TYPES=str(base / "types.json"))
    os.environ.pop("VMA_UNDER_CHECKED", None)
    store.ROOT, store.UNDER, store.CHECKED = base / "second-look", under[-1], False
    net_corners.setup(json.loads((base / "types.json").read_text())["all"]["net_corners"])
    out, ids = {}, {ed: [] for ed in record.STEPS}
    for key, v in given["sheets"].items():
        if v["size"] != "corners not a rectangle":
            continue
        ed, i = key.split("/")
        got, said = second_look(i, own(ed, "cut", i)["scan"], own(ed, "corners", i), given["groups"], net_corners.FOLD[i])
        out[key] = {"corners": got, "said": said}
        if got:
            out[key]["size"] = label(measure({c: x["px"] for c, x in got.items()}, SERIES["cell_km"]), given["groups"], SERIES["cell_km"])
            ids[ed].append(i)
    f = base / "second-look.json"
    f.write_text(json.dumps(out, indent=1))
    print(f"second look: {len(out)} sheets, a corner measured again on {sum(map(len, ids.values()))}", flush=True)
    step = lambda m, ed: f"python3 -m vma_place.cli run {m} --edition {ed} --sheets {','.join(ids[ed])}"
    keep = lambda ed, i, m, answer: store.save(store.Sheet(ed, i, m, modules.edition(ed)["modules"]), answer, None, [str(f)], set(), 0)
    ids = {ed: want for ed, want in ids.items() if want}
    for ed, want in ids.items():  # the later steps read the numbers in the picture around the corner: cut it again
        for i in want:
            q, k, n = out[f"{ed}/{i}"]["corners"], own(ed, "cut", i), net_corners.SIZE
            c = next(c for c, x in q.items() if x["why"].startswith("second look"))
            box = [int(min(max(0, round(q[c]["px"][j]) - n // 2), k["scan"][j] - n)) for j in (0, 1)] + [n, n]
            k["cuts"].update(cut.cut(i, {f"window_{c}": (box, n)}))
            keep(ed, i, "cut", k)
        if rc := subprocess.call(["bash", "-c", step("type", ed)]):  # it leans on the pictures; the corners' settings lean on it
            return rc
    store._STATE.clear()
    for ed, want in ids.items():
        for i in want:
            keep(ed, i, "corners", out[f"{ed}/{i}"]["corners"])
    rest = lambda ed: [m for m in record.STEPS[ed][record.STEPS[ed].index("corners") + 1 :] if not modules.MODULES[m].whole]
    side_by_side = [subprocess.Popen(["bash", "-c", " && ".join(step(m, ed) for m in rest(ed))]) for ed in ids]  # one for each list
    return max([p.wait() for p in side_by_side], default=0)


if __name__ == "__main__":
    sys.exit(command(sys.argv[1]))
