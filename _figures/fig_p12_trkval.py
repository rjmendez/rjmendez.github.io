"""Part 12: the two-array tracker validation run of 2026-12-07 (bma360dx-firmware
docs/TRKVAL_2026-12-07.md). Plots of the committed run data, reduced by gen_p12_trkval.py
into _figures/data/p12-trkval.json.

- levels: each array's direction-map peak level above its own median, maximum per 10 s bin,
  with the analysis tool's loud line at +6 dB.
- bearings: where each array's direction-map peaks point, as compass bearings with the
  recorded (stale) poses.
"""
from __future__ import annotations

import json
from pathlib import Path

from fig_p09_diagrams import _write

DATA = json.loads((Path(__file__).parent / "data" / "p12-trkval.json").read_text(encoding="utf-8"))
NAMES = {"bma1": "bma1 (board B)", "bma2": "bma2 (board C)"}


def _fmt(n):
    return f"{n:,}"


# ---------------------------------------------------------------- levels

def levels(p):
    s = []
    x0, x1 = 150, 930
    lo, hi = -6.0, 21.0
    rows = [("bma1", 56, p["blue"]), ("bma2", 196, p["red"])]
    hgt = 110
    lv = DATA["levels"]
    nb = len(lv["bma1"])
    dur_min = DATA["duration_s"] / 60.0
    loud = DATA["loud_db"]

    def X(k):
        return x0 + (x1 - x0) * (k * DATA["bin_s"] / 60.0) / dur_min

    s.append(f'<text x="20" y="26" font-weight="600" font-size="14">How loud each array\'s direction map got, '
             f'over 105 minutes on December 7</text>')
    for u, top, col in rows:
        def Y(v, top=top):
            v = max(lo, min(hi, v))
            return top + hgt * (hi - v) / (hi - lo)
        # frame and grid
        for v in (0, 10, 20):
            s.append(f'<line x1="{x0}" y1="{Y(v):.1f}" x2="{x1}" y2="{Y(v):.1f}" stroke="{p["grid"]}" stroke-width="1"/>')
            s.append(f'<text x="{x0 - 8}" y="{Y(v) + 4:.1f}" text-anchor="end" font-size="11" '
                     f'fill="{p["muted"]}">{v:+d} dB</text>')
        pts = " ".join(f"{X(k + 0.5):.1f},{Y(v):.1f}" for k, v in enumerate(lv[u]) if v == v)
        s.append(f'<polyline points="{pts}" fill="none" stroke="{col}" stroke-width="1.2"/>')
        s.append(f'<line x1="{x0}" y1="{Y(loud):.1f}" x2="{x1}" y2="{Y(loud):.1f}" stroke="{p["gold"]}" '
                 f'stroke-width="1.6" stroke-dasharray="6 4"/>')
        s.append(f'<text x="20" y="{top + 18}" font-weight="600" font-size="13" fill="{col}">{u}</text>')
        n = DATA["loud_polls"].get(u, 0)
        s.append(f'<text x="20" y="{top + 36}" font-size="11.5" fill="{p["muted"]}">loud in</text>')
        s.append(f'<text x="20" y="{top + 52}" font-size="11.5" fill="{p["muted"]}">'
                 f'{_fmt(n)} poll{"s" if n != 1 else ""}</text>')
    # shared time axis
    ya = 196 + hgt + 18
    for m in range(0, 106, 15):
        x = x0 + (x1 - x0) * m / dur_min
        s.append(f'<text x="{x:.1f}" y="{ya}" text-anchor="middle" font-size="11" fill="{p["muted"]}">{m}</text>')
    s.append(f'<text x="{(x0 + x1) / 2}" y="{ya + 16}" text-anchor="middle" font-size="11.5" '
             f'fill="{p["muted"]}">minutes after 09:53 UTC</text>')
    s.append(f'<text x="{x1}" y="{56 - 8}" text-anchor="end" font-size="11.5" fill="{p["gold"]}">'
             f'dashed: 6 dB over that array\'s own median, the "loud" line</text>')
    s.append(f'<text x="20" y="{ya + 44}" font-size="12.5" font-weight="600">Polls where both arrays were '
             f'loud at once: {_fmt(DATA["both_loud_polls"])} of {_fmt(DATA["polls"])}</text>')
    s.append(f'<text x="20" y="{ya + 62}" font-size="11.5" fill="{p["faint"]}">Each line is the highest '
             f'level in every 10 s, relative to that array\'s median over the whole run. '
             f'The hub was polled every 0.5 s.</text>')
    return "\n".join(s)


