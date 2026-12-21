"""Infographic: 'Water: Earth's Most Shared Resource'  (800 x 2000 design units)
Colours (4): navy, amber, mist, white. Fonts (2): Cardo (headings) + Fira Sans (body).
Run:  python3 make_infographic.py
Output: water-infographic.pdf, water-infographic-800x2000.png, water-infographic-1600x4000.png
"""
import os, subprocess
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor, Color
from PIL import Image

W, H = 800, 2000
NAVY, AMBER, MIST, WHITE = HexColor("#0E2A47"), HexColor("#F4A340"), HexColor("#E6EDF4"), HexColor("#FFFFFF")


def navy(a):            # navy tint (same colour, lower opacity)
    return Color(0.055, 0.165, 0.278, alpha=a)


def white(a):
    return Color(1, 1, 1, alpha=a)


GF = "/usr/share/fonts/truetype/google-fonts/ofl"
pdfmetrics.registerFont(TTFont("Cardo-Bold", f"{GF}/cardo/Cardo-Bold.ttf"))
pdfmetrics.registerFont(TTFont("Fira", f"{GF}/firasans/FiraSans-Regular.ttf"))
pdfmetrics.registerFont(TTFont("Fira-Medium", f"{GF}/firasans/FiraSans-Medium.ttf"))
pdfmetrics.registerFont(TTFont("Fira-Semi", f"{GF}/firasans/FiraSans-SemiBold.ttf"))

LEFT = 120            # content column starts here
COL_W = 624           # content width (120 .. 744)
GUIDE_X = 70          # vertical guide line + section numbers

here = os.path.dirname(os.path.abspath(__file__))
c = canvas.Canvas(os.path.join(here, "water-infographic.pdf"), pagesize=(W, H))
c.setTitle("Water: Earth's Most Shared Resource")


# ---------- helpers (all y values measured from the TOP of the page) ----------
def Y(y):
    return H - y


def text(x, y, s, font, size, color, anchor="l", spacing=0):
    c.setFont(font, size)
    c.setFillColor(color)
    t = c.beginText()
    t.setFont(font, size)
    t.setCharSpace(spacing)
    w = pdfmetrics.stringWidth(s, font, size) + spacing * len(s)
    if anchor == "c":
        x -= w / 2
    elif anchor == "r":
        x -= w
    t.setTextOrigin(x, Y(y))
    t.setFillColor(color)
    t.textOut(s)
    c.drawText(t)


def wrap(s, font, size, width):
    words, lines, cur = s.split(), [], ""
    for w_ in words:
        test = (cur + " " + w_).strip()
        if pdfmetrics.stringWidth(test, font, size) <= width:
            cur = test
        else:
            lines.append(cur)
            cur = w_
    lines.append(cur)
    return lines


def paragraph(x, y, s, font, size, color, width, leading):
    for line in wrap(s, font, size, width):
        text(x, y, line, font, size, color)
        y += leading
    return y


def rect(x, y, w, h, color, r=0):
    c.setFillColor(color)
    if r:
        c.roundRect(x, Y(y + h), w, h, r, stroke=0, fill=1)
    else:
        c.rect(x, Y(y + h), w, h, stroke=0, fill=1)


def droplet(cx, cy_top, s, color):
    """Teardrop of radius s centred at (cx, cy_top)."""
    cy = Y(cy_top)
    p = c.beginPath()
    p.moveTo(cx, cy + 1.75 * s)
    p.curveTo(cx + 0.35 * s, cy + 1.1 * s, cx + s, cy + 0.65 * s, cx + s, cy)
    p.arcTo(cx - s, cy - s, cx + s, cy + s, 0, -180)
    p.curveTo(cx - s, cy + 0.65 * s, cx - 0.35 * s, cy + 1.1 * s, cx, cy + 1.75 * s)
    p.close()
    c.setFillColor(color)
    c.drawPath(p, stroke=0, fill=1)


def person(x, y, w, color):
    """Simple person icon, box (x, y)-(x+w, y+1.25w)."""
    c.setFillColor(color)
    c.circle(x + w / 2, Y(y + w * 0.24), w * 0.22, stroke=0, fill=1)
    c.roundRect(x + w * 0.1, Y(y + w * 1.25), w * 0.8, w * 0.68, w * 0.3, stroke=0, fill=1)


def section_marker(num, y):
    c.setFillColor(WHITE)
    c.circle(GUIDE_X, Y(y), 24, stroke=0, fill=1)
    c.setFillColor(AMBER)
    c.circle(GUIDE_X, Y(y), 20, stroke=0, fill=1)
    text(GUIDE_X, y + 8, str(num), "Cardo-Bold", 24, NAVY, "c")


def section_title(y, title, sub):
    text(LEFT, y, title, "Cardo-Bold", 28, NAVY)
    text(LEFT, y + 26, sub, "Fira", 15, navy(0.75))


