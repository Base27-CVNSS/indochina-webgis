"""The look at the two 2nd-edition records left on 22 Dec (Thakhek, Vientiane Ban Keun), placed by their degree lines
(docs/research/degree-lines-3-2026-12-22.md). Same page, rule and trap draw as degree_look.py (look-12.md, second sitting):
the sitting counts if no trap is called the same; a sheet called the same is placed with help.

    VMA_MAIN=... PYTHONPATH=work/placement:scripts/placement python3 scripts/placement/degree_look3.py draw | page | take"""
import json, sys
from http.server import ThreadingHTTPServer
import degree_look as G
import look_place as L, look_pair as P
from vma_place.paths import REPO
import os; B = os.environ.get("LOOK", "3"); A = REPO / f"work/placement/answers/degree-look-{B}"
L.PICS, L.DRAW, L.ANSWERS, P.KEY = A / "pictures", A / "draw.json", A / "answers.json", A / "key.json"
T = json.loads((REPO / "work/placement/answers/degree-lines-3/three.json").read_text())
G.LEFT = {k: v for k, v in T.items() if not k.startswith("Cao")}; G.SEED, G.PORT = (20261225 if B == "3" else 20261226), 8854

if __name__ == "__main__":
    if sys.argv[1] == "page": print(f"http://127.0.0.1:{G.PORT}", flush=True); ThreadingHTTPServer(("127.0.0.1", G.PORT), P.Page).serve_forever()
    else: {"draw": G.draw, "take": P.take}[sys.argv[1]]()