# ---------------------------------------------------------------- bearings

def bearings(p):
    s = []
    x0, x1 = 120, 930
    rows = [("bma1", 70, p["blue"]), ("bma2", 180, p["red"])]
    hgt = 80
    hist = DATA["bearing_hist_10deg"]
    peak = max(max(v) for v in hist.values())
    bw = (x1 - x0) / 36.0

    def X(deg):
        return x0 + (x1 - x0) * deg / 360.0

    s.append('<text x="20" y="26" font-weight="600" font-size="14">Where each array\'s direction-map peak '
             'pointed, as a compass bearing</text>')
    s.append(f'<text x="20" y="44" font-size="11.5" fill="{p["muted"]}">Converted with the recorded poses, '
             f'which were not re-measured before this run</text>')
    # overlap: bins where both arrays have peaks
    both = [i for i in range(36) if hist["bma1"][i] and hist["bma2"][i]]
    if both:
        a, b = X(both[0] * 10), X((both[-1] + 1) * 10)
        s.append(f'<rect x="{a:.1f}" y="{rows[0][1] - 4}" width="{b - a:.1f}" height="{rows[1][1] + hgt - rows[0][1] + 8}" '
                 f'fill="{p["gold"]}" opacity="0.14"/>')
        s.append(f'<text x="{(a + b) / 2:.1f}" y="{rows[0][1] - 8}" text-anchor="middle" font-size="11.5" '
                 f'fill="{p["gold"]}">both arrays</text>')
    for u, top, col in rows:
        base = top + hgt
        s.append(f'<line x1="{x0}" y1="{base}" x2="{x1}" y2="{base}" stroke="{p["edge"]}" stroke-width="1"/>')
        for i, n in enumerate(hist[u]):
            if not n:
                continue
            h = hgt * n / peak
            s.append(f'<rect x="{X(i * 10) + 1:.1f}" y="{base - h:.1f}" width="{bw - 2:.1f}" height="{h:.1f}" '
                     f'fill="{col}" opacity="0.85"/>')
        s.append(f'<text x="20" y="{top + 30}" font-weight="600" font-size="13" fill="{col}">{u}</text>')
        s.append(f'<text x="20" y="{top + 48}" font-size="11.5" fill="{p["muted"]}">{_fmt(sum(hist[u]))} peaks</text>')
    ya = rows[1][1] + hgt + 18
    for deg, lab in ((0, "N"), (90, "E"), (180, "S"), (270, "W"), (360, "N")):
        s.append(f'<text x="{X(deg):.1f}" y="{ya}" text-anchor="middle" font-size="11.5" '
                 f'fill="{p["muted"]}">{lab} {deg}</text>')
    s.append(f'<text x="20" y="{ya + 30}" font-size="12">Each array only reports directions in front of its '
             f'own face, so each fills about half the compass.</text>')
    s.append(f'<text x="20" y="{ya + 48}" font-size="12">In the recorded poses the two halves overlap only to the '
             f'south-west, so their bearings differ by about 90 degrees whatever the sound does.</text>')
    return "\n".join(s)


def build():
    out = []
    out += _write("p12-levels", 960, 410, levels)
    out += _write("p12-bearings", 960, 340, bearings)
    return out


if __name__ == "__main__":
    for path in build():
        print(path.name)
