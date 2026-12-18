"""Part 15: real bma1 beam audio against the simulator, GATE3 bmba_ants (2026-12-15 capture).
Plots of the committed report, reduced by gen_p15_gate3.py into _figures/data/p15-gate3.json.

- gate3-auc: per ant and discriminator, how well a classifier tells real audio with simulated
  footsteps added from real audio alone (AUC), against the pre-registered pass line (the higher of
  the two real-against-real references). Every dot right of its line fails.
- gate3-levels: beam-1 RMS per block, real background against simulated footsteps alone.
"""
from __future__ import annotations

import json
from pathlib import Path

from fig_p09_diagrams import _write

DATA = json.loads((Path(__file__).parent / "data" / "p15-gate3.json").read_text(encoding="utf-8"))
DISC = [("gbt_scalar", "boosted trees, one record"),
        ("logreg_cells", "logistic regression, last 5 records"),
        ("mlp_cells", "small neural net, last 5 records")]


def gate3_auc(p):
    s = []
    x0, x1 = 330, 900
    lo, hi = 0.40, 1.00

    def X(v):
        return x0 + (x1 - x0) * (v - lo) / (hi - lo)

    ants = [("activity", "activity ant", p["blue"]), ("bird", "bird ant", p["red"]), ("mech", "mechanical ant", p["purple"])]
    s.append('<text x="20" y="26" font-weight="600" font-size="14">Can a classifier tell simulated footsteps '
             'in real beam audio from real audio alone?</text>')
    s.append(f'<text x="20" y="46" font-size="12" fill="{p["muted"]}">Dot: AUC for the simulated blocks. '
             f'Bar: the pass line, set by how well the same classifier splits real audio from real audio.</text>')
    top, band, step = 82, 104, 26
    ybot = top + band * len(ants)
    for v in (0.4, 0.5, 0.6, 0.7, 0.8, 0.9, 1.0):
        x = X(v)
        s.append(f'<line x1="{x:.1f}" y1="{top - 8}" x2="{x:.1f}" y2="{ybot - 10}" stroke="{p["grid"]}" stroke-width="1"/>')
        s.append(f'<text x="{x:.1f}" y="{ybot + 8}" text-anchor="middle" font-size="11" fill="{p["muted"]}">{v:.1f}</text>')
    for i, (a, label, col) in enumerate(ants):
        A = DATA["ants"][a]
        yb = top + band * i
        if i:
            s.append(f'<line x1="20" y1="{yb - 10}" x2="{x1}" y2="{yb - 10}" stroke="{p["grid"]}" stroke-width="1"/>')
        s.append(f'<text x="20" y="{yb + 16}" font-weight="600" font-size="13" fill="{col}">{label}</text>')
        s.append(f'<text x="20" y="{yb + 34}" font-size="11.5" fill="{p["muted"]}">fails</text>')
        for j, (k, dlabel) in enumerate(DISC):
            y = yb + 10 + j * step
            auc, ref, _ok = A["disc"][k]
            s.append(f'<text x="{x0 - 14}" y="{y + 4}" text-anchor="end" font-size="12">{dlabel}</text>')
            s.append(f'<rect x="{X(lo):.1f}" y="{y - 6}" width="{X(ref) - X(lo):.1f}" height="12" '
                     f'fill="{p["green"]}" opacity="0.18"/>')
            s.append(f'<line x1="{X(ref):.1f}" y1="{y - 8}" x2="{X(ref):.1f}" y2="{y + 8}" stroke="{p["green"]}" stroke-width="2"/>')
            s.append(f'<circle cx="{X(auc):.1f}" cy="{y}" r="5" fill="{col}"/>')
            s.append(f'<text x="{X(auc) + 10:.1f}" y="{y + 4}" font-size="11" fill="{p["muted"]}">{auc:.2f}</text>')
    s.append(f'<rect x="20" y="{ybot + 22}" width="22" height="12" fill="{p["green"]}" opacity="0.18"/>')
    s.append(f'<text x="50" y="{ybot + 32}" font-size="12">a dot inside the green band would pass. '
             f'None does: all nine fail.</text>')
    return "\n".join(s)


def gate3_levels(p):
    s = []
    x0, x1 = 250, 900
    vmax = 21000.0
    L = DATA["levels"]

    def X(v):
        return x0 + (x1 - x0) * v / vmax

    s.append('<text x="20" y="26" font-weight="600" font-size="14">How loud beam 1 is, block by block</text>')
    s.append(f'<text x="20" y="46" font-size="12" fill="{p["muted"]}">RMS of the beam samples, in steps of the '
             f'card\'s 2^18 scale. Each dot is one 30-second block.</text>')
    rows = [("real_rms", "real night background", f'{len(L["real_rms"])} blocks, bma1', p["blue"], L["real_median"]),
            ("sim_rms", "simulated footsteps alone", f'{len(L["sim_rms"])} blocks, no background', p["red"], L["sim_median"])]
    ytop = 86
    for v in range(0, 20001, 5000):
        x = X(v)
        s.append(f'<line x1="{x:.1f}" y1="{ytop - 16}" x2="{x:.1f}" y2="{ytop + 2 * 60 - 10}" stroke="{p["grid"]}" stroke-width="1"/>')
        s.append(f'<text x="{x:.1f}" y="{ytop + 2 * 60 + 6}" text-anchor="middle" font-size="11" fill="{p["muted"]}">{v:,}</text>')
    for i, (k, label, sub, col, med) in enumerate(rows):
        y = ytop + i * 60 + 10
        s.append(f'<text x="20" y="{y}" font-weight="600" font-size="13" fill="{col}">{label}</text>')
        s.append(f'<text x="20" y="{y + 18}" font-size="11.5" fill="{p["muted"]}">{sub}</text>')
        for j, v in enumerate(L[k]):
            jit = ((j * 7) % 5 - 2) * 3.2
            s.append(f'<circle cx="{X(v):.1f}" cy="{y + 4 + jit:.1f}" r="3.6" fill="{col}" opacity="0.8"/>')
        s.append(f'<line x1="{X(med):.1f}" y1="{y - 14}" x2="{X(med):.1f}" y2="{y + 22}" stroke="{p["fg"]}" stroke-width="1.6"/>')
        s.append(f'<text x="{X(med):.1f}" y="{y - 18}" text-anchor="middle" font-size="11" fill="{p["fg"]}">median {med:,}</text>')
    yl = ytop + 2 * 60 + 36
    s.append(f'<text x="20" y="{yl}" font-size="12">The footstep level is a guess: 60 dB SPL at 1 m, '
             f'and an overload point of 120 dB SPL for the microphones. Neither is measured.</text>')
    return "\n".join(s)


def build():
    out = []
    out += _write("p15-gate3-auc", 960, 450, gate3_auc)
    out += _write("p15-gate3-levels", 960, 300, gate3_levels)
    return out


if __name__ == "__main__":
    for path in build():
        print(path.name)
