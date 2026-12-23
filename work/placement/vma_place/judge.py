"""Module 5: one decision for every sheet, whatever its edition and edge. Design: docs/research/general-structure.md.

Claims come from the catalogue, the printed grades and the printed km. Each witness (witnesses.py) tests each claim. A claim is taken when
    1. two sources that read different things agree on the cell, and none objects
    2. a witness of the frame agrees, and none objects
    3. no other claim passes too.
Else a person decides, and sees what each witness said. Runs twice: first without the neighbours (module `judge`), then, with the map's
edges compared to the sheets the first pass placed, with them (module `verdict`)."""

from __future__ import annotations
import json, re
from pathlib import Path
from . import cut, grid, open_side, own_print, place, ticks
from .paths import resolve
from .shape import GRADE, ORIGIN, PARIS, sides
from .store import Sheet
from .witnesses import PARTY, WITNESSES

SOURCES, SAME = 2, 2.0  # sources that must agree; km within which two claims are one
READ_KM = 0.5  # but two frames from the printed km further apart than this are two readings: neither wins by coming first
DATA: dict = {}


def setup(settings: dict):
    cut.tools()
    read = lambda k: json.loads(Path(resolve(settings[k])).read_text())
    DATA.update(
        cells=read("cells")["cells"], titles=read("titles")["places"], names=read("names"), tall=settings["tall"]
    )
    DATA["groups"] = read("scan_groups")["groups"] if settings.get("scan_groups") else None  # measured by this run
    if "ticks" in settings["witnesses"]:
        from . import tick_reader

        ticks.NET = tick_reader.load()
        DATA["records"] = grid.load_cells()


# --- the rule ---
def source(votes: list) -> bool | None:
    """Witnesses that read the same thing settle among themselves: more yes than no, more no than yes, or cannot tell."""
    yes, no = sum(v is True for v in votes), sum(v is False for v in votes)
    return None if yes == no else yes > no


def weigh(said: dict) -> tuple[list[str], list[str]]:
    """(the sources that agree on the cell, why this claim is not taken). said: {witness: True, False or None}"""
    by: dict = {"cell": {}, "frame": {}}
    for name, v in said.items():
        w = WITNESSES[name]
        by[w.sees].setdefault(w.reads, []).append(v)
    cell = {r: source(v) for r, v in by["cell"].items()}
    agree = [r for r, v in cell.items() if v]
    heard = {WITNESSES[n].reads for n, v in said.items() if v is False and n not in PARTY}
    why = [f"{r} objects" for r, v in cell.items() if v is False and r in heard]
    why += [f"{n} objects" for n, v in said.items() if v is False and WITNESSES[n].sees == "frame"]
    if len(agree) < SOURCES:
        why.append("only " + (" and ".join(agree) if agree else "silence") + " for the cell")
    if not any(v for n, v in said.items() if WITNESSES[n].sees == "frame"):
        why.append("nothing for the frame")
    return agree, why


# --- claims ---
def box_of(f: list) -> dict:
    """The edges of a frame in grades, as the ticks need them."""
    x, y = (f[0] + ORIGIN[0], f[1] + ORIGIN[0]), (f[2] + ORIGIN[1], f[3] + ORIGIN[1])
    at = {(i, j): grid.TO_DEGREES.transform(x[i] * 1000, y[j] * 1000) for i in (0, 1) for j in (0, 1)}
    lon = lambda i: (sum(at[i, j][0] for j in (0, 1)) / 2 - PARIS) / GRADE
    lat = lambda j: sum(at[i, j][1] for i in (0, 1)) / 2 / GRADE
    return {"west": lon(0), "east": lon(1), "south": lat(0), "north": lat(1)}


def axes(f) -> list:
    """From the printed grid's false origin to the survey's axes."""
    return [float(f[0] - ORIGIN[0]), float(f[1] - ORIGIN[0]), float(f[2] - ORIGIN[1]), float(f[3] - ORIGIN[1])]


def same(f: list, g: list) -> bool:
    return all(abs(a - b) <= SAME for a, b in zip(f, g))


def claims(s: Sheet, e: dict, g: dict) -> list[dict]:
    """[{frame, from}], each frame once."""
    out: list = []

    def add(f, who):
        f = [float(v) for v in f]
        for c in out:
            if same(c["frame"], f) and not (
                who == "printed km"
                and who in c["from"]
                and g.get("line_km")
                and any(abs(a - b) > READ_KM for a, b in zip(c["frame"], f))
            ):
                if who not in c["from"]:
                    c["from"].append(who)
                return
        out.append({"frame": f, "from": [who]})

    q, has = e["corners"], g["witnesses"]
    if (
        "ticks" in has
    ):  # the frame that `place` gave to the catalogue's cell, and the same steps for the cell in print
        add(axes(s.get("place")["answer"]["frame_km"]), "catalogue")
        if p := e["printed_cell"]:
            cell = {**DATA["records"][s.id], "x_left": p[0], "y_bottom": p[1]}
            scale = s.get("scale", "series")["answer"]
            add(
                axes(place.choose_frame(cell, q, scale["scale_km"], None, place.width(q, scale["shape"]))[0]),
                "printed grades",
            )
    n = e["numbers"]
    if n:
        wide, tall = place.width(q, e["shape"]), e["tall"]
        for k in [None, *range(len(n))] if len(n) >= 4 else [None]:  # one number may be misread
            for f in own_print.frames(n if k is None else n[:k] + n[k + 1 :], wide, tall, g["shape"], g.get("snap_km", 0.0)):
                add(f["frame_km"], "printed km")
    return out


