"""Part 14: the first trained ants against ant 0, held out on bma1, 2026-12-15. Plots of committed
firmware-repo numbers, reduced by gen_p14_ants.py into _figures/data/p14-ants.json.

- ants-heldout: per head (vehicle, other, bird), AUC against unlabelled windows with 95 % intervals
  for ant 0 (the untrained activity score), map_logit_v1 (the first trained Zynq ant) and the
  mushroom-body scorer, with chance at 0.5.
"""
from __future__ import annotations

import json
from pathlib import Path

from fig_p09_diagrams import _write

DATA = json.loads((Path(__file__).parent / "data" / "p14-ants.json").read_text(encoding="utf-8"))


def ants_heldout(p):
    s = []
    x0, x1 = 300, 900
    lo, hi = 0.40, 0.62

    def X(v):
        return x0 + (x1 - x0) * (v - lo) / (hi - lo)

    models = [("ant0", "ant 0, untrained", p["muted"]),
              ("map_logit_v1", "map_logit_v1, trained", p["blue"]),
              ("mushroom_body", "mushroom body, trained", p["green"])]
    heads = [("vehicle", "vehicle"), ("other", "other"), ("bird", "bird")]
    s.append('<text x="20" y="26" font-weight="600" font-size="14">Held-out day (bma1, December 15): '
             'how well each score picks out labelled windows</text>')
    s.append(f'<text x="20" y="46" font-size="12" fill="{p["muted"]}">AUC against unlabelled windows, '
             f'with 95% intervals from resampling whole tracks. 0.5 is a coin toss.</text>')
    top, band, step = 78, 112, 26
    ybot = top + band * len(heads)
    # grid
    for v in (0.40, 0.45, 0.50, 0.55, 0.60):
        x = X(v)
        dash = ' stroke-dasharray="5 4"' if v == 0.5 else ""
        col = p["gold"] if v == 0.5 else p["grid"]
        s.append(f'<line x1="{x:.1f}" y1="{top - 6}" x2="{x:.1f}" y2="{ybot}" stroke="{col}" stroke-width="1.2"{dash}/>')
        s.append(f'<text x="{x:.1f}" y="{ybot + 18}" text-anchor="middle" font-size="11" fill="{p["muted"]}">{v:.2f}</text>')
    s.append(f'<text x="{X(0.5):.1f}" y="{ybot + 36}" text-anchor="middle" font-size="11.5" fill="{p["gold"]}">chance</text>')
    for i, (key, label) in enumerate(heads):
        h = DATA["slow"][key]
        yb = top + band * i
        if i:
            s.append(f'<line x1="20" y1="{yb - 8}" x2="{x1}" y2="{yb - 8}" stroke="{p["grid"]}" stroke-width="1"/>')
        s.append(f'<text x="20" y="{yb + 16}" font-weight="600" font-size="13">{label}</text>')
        s.append(f'<text x="20" y="{yb + 34}" font-size="11.5" fill="{p["muted"]}">{h["positives"]} windows</text>')
        s.append(f'<text x="20" y="{yb + 50}" font-size="11.5" fill="{p["muted"]}">on {h["tracks"]} tracks</text>')
        for j, (m, mlabel, col) in enumerate(models):
            y = yb + 14 + j * step
            v, a, b = h[m]
            s.append(f'<text x="{x0 - 14}" y="{y + 4}" text-anchor="end" font-size="12" fill="{col}">{mlabel}</text>')
            s.append(f'<line x1="{X(a):.1f}" y1="{y}" x2="{X(b):.1f}" y2="{y}" stroke="{col}" stroke-width="2.2"/>')
            for e in (a, b):
                s.append(f'<line x1="{X(e):.1f}" y1="{y - 5}" x2="{X(e):.1f}" y2="{y + 5}" stroke="{col}" stroke-width="1.6"/>')
            s.append(f'<circle cx="{X(v):.1f}" cy="{y}" r="4.6" fill="{col}"/>')
            s.append(f'<text x="{X(b) + 8:.1f}" y="{y + 4}" font-size="11" fill="{p["muted"]}">{v:.3f}</text>')
    s.append(f'<text x="20" y="{ybot + 62}" font-size="12">Every interval crosses chance, and neither trained ant '
             f'beats ant 0 by more than the interval.</text>')
    return "\n".join(s)


def build():
    return _write("p14-ants-heldout", 960, 490, ants_heldout)


if __name__ == "__main__":
    for path in build():
        print(path.name)
