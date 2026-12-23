"""One bad corner of a four-corner frame, put where the other three and the scale say (docs/research/frame-fix.md)."""

from __future__ import annotations
import math

ORDER = ("NW", "NE", "SE", "SW")
WIDTHS, HEIGHT = (37.5, 75.0), 50.0  # km: one or two cells wide, one tall
GROUPS = ((8.1, 8.6), (14.0, 14.6))  # metres per scan pixel (scale-witness.md)


def fourth(q: dict, k: str) -> list[float]:
    """Where the other three corners put corner k: the opposite corner's neighbours, minus the opposite corner."""
    i = ORDER.index(k); a, b, c = ORDER[(i + 1) % 4], ORDER[(i + 2) % 4], ORDER[(i + 3) % 4]
    return [q[a][0] + q[c][0] - q[b][0], q[a][1] + q[c][1] - q[b][1]]


def possible(q: dict, k: str, angle: float, same: float) -> bool:
    """The three corners other than k meet at a right angle and give one scale, inside a scan group."""
    i = ORDER.index(k); a, b, c = ORDER[(i + 1) % 4], ORDER[(i + 2) % 4], ORDER[(i + 3) % 4]
    u = (q[a][0] - q[b][0], q[a][1] - q[b][1]); v = (q[c][0] - q[b][0], q[c][1] - q[b][1])
    lu, lv = math.hypot(*u), math.hypot(*v)
    if not lu or not lv or abs(math.degrees(math.acos(max(-1, min(1, (u[0] * v[0] + u[1] * v[1]) / lu / lv)))) - 90) > angle:
        return False
    across, down = (lu, lv) if abs(u[0]) >= abs(u[1]) else (lv, lu)  # the side that runs more across is the width
    for w in WIDTHS:
        mx, my = 1000 * w / across, 1000 * HEIGHT / down
        if abs(mx / my - 1) <= same and any(lo <= (mx + my) / 2 <= hi for lo, hi in GROUPS):
            return True
    return False


def fix(q: dict, angle: float = 0.3, same: float = 0.01, min_px: float = 12.0) -> tuple[dict, str | None, str]:
    """(corners, the corner moved or None, why)."""
    ok = [k for k in ORDER if possible(q, k, angle, same)]
    if len(ok) != 1:
        return q, None, f"{len(ok)} corners could be moved"
    k = ok[0]; p = fourth(q, k); d = math.dist(p, q[k])
    if d <= min_px:
        return q, None, "nothing to move"
    return {**q, k: p}, k, f"{k} moved {d:.0f} px to where the other three and the scale put it"