# =============================================================== BACKGROUND BANDS
rect(0, 0, W, H, WHITE)
rect(0, 0, W, 250, NAVY)                      # header
rect(0, 855, W, 335, MIST)                    # section 3 band
rect(0, 1585, W, 190, MIST)                   # section 5 band
rect(0, 1775, W, 225, NAVY)                   # footer

# vertical guide line (drawn before markers so markers sit on top)
c.setStrokeColor(navy(0.25))
c.setLineWidth(2)
c.setDash(2, 6)
c.line(GUIDE_X, Y(290), GUIDE_X, Y(1650))
c.setDash()

# =============================================================== HEADER
droplet(668, 168, 80, white(0.07))
droplet(668, 188, 38, AMBER)
text(LEFT - 64, 62, "THE STATE OF WATER", "Fira-Semi", 14, AMBER, spacing=3)
text(LEFT - 64, 126, "Water: Earth's Most", "Cardo-Bold", 54, WHITE)
text(LEFT - 64, 182, "Shared Resource", "Cardo-Bold", 54, WHITE)
text(LEFT - 64, 222, "Where it is, who uses it, and who still goes without.", "Fira", 18, white(0.85))

# =============================================================== 1. WHERE IS EARTH'S WATER
y0 = 296
section_marker(1, y0)
section_title(y0 + 8, "Only 2.5% of Earth's water is fresh", "…and most of that is locked in ice.")

bx, bh = LEFT, 34
# bar A: all water
text(LEFT, 372, "ALL WATER ON EARTH", "Fira-Semi", 11, navy(0.6), spacing=1.5)
by = 382
x = bx
for pct, col in [(96.5, NAVY), (2.5, AMBER), (1.0, navy(0.35))]:
    w = COL_W * pct / 100
    rect(x, by, w, bh, col)
    x += w
text(LEFT + 12, by + 22, "Oceans 96.5%", "Fira-Medium", 14, WHITE)
amber_mid = LEFT + COL_W * (0.965 + 0.0125)
grey_mid = LEFT + COL_W * (0.99 + 0.005)
c.setStrokeColor(AMBER)
c.setLineWidth(1.5)
c.line(amber_mid, Y(by + bh), amber_mid, Y(by + bh + 12))
text(amber_mid + 6, by + bh + 28, "Fresh water 2.5%", "Fira-Semi", 14, NAVY, "r")
c.setStrokeColor(navy(0.5))
c.setLineWidth(1.2)
c.line(grey_mid, Y(by), grey_mid, Y(by - 10))
text(grey_mid + 4, by - 15, "other saline ~1%", "Fira", 12, navy(0.65), "r")

# bar B: the fresh part
text(LEFT, 482, "OF THAT FRESH WATER", "Fira-Semi", 11, navy(0.6), spacing=1.5)
by2 = 492
x = bx
for pct, col in [(68.7, NAVY), (30.1, navy(0.7)), (1.2, AMBER)]:
    w = COL_W * pct / 100
    rect(x, by2, w, bh, col)
    x += w
text(LEFT + 12, by2 + 22, "Ice & glaciers 68.7%", "Fira-Medium", 14, WHITE)
text(LEFT + COL_W * 0.687 + 12, by2 + 22, "Groundwater 30.1%", "Fira-Medium", 14, WHITE)
sl_mid = LEFT + COL_W * 0.994
c.setStrokeColor(AMBER)
c.setLineWidth(1.5)
c.line(sl_mid, Y(by2 + bh), sl_mid, Y(by2 + bh + 12))
text(sl_mid + 6, by2 + bh + 28, "Rivers, lakes & other surface water: 1.2%", "Fira-Semi", 14, NAVY, "r")

# =============================================================== 2. WHO USES IT
y0 = 612
section_marker(2, y0)
section_title(y0 + 8, "Farms take 71% of what we withdraw", "Share of global freshwater withdrawals by sector, 2022.")

cx, cy_top, R, r_in = 225, 735, 78, 48
cy = Y(cy_top)
start = 90
data = [("Agriculture", 71, AMBER), ("Industry", 15, NAVY), ("Municipal & services", 13, navy(0.4))]
total = sum(v for _, v, _ in data)
for name, v, col in data:
    ext = -360 * v / total
    c.setFillColor(col)
    c.wedge(cx - R, cy - R, cx + R, cy + R, start, ext, stroke=0, fill=1)
    start += ext
c.setFillColor(WHITE)
c.circle(cx, cy, r_in, stroke=0, fill=1)
text(cx, cy_top + 4, "71%", "Cardo-Bold", 34, NAVY, "c")
text(cx, cy_top + 22, "agriculture", "Fira", 12, navy(0.7), "c")

lx, ly = 420, 700
for i, (name, v, col) in enumerate(data):
    yy = ly + i * 46
    rect(lx, yy - 15, 22, 22, col, 4)
    text(lx + 38, yy + 4, f"{v}%", "Cardo-Bold", 26, NAVY)
    text(lx + 100, yy + 3, name, "Fira-Medium", 16, NAVY)
