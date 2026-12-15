"""Part 13: the walk test of 2026-12-13. Plots of committed firmware-repo data, reduced by
gen_p13_walk.py into _figures/data/p13-walk.json.

- walk-bearings: per second of the 170 s walk, the compass bearing of each array's strongest
  non-steady card track, against the bearing of the described path (no GPS of the walker),
  with the half of the compass behind each array's face shaded.
- walk-sweep: 24 simulated points round the two arrays; which ones the hub's tracker places
  within 3 m with both arrays, folded to the port side (the default) and with the mirror prior.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

from fig_p09_diagrams import _write

DATA = json.loads((Path(__file__).parent / "data" / "p13-walk.json").read_text(encoding="utf-8"))


# ---------------------------------------------------------------- walk-bearings

def walk_bearings(p):
    s = []
    x0, x1 = 120, 930
    hgt = 140
    rows = [("bma1", 92, p["blue"]), ("bma2", 272, p["red"])]
    T = DATA["walk_s"]
    sw = DATA["sweep_s"]

    def X(t):
        return x0 + (x1 - x0) * t / T

    s.append('<text x="20" y="26" font-weight="600" font-size="14">Where each array pointed, second by second, '
             'while I walked round them on December 13</text>')
    # legend
    s.append(f'<circle cx="{x0 + 6}" cy="52" r="3.2" fill="{p["fg"]}"/>')
    s.append(f'<text x="{x0 + 16}" y="56" font-size="12">most common moving-track direction, each second</text>')
    s.append(f'<line x1="{x0 + 290}" y1="52" x2="{x0 + 322}" y2="52" stroke="{p["muted"]}" stroke-width="1.6" '
             f'stroke-dasharray="5 4"/>')
    s.append(f'<text x="{x0 + 330}" y="56" font-size="12">the path I described (no GPS, a guess)</text>')
    s.append(f'<rect x="{x0 + 590}" y="46" width="22" height="12" fill="{p["muted"]}" opacity="0.16"/>')
    s.append(f'<text x="{x0 + 620}" y="56" font-size="12">behind the face</text>')
    for u, top, col in rows:
        w = DATA["walk"][u]
        face = w["port_face"]

        def Y(b, top=top):
            return top + hgt * (360.0 - b) / 360.0

        # rear half-plane: outside face +- 90, drawn as one or two bands
        lo, hi = (face + 90.0) % 360.0, (face + 270.0) % 360.0
        bands = [(lo, hi)] if lo < hi else [(lo, 360.0), (0.0, hi)]
        for a, b in bands:
            s.append(f'<rect x="{x0}" y="{Y(b):.1f}" width="{x1 - x0}" height="{Y(a) - Y(b):.1f}" '
                     f'fill="{p["muted"]}" opacity="0.16"/>')
        for v in (0, 90, 180, 270, 360):
            s.append(f'<line x1="{x0}" y1="{Y(v):.1f}" x2="{x1}" y2="{Y(v):.1f}" stroke="{p["grid"]}" stroke-width="1"/>')
            s.append(f'<text x="{x0 - 8}" y="{Y(v) + 4:.1f}" text-anchor="end" font-size="11" '
                     f'fill="{p["muted"]}">{"NESWN"[v // 90]} {v}</text>')
        # path, broken where it wraps through north
        seg, prev = [], None
        for t, b in w["path"]:
            if prev is not None and abs(b - prev) > 180:
                if len(seg) > 1:
                    s.append(f'<polyline points="{" ".join(seg)}" fill="none" stroke="{p["muted"]}" '
                             f'stroke-width="1.6" stroke-dasharray="5 4"/>')
                seg = []
            seg.append(f"{X(t):.1f},{Y(b):.1f}")
            prev = b
        if len(seg) > 1:
            s.append(f'<polyline points="{" ".join(seg)}" fill="none" stroke="{p["muted"]}" '
                     f'stroke-width="1.6" stroke-dasharray="5 4"/>')
        for t, b in w["real"]:
            s.append(f'<circle cx="{X(t + 0.5):.1f}" cy="{Y(b):.1f}" r="2.6" fill="{col}"/>')
        s.append(f'<text x="20" y="{top + 18}" font-weight="600" font-size="13" fill="{col}">{u}</text>')
        s.append(f'<text x="20" y="{top + 36}" font-size="11.5" fill="{p["muted"]}">face {face:.0f}</text>')
        s.append(f'<text x="20" y="{top + 52}" font-size="11.5" fill="{p["muted"]}">'
                 f'{round(100 * w["rear_share"])}% behind</text>')
    # sweep / circle split
    ytop, ybot = rows[0][1] - 6, rows[1][1] + hgt + 6
    s.append(f'<line x1="{X(sw):.1f}" y1="{ytop}" x2="{X(sw):.1f}" y2="{ybot}" stroke="{p["gold"]}" '
             f'stroke-width="1.4" stroke-dasharray="3 3"/>')
    s.append(f'<text x="{X(sw / 2):.1f}" y="{ytop - 6}" text-anchor="middle" font-size="11.5" '
             f'fill="{p["gold"]}">walking side to side in front</text>')
    s.append(f'<text x="{X((sw + T) / 2):.1f}" y="{ytop - 6}" text-anchor="middle" font-size="11.5" '
             f'fill="{p["gold"]}">walking a circle round both</text>')
    ya = ybot + 18
    for t in range(0, T + 1, 20):
        s.append(f'<text x="{X(t):.1f}" y="{ya}" text-anchor="middle" font-size="11" fill="{p["muted"]}">{t} s</text>')
    s.append(f'<text x="20" y="{ya + 28}" font-size="12">Most of the dots stay in front of the faces, even while the '
             f'described path goes behind them.</text>')
    return "\n".join(s)


# ---------------------------------------------------------------- walk-sweep

def walk_sweep(p):
    s = []
    sw = DATA["sweep"]
    rmax_px = 132.0
    rmax_m = 22.0
    panels = [("Folded to the front (the default)", sw["fold"], 250, p["blue"]),
              ("Both sides kept, mirror prior 0.6", sw["mirror"], 710, p["green"])]
    cy = 228
    s.append('<text x="20" y="26" font-weight="600" font-size="14">24 simulated sources round the two arrays: '
             'which ones the tracker places within 3 m</text>')
    for title, hits, cx, col in panels:
        got = {(b, r) for b, r in hits}
        s.append(f'<text x="{cx}" y="62" text-anchor="middle" font-weight="600" font-size="13" fill="{col}">{title}</text>')
        for r in sw["ranges_m"]:
            rp = rmax_px * r / rmax_m
            s.append(f'<circle cx="{cx}" cy="{cy}" r="{rp:.1f}" fill="none" stroke="{p["grid"]}" stroke-width="1"/>')
        for deg, lab in ((0, "N"), (90, "E"), (180, "S"), (270, "W")):
            a = math.radians(deg)
            rx, ry = cx + (rmax_px + 16) * math.sin(a), cy - (rmax_px + 16) * math.cos(a)
            s.append(f'<text x="{rx:.1f}" y="{ry + 4:.1f}" text-anchor="middle" font-size="11" fill="{p["muted"]}">{lab}</text>')
        # the faces point roughly south-east (about 130 and 140 degrees)
        a = math.radians(135.0)
        ex, ey = cx + 26 * math.sin(a), cy - 26 * math.cos(a)
        s.append(f'<line x1="{cx}" y1="{cy}" x2="{ex:.1f}" y2="{ey:.1f}" stroke="{p["muted"]}" stroke-width="1.4" '
                 f'marker-end="url(#ar)"/>')
        s.append(f'<rect x="{cx - 5}" y="{cy - 5}" width="10" height="10" fill="{p["fg"]}"/>')
        for b in sw["bearings"]:
            for r in sw["ranges_m"]:
                a = math.radians(b)
                rp = rmax_px * r / rmax_m
                x, y = cx + rp * math.sin(a), cy - rp * math.cos(a)
                if (b, r) in got:
                    s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6" fill="{col}"/>')
                else:
                    s.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5.5" fill="none" stroke="{p["muted"]}" stroke-width="1.4"/>')
        s.append(f'<text x="{cx}" y="{cy + rmax_px + 42}" text-anchor="middle" font-size="12.5">'
                 f'{len(got)} of 24 placed</text>')
    yl = cy + rmax_px + 72
    s.append(f'<text x="20" y="{yl}" font-size="12">Rings at 7, 12 and 20 m from the arrays. Filled: placed within 3 m '
             f'by both arrays. The arrow is the way the faces point.</text>')
    s.append(f'<text x="20" y="{yl + 18}" font-size="12">Keeping both sides finds the sources behind the boards, '
             f'but loses the one 20 m out in front at 180 degrees.</text>')
    return "\n".join(s)


def build():
    out = []
    out += _write("p13-walk-bearings", 960, 500, walk_bearings)
    out += _write("p13-walk-sweep", 960, 470, walk_sweep)
    return out


if __name__ == "__main__":
    for path in build():
        print(path.name)
