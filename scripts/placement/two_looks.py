"""Two more looks (rule: docs/research/second-look.md): left_look.py with other sheets, places and traps.

    VMA_MAIN=... PYTHONPATH=work/placement:scripts/placement TRAIN_PYTHON scripts/placement/two_looks.py draw | page | take"""

import sys
from http.server import ThreadingHTTPServer
import left_look as K
from left_look import L, P, REPO, RUNS, rd, store

A = REPO / "work/placement/answers/two-looks"; F = RUNS / "modules-2026-12-21-f"
L.PICS, L.DRAW, L.ANSWERS, P.KEY = A / "pictures", A / "draw.json", A / "answers.json", A / "key.json"
store.ROOT, store.UNDER = F / "second-look", RUNS / "modules-2026-12-21-a/results"      # the corners measured again where there are some
K.DECIDED, K.SEED, PORT = F / "results", 20261238, 8852
SHOWN = {("Vang - Vieng (W)", "1st"): [-375.0, -337.5, 200.0, 250.0], ("Tourane (E)", "1st"): [262.5, 300.0, -150.0, -100.0]}
K.ASK = list(SHOWN); names = rd(L.INPUT / "sheet-names.json")["names"]; plain = K.frame_of
SEEN = {q["sheet"] for q in rd(REPO / "work/placement/answers/left-25-look/key.json")}


def read(p):
    """Run f's decisions: the second look's before the run's own; the two claims asked about; no sheet seen on an earlier page."""
    if p.parent.name == "verdict":
        ed, i = p.parent.parent.name, p.stem
        if (names[i], ed) in SHOWN: return {"declined": "asked", "answer": {"frame": SHOWN[names[i], ed]}}
        if ed == "1st" and i in SEEN: return {"declined": "seen", "answer": None}
        if (q := F / "second-look" / ed / "verdict" / p.name).exists(): return rd(q)
    return rd(p)


K.rd = read
if __name__ == "__main__":
    if sys.argv[1] == "draw": A.mkdir(parents=True, exist_ok=True); (A / ".gitignore").write_text("pictures/\n"); K.draw()
    elif sys.argv[1] == "page": print(f"http://127.0.0.1:{PORT}", flush=True); ThreadingHTTPServer(("127.0.0.1", PORT), P.Page).serve_forever()
    else: P.take()
