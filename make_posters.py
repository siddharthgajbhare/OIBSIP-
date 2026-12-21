"""Two original posters.
 1. Sunrise Sprint   - A4 event poster (print), palette: navy / amber / white
 2. Refill, Don't Landfill - 1080x1080 social post (awareness), palette: forest green / lime / mist white
Run:  python3 make_posters.py
Outputs: PDF + PNG for each (A4 PNG is 300 DPI = 2480 x 3508 px).
"""
import math, os, subprocess
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor, Color
from reportlab.lib.units import mm

HERE = os.path.dirname(os.path.abspath(__file__))
GF = "/usr/share/fonts/truetype/google-fonts"
OFL = GF + "/ofl"
for name, path in {
    "Anton": f"{OFL}/anton/Anton-Regular.ttf",
    "Fira": f"{OFL}/firasans/FiraSans-Regular.ttf",
    "Fira-Medium": f"{OFL}/firasans/FiraSans-Medium.ttf",
    "Fira-Semi": f"{OFL}/firasans/FiraSans-SemiBold.ttf",
    "Poppins": f"{GF}/Poppins-Regular.ttf",
    "Poppins-Medium": f"{GF}/Poppins-Medium.ttf",
    "Poppins-Bold": f"{GF}/Poppins-Bold.ttf",
}.items():
    pdfmetrics.registerFont(TTFont(name, path))


# ---------------------------------------------------------------- contrast helper
def lum(hexcol):
    h = hexcol.lstrip("#")
    rgb = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    lin = [v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4 for v in rgb]
    return 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]


