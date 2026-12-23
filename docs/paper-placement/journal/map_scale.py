"""Table S13 and the all-points rows of Table S12: errors of the points on the random sheets, with bootstrap intervals over sheets. Prints only."""
import contextlib, io, json
import numpy as np
with contextlib.redirect_stdout(io.StringIO()): import results_numbers as N
rng = np.random.default_rng(13); loc = lambda o: [np.hypot(*(o[a] - o[b])) / 2 ** .5 for a in range(len(o)) for b in range(a)]
for e in ("single", "double"):
    Q = list(N.pick(N.Q, e).values()); D = lambda q: np.concatenate([np.hypot(*o.T) for o in q]); B = [[Q[k] for k in rng.integers(0, len(Q), len(Q))] for _ in range(3000)]; ci = lambda f: np.percentile([f(b) for b in B], [2.5, 97.5])
    print(e, len(D(Q)), "points", {f"within {t}": [round(100 * (D(Q) <= t).mean()), *(100 * ci(lambda b: (D(b) <= t).mean())).round().tolist()] for t in (50, 100, 200, 500)}, "median", [round(np.median(D(Q))), *ci(lambda b: np.median(D(b))).round().tolist()], "local", [round(np.median(sum(map(loc, Q), []))), *ci(lambda b: np.median(sum(map(loc, b), []))).round().tolist()], "rms", round(float(np.sqrt((D(Q) ** 2).mean()))),
          "common %", [round(100 * float(s(Q)), 1) for s in [lambda q: np.mean([o[a] @ o[b] for o in q for a in range(len(o)) for b in range(a)]) / np.mean(D(q) ** 2)]], (100 * ci(lambda q: np.mean([o[a] @ o[b] for o in q for a in range(len(o)) for b in range(a)]) / np.mean(D(q) ** 2))).round().tolist())
E = np.array([N.err(o) for o in N.Q.values()]); print("random sheets within 200, 600:", int((E <= 200).sum()), int((E <= 600).sum()), "of", len(E))