text(lx, ly + 3 * 46 + 2, "Figures are rounded, so they may not sum to 100%.", "Fira", 12, navy(0.6))

# =============================================================== 3. PEOPLE WITHOUT SAFE WATER
y0 = 895
section_marker(3, y0)
section_title(y0 + 8, "1 in 4 people lack safe drinking water", "Safely managed: at home, available when needed, and uncontaminated.")

for i in range(4):
    person(LEFT + i * 88, 965, 64, AMBER if i == 3 else NAVY)
text(480, 1020, "2.1 billion", "Cardo-Bold", 52, NAVY)
paragraph(480, 1048, "people lacked safely managed drinking water in 2024.", "Fira", 15, navy(0.8), 264, 21)

text(LEFT, 1104, "GLOBAL COVERAGE OF SAFELY MANAGED DRINKING WATER", "Fira-Semi", 11, navy(0.6), spacing=1.2)
tx, ty, th = LEFT, 1132, 22
rect(tx, ty, COL_W, th, WHITE, 11)
rect(tx, ty, COL_W * 0.74, th, NAVY, 11)
mx = tx + COL_W * 0.68
c.setStrokeColor(AMBER)
c.setLineWidth(3)
c.line(mx, Y(ty - 6), mx, Y(ty + th + 6))
text(mx - 8, ty - 10, "2015: 68%", "Fira-Semi", 13, NAVY, "r")
text(tx + COL_W * 0.74 + 4, ty + th + 24, "2024: 74%", "Fira-Semi", 13, NAVY, "c")

# =============================================================== 4. FOOD'S HIDDEN WATER
y0 = 1236
section_marker(4, y0)
section_title(y0 + 8, "Your food has a hidden water bill", "Litres of water to produce 1 kg of food (global averages).")

foods = [("Beef", 15400), ("Pork", 6000), ("Chicken", 4300), ("Cereals", 1600), ("Vegetables", 300)]
fy = 1324
scale = 470 / 15400
for i, (name, litres) in enumerate(foods):
    yy = fy + i * 44
    text(LEFT, yy, name, "Fira-Medium", 15, NAVY)
    bw = max(litres * scale, 6)
    rect(LEFT, yy + 7, bw, 18, AMBER if name == "Beef" else NAVY, 3)
    text(LEFT + bw + 10, yy + 21, f"{litres:,} L", "Fira-Semi", 14, NAVY)
text(LEFT, fy + 5 * 44 + 2, "Beef needs roughly 50 times more water per kilogram than vegetables.", "Fira", 13, navy(0.7))

# =============================================================== 5. PER-PERSON SUPPLY
y0 = 1630
section_marker(5, y0)
section_title(y0 + 8, "Each of us has less water to share", "Renewable freshwater resources per person, global, 2022.")
text(LEFT, 1737, "5,326 m³", "Cardo-Bold", 52, NAVY)
c.setFillColor(AMBER)
c.roundRect(470, Y(1744), 150, 52, 26, stroke=0, fill=1)
p = c.beginPath()
p.moveTo(492, Y(1708))
p.lineTo(512, Y(1708))
p.lineTo(502, Y(1728))
p.close()
c.setFillColor(NAVY)
c.drawPath(p, stroke=0, fill=1)
text(524, 1731, "−7%", "Cardo-Bold", 28, NAVY)
text(470 + 150 + 12, 1731, "since 2015", "Fira-Medium", 14, NAVY)

# =============================================================== FOOTER: SOURCES
text(LEFT - 64, 1823, "SOURCES", "Fira-Semi", 11, AMBER, spacing=2.5)
sources = [
    "1  USGS Water Science School, “How much water is there on Earth?” (after Gleick, 1993).",
    "2  FAO AQUASTAT Water Data Snapshot 2025: withdrawals by sector and renewable resources per person, 2022 data.",
    "3  WHO/UNICEF Joint Monitoring Programme, Progress on household drinking water, sanitation and hygiene 2000–2024 (2025).",
    "4  Mekonnen & Hoekstra (2010, 2012), global average water footprints per kg of food, rounded.",
]
sy = 1848
for s in sources:
    sy = paragraph(LEFT - 64, sy, s, "Fira", 10, white(0.85), 700, 14) + 4
text(W - 56, 1966, "Design: Lumen Studio", "Fira-Medium", 10, AMBER, "r")

c.showPage()
c.save()

# ---------- PNG exports ----------
pdf = os.path.join(here, "water-infographic.pdf")
subprocess.run(["pdftoppm", "-r", "144", "-png", "-singlefile", pdf, "/tmp/info_2x"], check=True)   # 2x = 1600x4000
im = Image.open("/tmp/info_2x.png").convert("RGB")
im.save(os.path.join(here, "water-infographic-1600x4000.png"), dpi=(150, 150))
im.resize((800, 2000), Image.LANCZOS).save(os.path.join(here, "water-infographic-800x2000.png"), dpi=(72, 72))
print("sizes:", im.size)
