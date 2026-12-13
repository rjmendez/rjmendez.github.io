"""Part 11 figure: the field power and network kit, annotated.

Source: images/BMA360_field_power.jpg, a field photo re-encoded at 2000 px wide with no EXIF.
Labels are read off the photo (the charge controller's printed brand, the switches' TP1..TP8
port labels and PoE LEDs); the tiles' PoE input is the one shown in Parts 1 and 8.
"""
from __future__ import annotations

from PIL import Image, ImageDraw, ImageFont

from bmafig import PALETTES, ROOT, THEMES, out_path

PHOTO = ROOT / "images" / "BMA360_field_power.jpg"
FONTS = {False: "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
         True: "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"}

# (label, sublabel, target point, label box top-left), in the 2000 px photo
CALLOUTS = [
    ("Eco-Worthy charge controller", "", (1060, 130), (1380, 40)),
    ("Two 8-port PoE switches", "stacked, ports TP1 to TP8 each", (940, 430), (40, 40)),
    ("Ethernet runs out to the yard", "the tiles take power over Ethernet", (1800, 650), (1330, 960)),
]


def _font(size: int, bold: bool = False):
    try:
        return ImageFont.truetype(FONTS[bold], size)
    except OSError:
        return ImageFont.load_default()


def _annotated(theme: str) -> Image.Image:
    p = PALETTES[theme]
    im = Image.open(PHOTO).convert("RGB")
    d = ImageDraw.Draw(im, "RGBA")
    f1, f2 = _font(30, bold=True), _font(23)
    box_fill = (255, 255, 255, 235) if theme == "light" else (59, 63, 69, 235)
    line = p["gold"] if theme == "dark" else "#ffd54a"
    for title, sub, (tx, ty), (ax, ay) in CALLOUTS:
        tw = max(d.textlength(title, font=f1), d.textlength(sub, font=f2) if sub else 0)
        bh = 76 if sub else 46
        bx0, by0, bx1, by1 = ax, ay, ax + tw + 28, ay + bh
        cx = min(max(tx, bx0), bx1)
        cy = by1 if ty > by1 else (by0 if ty < by0 else ty)
        d.line([(cx, cy), (tx, ty)], fill="#000000", width=8)
        d.line([(cx, cy), (tx, ty)], fill=line, width=4)
        d.ellipse([tx - 11, ty - 11, tx + 11, ty + 11], outline="#000000", width=7)
        d.ellipse([tx - 11, ty - 11, tx + 11, ty + 11], outline=line, width=3)
        d.rounded_rectangle([bx0, by0, bx1, by1], radius=7, fill=box_fill, outline=p["edge"], width=2)
        d.text((bx0 + 14, by0 + 7), title, font=f1, fill=p["fg"])
        if sub:
            d.text((bx0 + 14, by0 + 43), sub, font=f2, fill=p["muted"])
    return im


def build():
    out = []
    for theme in THEMES:
        path = out_path("p11-field-power-callouts", theme, "jpg")
        _annotated(theme).save(path, quality=85, optimize=True, progressive=True)
        out.append(path)
    return out


if __name__ == "__main__":
    for path in build():
        print(path.name)
