"""Social preview cards without a browser: the same 1200x630 layout as og_cards.py, drawn as SVG and rasterised with cairosvg.

python _figures/og_cards_svg.py 14 15      # only the parts named; needs `pip install cairosvg pillow`

Use it where Chromium isn't available. og_cards.py stays the reference layout; this copies its sizes and colours, wraps the title
with the font's own metrics (DejaVu Sans Bold, which the earlier cards were rendered in) and embeds the part's first figure.
"""
from __future__ import annotations

import base64
import html
import re
import sys
from pathlib import Path

import cairosvg
from PIL import ImageFont

from bmafig import PALETTES, ROOT
from og_cards import OUT, posts

W, H, BAR, LEFT = 1200, 630, 14, 470
FONT = "DejaVu Sans"


def _font_path(bold: bool) -> str:
    import subprocess
    pat = f"{FONT}:bold" if bold else FONT
    return subprocess.run(["fc-match", "-f", "%{file}", pat], capture_output=True, text=True, check=True).stdout


def wrap(text: str, size: int, width: int) -> list[str]:
    f = ImageFont.truetype(_font_path(True), size)
    lines, cur = [], ""
    for w in text.split():
        t = f"{cur} {w}".strip()
        if cur and f.getlength(t) > width:
            lines.append(cur)
            cur = w
        else:
            cur = t
    return lines + [cur] if cur else lines


def fig_size(svg: str) -> tuple[float, float]:
    m = re.search(r'viewBox="[\d.\-]+ [\d.\-]+ ([\d.]+) ([\d.]+)"', svg) or re.search(r'width="([\d.]+)"[^>]*height="([\d.]+)"', svg)
    return float(m.group(1)), float(m.group(2))


def card(n: int, title: str, fig: Path) -> str:
    p = PALETTES["light"]
    svg = fig.read_text(encoding="utf-8")
    fw, fh = fig_size(svg)
    bx, by, bw, bh = LEFT + 10, BAR + 36, W - LEFT - 10 - 48, min(540, H - BAR - 72)
    s = min(bw / fw, bh / fh)
    iw, ih = fw * s, fh * s
    ix, iy = bx + (bw - iw) / 2, by + (bh - ih) / 2
    uri = "data:image/svg+xml;base64," + base64.b64encode(svg.encode("utf-8")).decode()
    lines = wrap(title, 50, LEFT - 60 - 30)
    h1 = "".join(f'<tspan x="60" dy="{0 if i == 0 else 56}">{html.escape(t)}</tspan>' for i, t in enumerate(lines))
    return f"""<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{W}" height="{H}" viewBox="0 0 {W} {H}">
<rect width="{W}" height="{H}" fill="{p['bg']}"/>
<rect x="{LEFT}" y="{BAR}" width="{W - LEFT}" height="{H - BAR}" fill="{p['panel']}"/>
<rect width="{W}" height="{BAR}" fill="{p['blue']}"/>
<text x="60" y="96" font-family="{FONT}" font-weight="bold" font-size="24" fill="{p['blue']}">BMA360 · PART {n}</text>
<text x="60" y="163" font-family="{FONT}" font-weight="bold" font-size="50" fill="{p['fg']}">{h1}</text>
<text x="60" y="584" font-family="{FONT}" font-size="22" fill="{p['muted']}">rjmendez.github.io</text>
<image x="{ix:.1f}" y="{iy:.1f}" width="{iw:.1f}" height="{ih:.1f}" xlink:href="{uri}"/>
</svg>"""


def main(parts: list[int]) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for n, title, fig in posts():
        if n in parts:
            out = OUT / f"bma360-part-{n}.png"
            cairosvg.svg2png(bytestring=card(n, title, fig).encode("utf-8"), write_to=str(out), output_width=W, output_height=H)
            print(out.relative_to(ROOT))


if __name__ == "__main__":
    main([int(a) for a in sys.argv[1:]])
