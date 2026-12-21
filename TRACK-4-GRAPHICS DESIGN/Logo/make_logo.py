"""Lumen Studio logo: builds SVG (text converted to outlines, so it needs no fonts)
and transparent PNG exports at 2000x2000 px for 3 variants + a symbol-only mark.
Run:  python3 make_logo.py
"""
import os
from fontTools.ttLib import TTFont
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
FONT = "/usr/share/fonts/truetype/google-fonts/ofl/firasans/FiraSans-SemiBold.ttf"

NAVY, AMBER, BLACK, WHITE = "#0E2A47", "#F4A340", "#000000", "#FFFFFF"

# ---- geometry on a 1000 x 1000 canvas ----
CX = 500
SUN_R = 160
SUN_BASE = 495                      # y of the flat edge of the half sun
LINE_Y, LINE_H, LINE_HALF = 523, 16, 235
TEXT = "LUMEN STUDIO"
TEXT_SIZE = 78                      # px
TRACK = 0.22                        # letter-spacing in em
BASELINE = 665

font = TTFont(FONT)
upm = font["head"].unitsPerEm
glyphs = font.getGlyphSet()
cmap = font.getBestCmap()
hmtx = font["hmtx"]


def text_layout(text, size, track, cx, baseline):
    """Return [(glyph_name, x, char)] centred on cx."""
    scale = size / upm
    adv = [hmtx[cmap[ord(ch)]][0] * scale for ch in text]
    total = sum(adv) + track * size * (len(text) - 1)
    x = cx - total / 2
    out = []
    for ch, a in zip(text, adv):
        out.append((cmap[ord(ch)], x, ch))
        x += a + track * size
    return out


def text_path_d(layout, size, baseline):
    scale = size / upm
    d = []
    for name, x, ch in layout:
        if ch == " ":
            continue
        pen = SVGPathPen(glyphs)
        tpen = TransformPen(pen, (scale, 0, 0, -scale, x, baseline))   # flip y for SVG
        glyphs[name].draw(tpen)
        d.append(pen.getCommands())
    return " ".join(d)


LAYOUT = text_layout(TEXT, TEXT_SIZE, TRACK, CX, BASELINE)
TEXT_D = text_path_d(LAYOUT, TEXT_SIZE, BASELINE)

SUN_D = f"M{CX - SUN_R} {SUN_BASE} A{SUN_R} {SUN_R} 0 0 1 {CX + SUN_R} {SUN_BASE} Z"


def svg(sun, ink, title, symbol_only=False, bg=None):
    parts = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1000 1000" width="1000" height="1000" role="img" aria-labelledby="t">',
             f'  <title id="t">{title}</title>']
    if bg:
        parts.append(f'  <rect width="1000" height="1000" fill="{bg}"/>')
    if symbol_only:
        # re-centre the mark vertically for the symbol-only version
        parts.append('  <g transform="translate(0 64)">')
    parts.append(f'  <path d="{SUN_D}" fill="{sun}"/>')
    parts.append(f'  <rect x="{CX - LINE_HALF}" y="{LINE_Y}" width="{2 * LINE_HALF}" height="{LINE_H}" rx="{LINE_H // 2}" fill="{ink}"/>')
    if symbol_only:
        parts.append('  </g>')
    else:
        parts.append(f'  <path d="{TEXT_D}" fill="{ink}"/>')
    parts.append('</svg>')
    return "\n".join(parts) + "\n"


VARIANTS = {
    "lumen-logo-full-colour": (AMBER, NAVY, "Lumen Studio logo, full colour"),
    "lumen-logo-monochrome-black": (BLACK, BLACK, "Lumen Studio logo, black"),
    "lumen-logo-reversed-white": (WHITE, WHITE, "Lumen Studio logo, reversed white"),
}

# ---------------- PNG (transparent, 2000 x 2000) ----------------
SS = 2   # 1000-unit canvas -> 2000 px


def render_png(path, sun, ink, symbol_only=False, bg=None):
    S = SS * 4                                     # 4x supersampling, then downsample
    size = 1000 * S
    im = Image.new("RGBA", (size, size), bg or (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    dy = 64 if symbol_only else 0
    # half sun
    d.pieslice(((CX - SUN_R) * S, (SUN_BASE - SUN_R + dy) * S, (CX + SUN_R) * S, (SUN_BASE + SUN_R + dy) * S), 180, 360, fill=sun)
    # horizon line (rounded)
    d.rounded_rectangle(((CX - LINE_HALF) * S, (LINE_Y + dy) * S, (CX + LINE_HALF) * S, (LINE_Y + LINE_H + dy) * S),
                        radius=LINE_H * S / 2, fill=ink)
    if not symbol_only:
        f = ImageFont.truetype(FONT, round(TEXT_SIZE * S))
        for name, x, ch in LAYOUT:
            if ch != " ":
                d.text((x * S, BASELINE * S), ch, font=f, fill=ink, anchor="ls")
    im = im.resize((1000 * SS, 1000 * SS), Image.LANCZOS)
    im.save(path)


for name, (sun, ink, title) in VARIANTS.items():
    open(os.path.join(HERE, name + ".svg"), "w").write(svg(sun, ink, title))
    render_png(os.path.join(HERE, name + ".png"), sun, ink)

# symbol-only mark (full colour) for avatars / favicons
open(os.path.join(HERE, "lumen-symbol-full-colour.svg"), "w").write(svg(AMBER, NAVY, "Lumen Studio symbol", symbol_only=True))
render_png(os.path.join(HERE, "lumen-symbol-full-colour.png"), AMBER, NAVY, symbol_only=True)

# ---------------- preview sheet (variants on suitable backgrounds) ----------------
def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


tiles = [("lumen-logo-full-colour", "#FFFFFF"), ("lumen-logo-monochrome-black", "#FFFFFF"),
         ("lumen-logo-reversed-white", NAVY), ("lumen-symbol-full-colour", "#E6EDF4")]
T = 700
sheet = Image.new("RGB", (T * 4, T), "#FFFFFF")
for i, (name, bg) in enumerate(tiles):
    tile = Image.new("RGB", (T, T), bg)
    logo = Image.open(os.path.join(HERE, name + ".png")).resize((T, T), Image.LANCZOS)
    tile.paste(logo, (0, 0), logo)
    sheet.paste(tile, (i * T, 0))
sheet.save(os.path.join(HERE, "lumen-logo-preview-sheet.png"))

open(os.path.join(HERE, "design-rationale.txt"), "w").write(
    "Lumen Studio logo: design rationale\n\n"
    "Lumen means light, so the symbol is a half sun resting on a single horizon line: the moment an idea first appears. "
    "Amber carries the warmth and optimism of that light, while deep navy brings the trust, depth and craft a design studio needs. "
    "I kept it to one shape and one line, set beside a spaced-out sans-serif wordmark, so it stays recognisable at favicon size and in a single colour.\n")
print("done")
