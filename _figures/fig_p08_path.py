"""Part 8: the one-wire path from the Cyclone to a host PC, with what has run at each stage.

Every count comes from the Part 8 draft: the transmitter's simulated output matches the
reference vector, the receiver passes RTL and open-flow checks, one board B run put
8,509,310 records in the ring, and a separate board B run captured 4,416,265 on the host.
"""
from __future__ import annotations

from fig_p09_diagrams import _arrow, _box, _write


def path(p):
    s = []
    s.append('<text x="20" y="26" font-weight="600" font-size="14">The one wire out: Cyclone to host, '
             'with no Dante in the path</text>')
    y, h = 64, 58
    boxes = [
        (10, 150, "Cyclone V", "LINK1W transmitter", p["blue"],
         ["Icarus: output matches", "the reference vector"]),
        (300, 150, "Zynq PL", "LINK1W receiver", p["blue"],
         ["RTL and open-flow", "checks pass"]),
        (480, 170, "DDR ring", "on the card", p["green"],
         ["board B: 8,509,310 records,", "no gaps, no duplicates,", "no CRC violations"]),
        (680, 160, "UDP sender", "program on the card", p["green"],
         ["sends ring records", "as UDP"]),
        (900, 150, "Host PC", "capture", p["purple"],
         ["board B: 4,416,265", "records, no sequence", "or frame-counter gaps"]),
    ]
    for x, w, title, sub, col, notes in boxes:
        s.append(_box(x, y, w, h, p["panel"], col, title, sub, p))
        for i, line in enumerate(notes):
            s.append(f'<text x="{x + w / 2}" y="{y + h + 24 + 16 * i}" text-anchor="middle" font-size="11.5" '
                     f'fill="{p["muted"]}">{line}</text>')
    cy = y + h / 2
    # the single wire, drawn heavier than the other arrows
    s.append(f'<line x1="160" y1="{cy}" x2="296" y2="{cy}" stroke="{p["gold"]}" stroke-width="3" '
             f'marker-end="url(#ar)"/>')
    s.append(f'<text x="228" y="{cy - 10}" text-anchor="middle" font-size="12" font-weight="600" '
             f'fill="{p["gold"]}">one wire</text>')
    s.append(f'<text x="228" y="{cy + 20}" text-anchor="middle" font-size="11" fill="{p["muted"]}">'
             f'R9 to W13</text>')
    s.append(_arrow(450, cy, 478, cy, p))
    s.append(_arrow(650, cy, 678, cy, p))
    s.append(_arrow(840, cy, 898, cy, p))
    s.append(f'<text x="20" y="246" font-size="12" fill="{p["muted"]}">Two separate exploratory board B runs. '
             f'Each record carries eight 24-bit lanes.</text>')
    return "\n".join(s)


def build():
    return _write("p08-one-wire-path", 1060, 258, path)


if __name__ == "__main__":
    for out in build():
        print(out.name)
