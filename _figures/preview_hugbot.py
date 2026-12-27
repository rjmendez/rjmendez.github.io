"""Render images/hugbot/*-light/-dark pairs onto their page backgrounds for eyeballing.

python _figures/preview_hugbot.py <out dir> [name prefix]  ->  one PNG per figure pair
"""
from __future__ import annotations

import sys
from pathlib import Path

from hugfig import OUT, PALETTES

dest = (Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()).resolve()
prefix = sys.argv[2] if len(sys.argv) > 2 else ""
dest.mkdir(parents=True, exist_ok=True)
names = sorted({p.name.rsplit("-", 1)[0] for p in OUT.glob("*-light.svg")})
names = [n for n in names if n.startswith(prefix)]

from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    b = pw.chromium.launch()
    pg = b.new_page(viewport={"width": 1500, "height": 600})
    for n in names:
        light, dark = OUT / f"{n}-light.svg", OUT / f"{n}-dark.svg"
        html = ("<html><body style='margin:8px'><div style='display:flex;gap:8px'>"
                f"<div style='flex:1;padding:8px;background:{PALETTES['light']['bg']}'><img style='width:100%' src='{light.as_uri()}'></div>"
                f"<div style='flex:1;padding:8px;background:{PALETTES['dark']['bg']}'><img style='width:100%' src='{dark.as_uri()}'></div>"
                "</div></body></html>")
        page = dest / f"{n}.html"
        page.write_text(html, encoding="utf-8")
        pg.goto(page.as_uri())
        pg.wait_for_timeout(200)
        pg.screenshot(path=str(dest / f"{n}.png"), full_page=True)
        page.unlink()
        print(dest / f"{n}.png")
    b.close()
