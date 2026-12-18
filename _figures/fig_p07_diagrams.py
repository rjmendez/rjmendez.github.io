"""Part 7 diagram: the two duplicate Dante transmit flows.

An explanatory drawing of a rule stated in the Part 7 draft, not a plot of capture data: the
frame counter steps by 16 per packet; in capture C the two flows sit six frames apart and carry
the same eight channels bit for bit on every overlapping sample.
"""
from __future__ import annotations


from fig_p09_diagrams import MONO, _arrow, _write


# ---------------------------------------------------------------- two flows

def two_flows(p):
    s = []
    x0, fx = 120, 9.5

    def X(f):
        return x0 + f * fx

    s.append('<text x="20" y="24" font-weight="600" font-size="14">Two transmit flows, one stream '
             '(capture C)</text>')
    rows = [("flow 1", 0, 46, p["blue"]), ("flow 2", 6, 92, p["purple"])]
    for label, off, y, col in rows:
        s.append(f'<text x="20" y="{y + 20}" font-size="13" font-weight="600" fill="{col}">{label}</text>')
        for k in range(5):
            a = off + 16 * k
            s.append(f'<rect x="{X(a)}" y="{y}" width="{16 * fx - 2}" height="30" rx="3" '
                     f'fill="{p["panel"]}" stroke="{col}" stroke-width="1.5"/>')
            s.append(f'<text x="{X(a) + 8 * fx - 1}" y="{y + 19}" text-anchor="middle" font-size="11" '
                     f'font-family="{MONO}" fill="{p["muted"]}">{a}–{a + 15}</text>')
    # six-frame offset bracket
    s.append(f'<line x1="{X(0)}" y1="84" x2="{X(6)}" y2="84" stroke="{p["gold"]}" stroke-width="2"/>')
    s.append(f'<text x="{X(6) + 6}" y="88" font-size="11.5" fill="{p["gold"]}">6-frame offset</text>')
    s.append(f'<line x1="{X(0)}" y1="80" x2="{X(0)}" y2="88" stroke="{p["gold"]}" stroke-width="2"/>')
    s.append(f'<line x1="{X(6)}" y1="80" x2="{X(6)}" y2="88" stroke="{p["gold"]}" stroke-width="2"/>')
    # merged stream
    y = 166
    s.append(_arrow(X(43), 124, X(43), y - 3, p))
    s.append(f'<text x="20" y="{y + 20}" font-size="13" font-weight="600" fill="{p["green"]}">merged</text>')
    s.append(f'<rect x="{X(0)}" y="{y}" width="{X(86) - X(0)}" height="30" rx="3" fill="{p["panel2"]}" '
             f'stroke="{p["green"]}" stroke-width="1.5"/>')
    s.append(f'<text x="{(X(0) + X(86)) / 2}" y="{y + 19}" text-anchor="middle" font-size="12">'
             f'one stream, ordered by frame index, overlapping samples kept once</text>')
    # frame axis
    ya = 214
    s.append(f'<line x1="{X(0)}" y1="{ya}" x2="{X(86)}" y2="{ya}" stroke="{p["edge"]}"/>')
    for f in range(0, 87, 16):
        s.append(f'<line x1="{X(f)}" y1="{ya}" x2="{X(f)}" y2="{ya + 5}" stroke="{p["edge"]}"/>')
        s.append(f'<text x="{X(f)}" y="{ya + 18}" text-anchor="middle" font-size="11" '
                 f'fill="{p["muted"]}">{f}</text>')
    s.append(f'<text x="{X(86)}" y="{ya - 5}" text-anchor="end" font-size="11" fill="{p["muted"]}">'
             f'frame index</text>')
    s.append(f'<text x="20" y="{ya + 42}" font-size="12" fill="{p["muted"]}">Each packet carries 16 frames '
             f'of 8 channels. Where the flows overlap, all eight channels match bit for bit.</text>')
    s.append(f'<text x="20" y="{ya + 58}" font-size="12" fill="{p["muted"]}">The offset between the flows '
             f'differs from capture to capture.</text>')
    return "\n".join(s)


def build():
    out = []
    out += _write("p07-two-flows", 1000, 284, two_flows)
    return out


if __name__ == "__main__":
    for path in build():
        print(path.name)
