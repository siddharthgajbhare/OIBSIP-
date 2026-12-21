"""Business card generator: 85 x 55 mm trim, 3 mm bleed, 2 fonts (Cardo + Fira Sans).
Edit the CONFIG block, then run:  python3 make_card.py
Output: business-card-print.pdf (2 pages: front, back) and business-card-preview.png
"""
import subprocess, os
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.lib.colors import Color, HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from PIL import Image, ImageDraw, ImageFilter

# ---------------- CONFIG ----------------
NAME = "Aarav Mehta"
TITLE = "Brand & Visual Designer"
COMPANY = "LUMEN STUDIO"
PHONE = "+91 98765 43210"
EMAIL = "aarav@lumenstudio.design"
WEB = "lumenstudio.design"
SOCIAL1 = ("INSTAGRAM", "@aarav.designs")
SOCIAL2 = ("LINKEDIN", "in/aaravmehta")

NAVY = HexColor("#0E2A47")
AMBER = HexColor("#F4A340")
WHITE = HexColor("#FFFFFF")

TRIM_W, TRIM_H, BLEED = 85 * mm, 55 * mm, 3 * mm
PAGE_W, PAGE_H = TRIM_W + 2 * BLEED, TRIM_H + 2 * BLEED

# Fonts: Cardo for headings, Fira Sans for body (2 families only)
GF = "/usr/share/fonts/truetype/google-fonts/ofl"
pdfmetrics.registerFont(TTFont("Cardo-Bold", f"{GF}/cardo/Cardo-Bold.ttf"))
pdfmetrics.registerFont(TTFont("Fira", f"{GF}/firasans/FiraSans-Regular.ttf"))
pdfmetrics.registerFont(TTFont("Fira-Medium", f"{GF}/firasans/FiraSans-Medium.ttf"))
pdfmetrics.registerFont(TTFont("Fira-Semi", f"{GF}/firasans/FiraSans-SemiBold.ttf"))


def text(c, x, y, s, font, size, color, spacing=0.0):
    """Draw text at (x, y) in mm from the trim corner."""
    t = c.beginText(x * mm, y * mm)
    t.setFont(font, size)
    t.setFillColor(color)
    t.setCharSpace(spacing)
    t.textOut(s)
    c.drawText(t)


def logo_mark(c, x, y, r, sun, base):
    """Logo: a half sun resting on a horizon line. (x, y) = centre of the horizon, mm."""
    p = c.beginPath()
    p.moveTo((x + r) * mm, y * mm)
    p.arcTo((x - r) * mm, (y - r) * mm, (x + r) * mm, (y + r) * mm, 0, 180)
    p.close()
    c.setFillColor(sun)
    c.drawPath(p, stroke=0, fill=1)
    c.setStrokeColor(base)
    c.setLineWidth(0.7)
    c.line((x - r * 1.45) * mm, (y - 0.5) * mm, (x + r * 1.45) * mm, (y - 0.5) * mm)


def front(c):
    c.setFillColor(NAVY)
    c.rect(-BLEED, -BLEED, PAGE_W, PAGE_H, stroke=0, fill=1)

    # soft circle bleeding off the bottom-right corner
    c.setFillColor(Color(1, 1, 1, alpha=0.06))
    c.circle(82 * mm, 4 * mm, 26 * mm, stroke=0, fill=1)
    c.setStrokeColor(AMBER)
    c.setLineWidth(0.6)
    c.circle(82 * mm, 4 * mm, 26 * mm, stroke=1, fill=0)

    # logo + company
    logo_mark(c, 11.5, 46, 3, AMBER, WHITE)
    text(c, 18, 45.2, COMPANY, "Fira-Semi", 7, WHITE, 1.4)

    # name and title
    c.setFillColor(AMBER)
    c.rect(8 * mm, 27.5 * mm, 10 * mm, 0.7 * mm, stroke=0, fill=1)
    text(c, 8, 20.5, NAME, "Cardo-Bold", 21, WHITE)
    text(c, 8, 15.5, TITLE.upper(), "Fira-Medium", 7, AMBER, 1.0)


