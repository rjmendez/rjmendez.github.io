"""Social preview cards (1200x630 PNG) for each Hugbot5000 part: title plus the part's first figure.

python _figures/og_cards_hugbot.py      # needs `pip install playwright` + `playwright install chromium`

Reads every Hugbot5000 post in _posts/ and writes images/hugbot/og/hugbot5000-part-N.png.
Posts reference the card with `header: og_image: hugbot/og/hugbot5000-part-N.png`.
Same card layout as og_cards.py; only the series name, the title pattern and the paths differ.
"""
from __future__ import annotations

import re

import og_cards
from bmafig import ROOT

OUT = ROOT / "images" / "hugbot" / "og"
TITLE = re.compile(r'^title:\s*"Hugbot5000, Part (\d+):\s*(.+)"\s*$', re.M)
FIG = re.compile(r"\(/images/hugbot/([\w.-]+-light\.(?:svg|png))\)")


def posts():
    for p in sorted((ROOT / "_posts").glob("*hugbot5000-part-*.md")):
        t = p.read_text(encoding="utf-8")
        m = TITLE.search(t)
        f = FIG.search(t)
        if m and f:
            yield int(m.group(1)), m.group(2), ROOT / "images" / "hugbot" / f.group(1)


def main() -> None:
    from playwright.sync_api import sync_playwright

    OUT.mkdir(parents=True, exist_ok=True)
    tmp = OUT / "_card.html"
    with sync_playwright() as pw:
        b = pw.chromium.launch()
        page = b.new_page(viewport={"width": 1200, "height": 630})
        for n, title, fig in posts():
            tmp.write_text(og_cards.card(n, title, fig).replace("BMA360 &middot; PART", "HUGBOT5000 &middot; PART"),
                           encoding="utf-8")
            page.goto(tmp.as_uri())
            page.wait_for_load_state("networkidle")
            out = OUT / f"hugbot5000-part-{n}.png"
            page.screenshot(path=str(out))
            print(out.relative_to(ROOT))
        b.close()
    tmp.unlink()


if __name__ == "__main__":
    main()
