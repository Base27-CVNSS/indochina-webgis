"""The km printed at the corners against the cell each double sheet was given (2nd edition). Ordinary sheets measure the reader; the others are listed. Writes nothing."""
from collections import Counter
from vma_place import modules, store
L = lambda m, i: store.load("2nd", m, i)["answer"]; C = Counter(); edge = Counter()
for i in modules.sheets(modules.edition("2nd"), None):
    k = L("corner_km", i)
    if not k: continue
    p = L("place", i); usual = p["rule"] == "standard cell"; f = p["printed_frame"]; C["double sheets"] += 1; C["usual" if usual else "measured frame"] += 1
    say = [k[e] for e in ("west", "east", "south", "north")]
    if usual:
        for a, b in zip(say, p["frame_km"]): edge["not read" if a is None else "right" if a == b else "other"] += 1
        C["usual: frame read"] += bool(f); C["usual: frame is the cell"] += f == p["frame_km"]
        if any(a not in (None, b) for a, b in zip(say, p["frame_km"])): print("other value:", p["name"], i[:8], say, p["frame_km"], "counts" if f else "does not count")
    else: print("long:", p["name"], i[:8], say, "->", p["frame_km"], p["rule"], "|", L("decide", i)["signals"] or "placed")
print(dict(C)); print("edges of usual sheets:", dict(edge))
