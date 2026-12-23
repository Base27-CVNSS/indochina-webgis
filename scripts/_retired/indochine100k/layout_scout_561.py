"""Layout scout for 2nd-edition (561) sheets: neatline corners from a 1024-px overview.

Method (frozen 2026-12-17, see docs/research/layout-scout-561.md):
 1. grey -> darkness = 255 - L.
 2. Column profile = mean darkness over rows 20-80% of height; row profile = mean over
    columns 20-80% of width. Smooth with a 3-px box.
 3. The heavy OUTER border is the argmax of the profile inside a fixed window per side
    (windows in overview px, measured from the image edge).
 4. Neatline = outer border moved inward by a fixed offset per side (OFFSET, median of the
    10 development sheets).
 5. Corners = intersections of the four lines; scaled to full res by info.json width / overview width.
Usage: python3 layout_scout_561.py score  (scores the 30 test sheets in draw.json)
"""
import json, sys, numpy as np
from PIL import Image

D = 'work/indochine-100k/layout-scout-561/'
WIN = {'L': (5, 50), 'R': (5, 50), 'T': (60, 125), 'B': (100, 200)}  # px from image edge
OFFSET = {'L': 33.5, 'R': 35.0, 'T': 36.0, 'B': 33.0}  # outer->neatline, inward, overview px


def lines(path):
    g = 255.0 - np.asarray(Image.open(path).convert('L'), float)
    H, W = g.shape
    col = g[int(H * .2):int(H * .8)].mean(0)
    row = g[:, int(W * .2):int(W * .8)].mean(1)
    k = np.ones(3) / 3
    col = np.convolve(col, k, 'same'); row = np.convolve(row, k, 'same')
    a, b = WIN['L']; L = a + int(np.argmax(col[a:b]))
    a, b = WIN['R']; R = W - 1 - (a + int(np.argmax(col[::-1][a:b])))
    a, b = WIN['T']; T = a + int(np.argmax(row[a:b]))
    a, b = WIN['B']; B = H - 1 - (a + int(np.argmax(row[::-1][a:b])))
    return L, R, T, B, W, H


def outer(path):
    return lines(path)


def scout(path):
    L, R, T, B, W, H = lines(path)
    l, r, t, b = L + OFFSET['L'], R - OFFSET['R'], T + OFFSET['T'], B - OFFSET['B']
    return {'NW': [l, t], 'NE': [r, t], 'SE': [r, b], 'SW': [l, b]}, W


def score(uuids, tag):
    T = {s['sheet']: s for s in json.load(open('work/indochine-100k/grid-trial-561-refined.json'))['sheets']}
    rows = []
    for u in uuids:
        c, W = scout(D + u + '.jpg')
        s = json.load(open(D + u + '.info.json'))['width'] / W
        errs = {k: float(np.hypot(c[k][0] * s - T[u]['corners'][k][0], c[k][1] * s - T[u]['corners'][k][1])) for k in c}
        rows.append({'sheet': u, 'name': T[u]['name'], 'errs': errs, 'max': max(errs.values())})
    allerr = np.array([v for r in rows for v in r['errs'].values()])
    ok = sum(r['max'] <= 60 for r in rows)
    out = {'n': len(rows), 'sheets_all4_within_60': ok, 'corner_median': float(np.median(allerr)),
           'corner_p90': float(np.percentile(allerr, 90)), 'corner_max': float(allerr.max()), 'rows': rows}
    json.dump(out, open(D + f'score-{tag}.json', 'w'), indent=1)
    for r in rows:
        print(f"{r['name']:22s} {r['sheet'][:8]} " + ' '.join(f"{v:6.1f}" for v in r['errs'].values()) + ('  FAIL' if r['max'] > 60 else ''))
    print({k: v for k, v in out.items() if k != 'rows'})


if __name__ == '__main__':
    d = json.load(open(D + 'draw.json'))
    which = sys.argv[1]
    score(d['test'] if which == 'test' else d['dev'], which)