def evidence(s: Sheet, g: dict) -> dict:
    """What the witnesses look at. A step that this edition does not have is None: it cannot tell."""
    has, k = set(g["witnesses"]), s.get("cut")["answer"]
    found = s.get("corners")["answer"]
    q = {c: v["px"] for c, v in found.items()}
    _, _, left, right, *_ = sides(q)
    kind = s.get("type")["answer"]
    check = s.get("check")["answer"] if "ticks" in has else {}
    read = s.get("box_numbers")["answer"] if "km" in has else None
    past = None
    if at := open_side.corners(kind["open"]) if "open_side" in has and kind["type"] == "double" else ():
        past = []
        for c in at:
            w = k["cuts"][f"window_{c}"]
            a = cut.picture(s.id, w), c, q[c][0] - w["box"][0], q[c][1] - w["box"][1]
            if (
                open_side.past(*a) >= open_side.PAST * open_side.size(left, right)
                and open_side.goes_on(*a) > open_side.ENDS
            ):
                past.append(c)
    first = axes(s.get("place")["answer"]["frame_km"]) if "ticks" in has else None
    seen: dict = {}

    def ticks_at(f):
        """Read where the catalogue's frame is; looked for again only where the printed grades name another cell."""
        if first and same(f, first):
            return check["tick_frame"]
        p = check.get("printed_cell")
        if not p or not WITNESSES["grades"].ask(f, {"printed_cell": p}):
            return None
        if tuple(f) not in seen:
            T = ticks.look(lambda c: cut.picture(s.id, c), k["cuts"], q, box_of(f), s.get("ticks")["settings"])
            ok = {(r["axis"], r["value"]) for r in T if r["accepted"]}
            t = [
                {"axis": r["axis"], "target": r["value"], "pixel": r["tick"]}
                for r in T
                if r["tick"] and (r["axis"], r["value"]) in ok
            ]
            seen[tuple(f)] = ticks.verdict(gcps(q, f), t)
        return seen[tuple(f)]

    return {
        "cfg": g,
        "groups": DATA.get("groups"),
        "corners": q,
        "lost": [c for c, v in found.items() if v["why"].startswith("none")],
        "shape": s.get("scale", "series")["answer"]["shape"] if "ticks" in has else g["pixel_shape"],
        "tall": (left + right) / 2 / DATA["tall"],
        "scan_px": k["scan"],
        "catalogue": DATA["cells"].get(s.id),
        "title": DATA["titles"].get(s.id),
        "half": bool(re.search(r"\(([EW])\)", DATA["names"]["names"].get(s.id) or "")),
        "printed_cell": check.get("printed_cell"),
        "ruler_km": check.get("ruler_km") or [],
        "ticks_at": ticks_at,
        "numbers": [(n["corner"], n["level"], n["km"]) for n in read or [] if n["km"] is not None],
        "km_box": s.get("km_box")["answer"] if "km_box" in has else None,
        "runs_past": past,
        "diagram_mismatch": s.get("neighbours", "series")["answer"].get(s.id) if "diagram" in has else None,
        "edges": [],
    }


def gcps(q: dict, f: list) -> list[dict]:
    """Nine control points, one way for every sheet."""
    nine, ll, _ = grid.nine_points(
        grid.to_ground(q, (f[0] + ORIGIN[0], f[1] + ORIGIN[0], f[2] + ORIGIN[1], f[3] + ORIGIN[1])), q
    )
    return [
        {"pixel": [round(float(v), 1) for v in p], "lonlat": [round(float(a), 6) for a in l]}
        for p, l in zip(nine, ll)
    ]


def decide(e: dict, C: list[dict], names: list[str]) -> tuple[dict | None, list[dict], str | None]:
    """(the claim taken, or if none is, the nearest to it; every claim with what was said of it; why none is taken)"""
    if e["lost"]:
        return None, [], "corner not found: " + " ".join(e["lost"])
    if not C:
        return None, [], "nothing says where it lies"
    for c in C:
        c["said"] = {n: WITNESSES[n].ask(c["frame"], e) for n in names}
        c["agree"], c["why"] = weigh(c["said"])
    ok = [c for c in C if not c["why"]]
    if len(ok) == 1:
        return ok[0], C, None
    if ok:
        return ok[0], C, "two claims pass"
    best = min(C, key=lambda c: (len(c["why"]), -len(c["agree"])))
    return best, C, "; ".join(best["why"])


def one(s: Sheet):
    g = s.settings
    e = evidence(s, g)
    names = [n for n in g["witnesses"] if n != "neighbours" or g["neighbours"]]
    if g["neighbours"] and "neighbours" in g["witnesses"]:
        e["edges"] = [{**v, "cell": v["cell"]} for v in s.get("edges", "series")["answer"].get(s.id, [])]
    c, C, why = decide(e, claims(s, e, g), names)
    for x in C:
        x["said"] = {n: {True: "agrees", False: "objects", None: "cannot tell"}[v] for n, v in x["said"].items()}
    C = [x for x in C if x["agree"] or x is c]  # what nobody backs is not worth keeping
    at = {"frame": c["frame"], "gcps": gcps(e["corners"], c["frame"])} if c else None
    if why:  # `nearest` is for a person to look at: it is not a placement
        return {"frame": None, "gcps": None, "by": None, "nearest": at, "claims": C}, why
    return {**at, "by": c["agree"], "claims": C}, None
