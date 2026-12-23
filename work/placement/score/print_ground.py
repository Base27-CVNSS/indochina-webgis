"""The 1:100,000 placed from its own print, confirmed by the ground, without the catalogue.
Rule: docs/research/print-ground-2026-12-23.md (fixed before any candidate was measured). Run from the vma-indochine root:
  VMA_MAIN=... PYTHONPATH=work/placement:work/placement/score:work/placement/score/auto-measure:scripts/indochine100k:scripts/_retired/indochine100k \
    python3 work/placement/score/print_ground.py plan | read | score"""
import copy, csv, json, math, random, sys
from pathlib import Path
import numpy as np

RUN = Path("work/placement/runs/modules-2026-12-23-a"); OUT = Path("work/placement/score/print-ground"); OUT.mkdir(exist_ok=True)
AMD = Path("work/placement/score/auto-measure")
PRINT_SIDE = {"cell_lines", "grades", "km", "km_box", "open_side", "ruler", "scale", "shape", "ticks", "whole_scan"}
SAME_M, REUSE_M, CONFIRM_M = 2000, 50, 600


def rd(p):
    return json.loads(Path(p).read_text())


def layer(ed, module, sid):
    for b in (RUN / "second-look", RUN / "results"):
        if (p := b / ed / module / f"{sid}.json").exists():
            return rd(p)
    return None


def dist_m(a, b):
    return math.hypot((a[0] - b[0]) * 111320 * math.cos(math.radians((a[1] + b[1]) / 2)), (a[1] - b[1]) * 110574)


def centre(points):
    return [float(np.mean([p[0] for p in points])), float(np.mean([p[1] for p in points]))]


def published():
    import automeasure as AM
    return {**AM.ADDED, **AM.anns()}      # anns() leaves out the 5 records placed last


def ann_points(a):
    return [f["geometry"]["coordinates"][:2] for f in a["items"][0]["body"]["features"]]


def with_points(a, pts):
    a = copy.deepcopy(a)
    a["items"][0]["body"]["features"] = [{"type": "Feature", "properties": {"resourceCoords": p["pixel"]},
                                         "geometry": {"type": "Point", "coordinates": p["lonlat"]}} for p in pts]
    return a


def position(sid, ed, frame):
    from vma_place import final
    c = layer(ed, "corners", sid)["answer"]
    q = {k: v["px"] for k, v in c.items()}
    return final.position(sid, q, frame)[2]


def candidates():
    rows = {r["sheet"]: r for r in csv.DictReader((RUN / "sheets.tsv").open(), delimiter="\t")}
    A = published(); out = {}
    for sid, r in rows.items():
        ed = r["edition"]; v = layer(ed, "verdict", sid); c = layer(ed, "corners", sid)
        lost = [k for k, x in (c["answer"] if c else {}).items() if x["why"].startswith("none")] if c else ["all"]
        claims = (v["answer"] or {}).get("claims") or [] if v else []
        pr = [x for x in claims if {"printed km", "printed grades"} & set(x["from"]) and not any(x["said"].get(w) == "objects" for w in PRINT_SIDE)]
        e = dict(edition=ed, edge=r["edge_checked"], decision=r["decision"], lost=lost, candidates=[])
        if sid in A and not lost:
            pub = ann_points(A[sid]); e["published_centre"] = centre(pub)
            for k, x in enumerate(pr):
                pts = position(sid, ed, x["frame"]); ll = [p["lonlat"] for p in pts]
                near = len(pub) == 9 and max(dist_m(a, b) for a, b in zip(ll, pub)) <= REUSE_M
                e["candidates"].append(dict(k=k, frame=x["frame"], points=pts, same_as_published=near,
                                            from_published_m=dist_m(centre(ll), e["published_centre"])))
        out[sid] = e
    return out


def plan():
    C = candidates(); (OUT / "candidates.json").write_text(json.dumps(C))
    n = sum(len(e["candidates"]) for e in C.values()); new = sum(not x["same_as_published"] for e in C.values() for x in e["candidates"])
    print(f"{len(C)} records; {sum(bool(e['candidates']) for e in C.values())} with a print candidate; {n} candidates, {new} need a new reading")


def plants(C, placed):
    pick = random.Random("print-ground").sample(sorted(placed), 40); out = []
    for sid in pick:
        f = placed[sid]["frame"]; w, h = f[1] - f[0], f[3] - f[2]
        for tag, d in (("E", (w, w, 0, 0)), ("W", (-w, -w, 0, 0)), ("N", (0, 0, h, h)), ("S", (0, 0, -h, -h))):
            out.append((sid, tag, [a + b for a, b in zip(f, d)]))
    return out