def contrast(a, b):
    la, lb = sorted((lum(a), lum(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


class Page:
    """Drawing helpers with y measured from the TOP of the page."""

    def __init__(self, path, w, h):
        self.w, self.h = w, h
        self.c = canvas.Canvas(path, pagesize=(w, h))

    def Y(self, y):
        return self.h - y

    def rect(self, x, y, w, h, col, r=0):
        self.c.setFillColor(col)
        if r:
            self.c.roundRect(x, self.Y(y + h), w, h, r, stroke=0, fill=1)
        else:
            self.c.rect(x, self.Y(y + h), w, h, stroke=0, fill=1)

    def circle(self, cx, cy, r, col):
        self.c.setFillColor(col)
        self.c.circle(cx, self.Y(cy), r, stroke=0, fill=1)

    def text(self, x, y, s, font, size, col, anchor="l", track=0):
        w = pdfmetrics.stringWidth(s, font, size) + track * max(len(s) - 1, 0)
        if anchor == "c":
            x -= w / 2
        elif anchor == "r":
            x -= w
        t = self.c.beginText(x, self.Y(y))
        t.setFont(font, size)
        t.setFillColor(col)
        t.setCharSpace(track)
        t.textOut(s)
        self.c.drawText(t)

    def para(self, x, y, s, font, size, col, width, leading):
        words, line = s.split(), ""
        for w_ in words:
            test = (line + " " + w_).strip()
            if pdfmetrics.stringWidth(test, font, size) <= width:
                line = test
            else:
                self.text(x, y, line, font, size, col)
                y += leading
                line = w_
        self.text(x, y, line, font, size, col)
        return y + leading

    def arrow(self, x, y, length, col, lw, head):
        """Right-pointing arrow, tail at (x, y)."""
        self.c.setStrokeColor(col)
        self.c.setFillColor(col)
        self.c.setLineWidth(lw)
        self.c.line(x, self.Y(y), x + length - head * 0.6, self.Y(y))
        p = self.c.beginPath()
        p.moveTo(x + length, self.Y(y))
        p.lineTo(x + length - head, self.Y(y) + head * 0.62)
        p.lineTo(x + length - head, self.Y(y) - head * 0.62)
        p.close()
        self.c.drawPath(p, stroke=0, fill=1)

    def save(self):
        self.c.showPage()
        self.c.save()


# ================================================================ POSTER 1: A4 EVENT
NAVY, AMBER, WHITE = "#0E2A47", "#F4A340", "#FFFFFF"
A4W, A4H = 210 * mm, 297 * mm
pdf1 = os.path.join(HERE, "poster1-sunrise-sprint-A4.pdf")
P = Page(pdf1, A4W, A4H)
c = P.c
P.c.setTitle("Sunrise Sprint - design hackathon poster")

P.rect(0, 0, A4W, A4H, HexColor(NAVY))

# --- custom graphic: rising sun made of concentric half-circles on a horizon ---
SUN_CX, HORIZON = 415, 736
for r, col in [(172, Color(1, 1, 1, alpha=0.06)), (132, Color(1, 1, 1, alpha=0.10)),
               (92, Color(0.957, 0.639, 0.251, alpha=0.45)), (50, HexColor(AMBER))]:
    c.setFillColor(col)
    c.saveState()
    clip = c.beginPath()
    clip.rect(0, P.Y(HORIZON), A4W, HORIZON)           # keep only the part above the horizon
    c.clipPath(clip, stroke=0, fill=0)
    c.circle(SUN_CX, P.Y(HORIZON), r, stroke=0, fill=1)
    c.restoreState()
P.rect(0, HORIZON, A4W, 2.5, HexColor(WHITE))

# --- brand line ---
c.setFillColor(HexColor(AMBER))
c.saveState()
mark = c.beginPath()
mark.moveTo(48 + 12, P.Y(70))
mark.arcTo(48 - 12, P.Y(70) - 12, 48 + 12, P.Y(70) + 12, 0, 180)
mark.close()
c.drawPath(mark, stroke=0, fill=1)
c.restoreState()
P.rect(48 - 17, 73, 34, 2.4, HexColor(WHITE), 1)
P.text(78, 74, "LUMEN STUDIO PRESENTS", "Fira-Semi", 12, HexColor(WHITE), track=2.4)

# --- headline / subheadline / body / facts / CTA ---
P.text(46, 205, "SUNRISE", "Anton", 124, HexColor(WHITE))
P.text(46, 332, "SPRINT", "Anton", 124, HexColor(AMBER))

y = P.para(48, 388, "A 48-hour design hackathon for students and first-time creators.",
           "Fira-Medium", 21, HexColor(WHITE), 470, 28)

P.para(48, y + 14, "Pick a brief at sunrise, build through the night and pitch to our jury. "
       "Mentors, snacks and prizes included.", "Fira", 14.5, Color(1, 1, 1, alpha=0.9), 440, 21)

facts = [("WHEN", "14-15 March 2027"), ("WHERE", "Lumen Studio Loft, Mumbai"), ("ENTRY", "Free, teams of 3")]
fx = 48
for label, value in facts:
    P.text(fx, 524, label, "Fira-Semi", 10, HexColor(AMBER), track=2)
    P.text(fx, 544, value, "Fira-Medium", 14, HexColor(WHITE))
    fx += pdfmetrics.stringWidth(value, "Fira-Medium", 14) + 34

# CTA
P.rect(48, 762, 232, 52, HexColor(AMBER), 26)
P.text(48 + 26, 794, "REGISTER FREE", "Fira-Semi", 15, HexColor(NAVY), track=1.6)
P.arrow(48 + 188, 788, 30, HexColor(NAVY), 2.6, 11)
P.text(304, 784, "lumenstudio.design/sprint", "Fira-Medium", 15, HexColor(WHITE))
P.text(304, 802, "Applications close 1 March", "Fira", 11.5, Color(1, 1, 1, alpha=0.8))
P.save()

# ================================================================ POSTER 2: 1080 SQUARE CAMPAIGN
GREEN, LIME, MIST = "#0F3B2E", "#9BE564", "#F2F7F2"
S = 1080
pdf2 = os.path.join(HERE, "poster2-refill-1080x1080.pdf")
Q = Page(pdf2, S, S)
c = Q.c
c.setTitle("Refill, Don't Landfill - campaign post")
Q.rect(0, 0, S, S, HexColor(GREEN))

# --- custom graphic: reusable bottle inside a refill loop ---
CX, CY, CR = 790, 690, 250
Q.circle(CX, CY, CR, HexColor(LIME))
dark = HexColor(GREEN)
# bottle
Q.rect(CX - 28, 556, 56, 28, dark, 6)                 # cap
Q.rect(CX - 22, 582, 44, 34, dark, 4)                 # neck
Q.rect(CX - 62, 608, 124, 222, dark, 40)              # body
# water drop + wave inside the bottle
cyd = Q.Y(716)
p = c.beginPath()
s = 22
p.moveTo(CX, cyd + 1.75 * s)
p.curveTo(CX + 0.35 * s, cyd + 1.1 * s, CX + s, cyd + 0.65 * s, CX + s, cyd)
p.arcTo(CX - s, cyd - s, CX + s, cyd + s, 0, -180)
p.curveTo(CX - s, cyd + 0.65 * s, CX - 0.35 * s, cyd + 1.1 * s, CX, cyd + 1.75 * s)
p.close()
c.setFillColor(HexColor(LIME))
c.drawPath(p, stroke=0, fill=1)
Q.rect(CX - 40, 782, 80, 8, HexColor(LIME), 4)

# refill loop: two arcs with arrowheads
R = 208
c.setStrokeColor(dark)
c.setFillColor(dark)
c.setLineWidth(18)
c.setLineCap(1)
for a0, a1 in ((22, 152), (202, 332)):
    c.arc(CX - R, Q.Y(CY) - R, CX + R, Q.Y(CY) + R, a0, a1 - a0)
    ang = math.radians(a1)
    px, py = CX + R * math.cos(ang), Q.Y(CY) + R * math.sin(ang)
    tx, ty = -math.sin(ang), math.cos(ang)             # tangent (counter-clockwise)
    nx, ny = math.cos(ang), math.sin(ang)              # radial
    tip = (px + tx * 34, py + ty * 34)
    b1 = (px + nx * 28, py + ny * 28)
    b2 = (px - nx * 28, py - ny * 28)
    tri = c.beginPath()
    tri.moveTo(*tip); tri.lineTo(*b1); tri.lineTo(*b2); tri.close()
    c.drawPath(tri, stroke=0, fill=1)

# --- type ---
Q.text(80, 118, "A REFILL CAMPAIGN", "Poppins-Medium", 26, HexColor(LIME), track=5)
Q.text(76, 262, "Refill.", "Poppins-Bold", 112, HexColor(LIME))
Q.text(76, 376, "Don\u2019t", "Poppins-Bold", 112, HexColor(MIST))
Q.text(76, 490, "landfill.", "Poppins-Bold", 112, HexColor(MIST))

y = Q.para(80, 582, "Ditch single-use plastic bottles for 30 days.", "Poppins-Medium", 36, HexColor(MIST), 440, 48)
Q.para(80, y + 14, "Carry a reusable bottle, find a refill point near you and share it with #RefillNotLandfill.",
       "Poppins", 27, Color(0.949, 0.969, 0.949, alpha=0.92), 440, 40)

Q.rect(80, 902, 440, 86, HexColor(LIME), 43)
Q.text(80 + 42, 958, "TAKE THE PLEDGE", "Poppins-Bold", 29, HexColor(GREEN))
Q.arrow(80 + 350, 945, 52, HexColor(GREEN), 5, 20)
Q.text(80, 1036, "refill-pledge.example", "Poppins-Medium", 26, Color(0.949, 0.969, 0.949, alpha=0.85))
Q.save()

# ---------------------------------------------------------------- exports
subprocess.run(["pdftoppm", "-r", "300", "-png", "-singlefile", pdf1, os.path.join(HERE, "poster1-sunrise-sprint-A4")], check=True)
subprocess.run(["pdftoppm", "-r", "72", "-png", "-singlefile", pdf2, os.path.join(HERE, "poster2-refill-1080x1080")], check=True)

from PIL import Image
_p = os.path.join(HERE, "poster1-sunrise-sprint-A4.png")
_im = Image.open(_p).convert("RGB").crop((0, 0, 2480, 3508))
_im.save(_p, dpi=(300, 300))
Image.open(os.path.join(HERE, "poster2-refill-1080x1080.png")).convert("RGB").save(os.path.join(HERE, "poster2-refill-1080x1080.png"), dpi=(72, 72))

# ---------------------------------------------------------------- contrast report
print("Contrast ratios (WCAG: 4.5 normal text, 3.0 large text):")
checks = [
    ("P1 white on navy", WHITE, NAVY), ("P1 amber on navy", AMBER, NAVY), ("P1 navy on amber (button)", NAVY, AMBER),
    ("P2 lime on green", LIME, GREEN), ("P2 mist on green", MIST, GREEN), ("P2 green on lime (button)", GREEN, LIME),
]
for label, fg, bg in checks:
    print(f"  {label:28s} {contrast(fg, bg):5.1f}:1")