def back(c):
    c.setFillColor(WHITE)
    c.rect(-BLEED, -BLEED, PAGE_W, PAGE_H, stroke=0, fill=1)

    # amber edge strip (runs into the bleed)
    c.setFillColor(AMBER)
    c.rect(-BLEED, -BLEED, BLEED + 4 * mm, PAGE_H, stroke=0, fill=1)

    # half sun bleeding off the bottom-right (clipped to the page)
    c.saveState()
    clip = c.beginPath()
    clip.rect(-BLEED, -BLEED, PAGE_W, PAGE_H)
    c.clipPath(clip, stroke=0, fill=0)
    c.setFillColor(NAVY)
    c.circle(74 * mm, -2 * mm, 12 * mm, stroke=0, fill=1)
    c.restoreState()

    # brand
    logo_mark(c, 17, 46, 3, AMBER, NAVY)
    text(c, 23.5, 45.2, COMPANY, "Fira-Semi", 7, NAVY, 1.4)

    # contact details
    label_color = Color(0.055, 0.165, 0.278, alpha=0.6)
    rows = [("PHONE", PHONE, 35), ("EMAIL", EMAIL, 29), ("WEB", WEB, 23)]
    for label, value, y in rows:
        text(c, 12, y, label, "Fira-Medium", 6, label_color, 0.9)
        text(c, 30, y, value, "Fira", 8.5, NAVY)

    c.setStrokeColor(Color(0.055, 0.165, 0.278, alpha=0.18))
    c.setLineWidth(0.4)
    c.line(12 * mm, 18.5 * mm, 56 * mm, 18.5 * mm)

    for (label, value), y in ((SOCIAL1, 13.5), (SOCIAL2, 8)):
        text(c, 12, y, label, "Fira-Medium", 6, label_color, 0.9)
        text(c, 30, y, value, "Fira", 8.5, NAVY)


def build_pdf(path):
    c = canvas.Canvas(path, pagesize=(PAGE_W, PAGE_H))
    c.setTitle(f"Business card - {NAME}")
    c.setAuthor(COMPANY.title())
    for draw in (front, back):
        c.saveState()
        c.translate(BLEED, BLEED)          # origin = bottom-left of the trim edge
        draw(c)
        c.restoreState()
        # print boxes: trim = finished card, bleed = page edge
        for setter in ("setTrimBox", "setBleedBox"):
            if hasattr(c, setter):
                getattr(c, setter)((0, 0, PAGE_W, PAGE_H) if setter == "setBleedBox"
                                   else (BLEED, BLEED, BLEED + TRIM_W, BLEED + TRIM_H))
        c.showPage()
    c.save()


def build_preview(pdf, out_png, dpi=600):
    subprocess.run(["pdftoppm", "-r", str(dpi), "-png", pdf, "/tmp/card_page"], check=True)
    bleed_px = round(3 / 25.4 * dpi)
    w_px = round(85 / 25.4 * dpi)
    h_px = round(55 / 25.4 * dpi)
    cards = []
    for n in ("1", "2"):
        path = f"/tmp/card_page-{n}.png"
        im = Image.open(path).convert("RGB")
        cards.append(im.crop((bleed_px, bleed_px, bleed_px + w_px, bleed_px + h_px)))

    cw = 1000
    ch = round(cw * h_px / w_px)
    cards = [c_.resize((cw, ch), Image.LANCZOS) for c_ in cards]

    pad, gap = 120, 90
    W = pad * 2 + cw * 2 + gap
    H = pad * 2 + ch
    sheet = Image.new("RGB", (W, H), "#E6EDF4")
    shadow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(shadow)
    for i in range(2):
        x = pad + i * (cw + gap)
        d.rectangle((x + 8, pad + 26, x + cw + 8, pad + ch + 26), fill=(14, 42, 71, 90))
    shadow = shadow.filter(ImageFilter.GaussianBlur(26))
    sheet.paste(shadow, (0, 0), shadow)
    for i, card in enumerate(cards):
        sheet.paste(card, (pad + i * (cw + gap), pad))
    sheet.save(out_png, dpi=(300, 300))


if __name__ == "__main__":
    here = os.path.dirname(os.path.abspath(__file__))
    pdf = os.path.join(here, "business-card-print.pdf")
    build_pdf(pdf)
    build_preview(pdf, os.path.join(here, "business-card-preview.png"))
    print("done")