def jobs_for(C):
    A = published(); J = []
    for sid, e in C.items():
        for x in e["candidates"]:
            if not x["same_as_published"]:
                J.append((sid, with_points(A[sid], x["points"]), f"+c{x['k']}"))
    return J


def read():
    import automeasure as AM
    C = rd(OUT / "candidates.json"); AM.setup(); J = jobs_for(C)
    print(len(J), "candidate readings", flush=True); AM.run(J, OUT / "read")


def base_readings():
    import automeasure as AM
    got = AM.load(AMD / "read")
    for f in (AMD / "readings-5").glob("*.read.json"):
        got[f.name[:36]] = rd(f)
    return got


def editions(C):
    import automeasure as AM
    return {**{s: e["edition"] for s, e in C.items()}, **AM.editions()}      # AM.editions() lacks one of the 5


def ground(got, ed, sid, readings):
    import automeasure as AM
    g = {k: v for k, v in got.items() if k != sid}; g[sid] = readings
    m = AM.measure(g, ed).get(sid, {"measured": False})      # no reading at all: not measured
    return m["measured"] and m["error_m"] <= CONFIRM_M, m


def score():
    C = rd(OUT / "candidates.json"); got = base_readings(); ed = editions(C); res = {}
    for sid, e in C.items():
        conf = []
        for x in e["candidates"]:
            r = got.get(sid) if x["same_as_published"] else (rd(p) if (p := OUT / "read" / f"{sid}+c{x['k']}.json").exists() else None)
            ok, m = ground(got, ed, sid, r) if r is not None else (False, {"measured": False})
            x["ground"] = dict(confirmed=bool(ok), measured=m["measured"], error_m=m.get("error_m")); del x["points"]
            if ok: conf.append(x)
        groups = []
        for x in conf:
            if not any(abs(x["from_published_m"] - g["from_published_m"]) <= SAME_M and same_frame(x["frame"], g["frame"]) for g in groups):
                groups.append(x)
        if e["lost"]: why = "corner not found"
        elif not e["candidates"]: why = "no print candidate"
        elif not conf: why = "ground confirms no candidate"
        elif len(groups) > 1: why = "ground confirms two candidates"
        else: why = None
        e["placed"] = why is None; e["why"] = why
        if why is None:
            e["frame"] = groups[0]["frame"]; e["wrong_cell"] = groups[0]["from_published_m"] > SAME_M
        res[sid] = e
    placed = {s: e for s, e in res.items() if e["placed"]}
    P = []
    for sid, tag, f in plants(C, placed):
        p = OUT / "plant" / f"{sid}+{tag}.json"
        r = rd(p) if p.exists() else None
        ok, m = ground(got, ed, sid, r) if r is not None else (False, {"measured": False})
        P.append(dict(sheet=sid, to=tag, read=r is not None, confirmed=bool(ok), measured=m["measured"], error_m=m.get("error_m")))
    from collections import Counter
    summ = dict(records=len(res), placed=len(placed),
                placed_by_edge=dict(Counter(e["edge"] for e in placed.values())),
                placed_in_paper_also=sum(1 for e in placed.values() if e["decision"] == "placed"),
                wrong_cell=sorted(s for s, e in placed.items() if e["wrong_cell"]),
                more_than_one_candidate=sum(1 for e in placed.values() if len(e["candidates"]) > 1),
                why_not=dict(Counter(e["why"] for e in res.values() if not e["placed"])),
                planted=f"{sum(p['confirmed'] for p in P)} of {len(P)} confirmed ({sum(p['read'] for p in P)} read)")
    (OUT / "score.json").write_text(json.dumps(dict(summary=summ, sheets=res, planted=P), indent=1)); print(json.dumps(summ, indent=1))


def same_frame(f, g):
    return all(abs(a - b) <= SAME_M / 1000 for a, b in zip(f, g))


def plant():
    import automeasure as AM
    C = rd(OUT / "candidates.json"); A = published(); AM.setup()
    # the placed set is needed to draw the plants: score first without plants, then read them
    sc = rd(OUT / "score.json")["sheets"]; placed = {s: e for s, e in sc.items() if e["placed"]}
    J = [(sid, with_points(A[sid], position(sid, C[sid]["edition"], f)), f"+{tag}") for sid, tag, f in plants(C, placed)]
    print(len(J), "planted readings", flush=True); AM.run(J, OUT / "plant")


if __name__ == "__main__":
    {"plan": plan, "read": read, "plant": plant, "score": score}[sys.argv[1]]()
