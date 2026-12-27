"""Shared helpers for the Hugbot5000 post figures.

Same mechanism as bmafig.py (palettes, light/dark pairs, matplotlib theme, SVG templates),
with the output directory set to images/hugbot/.

Run everything with:  python _figures/build_hugbot.py
"""
from __future__ import annotations

from pathlib import Path

import bmafig
from bmafig import PALETTES, ROOT, THEMES, mpl_theme  # noqa: F401 - re-exported for figure modules

OUT = ROOT / "images" / "hugbot"
OUT.mkdir(parents=True, exist_ok=True)
DATA = ROOT / "_figures" / "data"


def out_path(name: str, theme: str, ext: str = "svg") -> Path:
    return OUT / f"{name}-{theme}.{ext}"


def save_svg_template(name: str, template: str):
    """template uses {fg}, {muted}, {blue}, ... tokens from PALETTES (literal braces as {{ }})."""
    written = []
    for theme in THEMES:
        path = out_path(name, theme)
        path.write_text(template.format(**PALETTES[theme]), encoding="utf-8")
        written.append(path)
    return written


def save_mpl(name: str, draw, figsize=(9, 4.2)):
    """draw(fig, palette, theme) -> None. Writes both theme variants as SVG."""
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    written = []
    for theme in THEMES:
        rc = dict(mpl_theme(theme))
        rc["svg.hashsalt"] = "hugbot5000"
        with plt.rc_context(rc):
            fig = plt.figure(figsize=figsize)
            draw(fig, PALETTES[theme], theme)
            path = out_path(name, theme)
            fig.savefig(path, bbox_inches="tight", metadata={"Date": None})
            plt.close(fig)
            written.append(path)
    return written


def figure_md(name: str, alt: str, ext: str = "svg") -> str:
    """Markdown for a post."""
    return (f"![{alt}](/images/hugbot/{name}-light.{ext}){{: .only-light}}\n"
            f"![{alt}](/images/hugbot/{name}-dark.{ext}){{: .only-dark}}")


assert bmafig.OUT != OUT


# ---------------------------------------------------------------- SVG building blocks
# Same classes and weights as the BMA360 block diagrams (fig_p01_board.py). Every helper returns
# template text: colours stay as {token} placeholders until save_svg_template fills them in.

FONT = "Segoe UI, Helvetica, Arial, sans-serif"

STYLE = """
  <defs>
    <marker id="ar" markerWidth="9" markerHeight="9" refX="7" refY="4" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="{red}"/></marker>
    <marker id="ac" markerWidth="9" markerHeight="9" refX="7" refY="4" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="{blue}"/></marker>
    <marker id="ag" markerWidth="9" markerHeight="9" refX="7" refY="4" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="{gold}"/></marker>
    <marker id="af" markerWidth="9" markerHeight="9" refX="7" refY="4" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="{fg}"/></marker>
    <marker id="an" markerWidth="9" markerHeight="9" refX="7" refY="4" orient="auto"><path d="M0 0 L8 4 L0 8 z" fill="{green}"/></marker>
  </defs>
  <style>
    .t{{fill:{fg};font-size:14px;font-weight:600}}
    .s{{fill:{muted};font-size:12px}}
    .d{{fill:{fg};font-size:12.5px}}
    .k{{fill:{muted};font-size:12px;font-weight:600}}
    .m{{fill:{muted};font-size:11.5px;font-family:Consolas, Menlo, monospace}}
    .n{{fill:{fg};font-size:22px;font-weight:600}}
    .board{{fill:none;stroke:{edge};stroke-width:1.4;stroke-dasharray:6 4}}
    .chip{{fill:{panel};stroke:{edge};stroke-width:1.2}}
    .warm{{fill:{panel2};stroke:{gold};stroke-width:1.6}}
    .data{{stroke:{red};stroke-width:3.2;fill:none}}
    .ctl{{stroke:{blue};stroke-width:1.6;fill:none;stroke-dasharray:5 4}}
    .rf{{stroke:{gold};stroke-width:2.4;fill:none;stroke-dasharray:2 5;stroke-linecap:round}}
    .flow{{stroke:{fg};stroke-width:1.4;fill:none}}
    .ok{{stroke:{green};stroke-width:2.4;fill:none}}
    .dim{{stroke:{muted};stroke-width:1;fill:none}}
    .off{{stroke:{red};stroke-width:1.6;fill:none;stroke-dasharray:5 4}}
  </style>
"""


def svg(width: int, height: int, body: str) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" '
            f'font-family="{FONT}">' + STYLE + body + "\n</svg>\n")


def box(x, y, w, h, title, lines=(), cls="chip", pad=12):
    """A rounded panel: a 14 px title, then 12 px lines. A line is text or (css class, text)."""
    out = [f'  <rect class="{cls}" x="{x}" y="{y}" width="{w}" height="{h}" rx="5"/>',
           f'  <text class="t" x="{x + pad}" y="{y + 24}">{title}</text>']
    yy = y + 42
    for ln in lines:
        c, txt = ln if isinstance(ln, tuple) else ("s", ln)
        out.append(f'  <text class="{c}" x="{x + pad}" y="{yy}">{txt}</text>')
        yy += 16
    return "\n".join(out) + "\n"


def text(x, y, s, cls="s", anchor="start", fill=None, rotate=None):
    extra = f' fill="{{{fill}}}"' if fill else ""
    tr = f' transform="rotate({rotate} {x} {y})"' if rotate is not None else ""
    return f'  <text class="{cls}" x="{x}" y="{y}" text-anchor="{anchor}"{extra}{tr}>{s}</text>\n'


def path(d, cls="flow", marker="af"):
    m = f' marker-end="url(#{marker})"' if marker else ""
    return f'  <path class="{cls}" d="{d}"{m}/>\n'


def legend(x, y, items):
    """items: (line class, label). Drawn left to right from (x, y)."""
    out = []
    for cls, label in items:
        out.append(f'  <line class="{cls}" x1="{x}" y1="{y}" x2="{x + 40}" y2="{y}"/>')
        out.append(f'  <text class="s" x="{x + 48}" y="{y + 4}">{label}</text>')
        x += 60 + int(len(label) * 6.4)
    return "\n".join(out) + "\n"
