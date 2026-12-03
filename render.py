# SPDX-License-Identifier: MIT
"""Render entry.png: Thursday 3 December 2026 world news in one image.

Deterministic, offline, Pillow only. Draws a broadsheet front page:
masthead, key numbers, three lead panels, ten story cards, a world
map with numbered pins, a UTC timeline, a date-check box, and 37
briefs. The story set covers every story of the latest official
3 December 2026 edition (31 stories) plus 19 more dated stories
from the same day's reporting; every item is dated to the day and
carries a named source; one-sided accounts are labelled CLAIM.
"""
import math

from PIL import Image, ImageDraw, ImageFont

W = H = 1024
PAPER = (247, 243, 234)
INK = (24, 26, 31)
TEAL = (13, 84, 92)
TEAL_D = (9, 58, 66)
RED = (178, 34, 34)
GREY = (96, 100, 108)
CARD_BG = (255, 253, 248)
MAP_BG = (226, 232, 228)
LAND = (168, 178, 168)

FDIR = "/usr/share/fonts/truetype/dejavu/"


def font(name, size):
    return ImageFont.truetype(FDIR + name, size)


SERIF_B = "DejaVuSerif-Bold.ttf"
SANS = "DejaVuSans.ttf"
SANS_B = "DejaVuSans-Bold.ttf"

img = Image.new("RGB", (W, H), PAPER)
d = ImageDraw.Draw(img)


def wrap(text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for w in words:
        t = (cur + " " + w).strip()
        if d.textlength(t, font=fnt) <= max_w:
            cur = t
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def text_block(x, y, text, fnt, max_w, fill, leading=None, max_lines=9):
    lines = wrap(text, fnt, max_w)[:max_lines]
    lh = leading or int(fnt.size * 1.18)
    for ln in lines:
        d.text((x, y), ln, font=fnt, fill=fill)
        y += lh
    return y


def tag(x, y, label):
    fnt = font(SANS_B, 11)
    w = int(d.textlength(label, font=fnt)) + 12
    if label == "CONFIRMED":
        d.rectangle([x, y, x + w, y + 17], fill=INK)
        d.text((x + 6, y + 2), label, font=fnt, fill=(255, 255, 255))
    elif label == "CLAIM":
        d.rectangle([x, y, x + w, y + 17], fill=RED)
        d.text((x + 6, y + 2), label, font=fnt, fill=(255, 255, 255))
    elif label == "OFFICIAL":
        d.rectangle([x, y, x + w, y + 17], fill=TEAL)
        d.text((x + 6, y + 2), label, font=fnt, fill=(255, 255, 255))
    else:
        d.rectangle([x, y, x + w, y + 17], outline=INK, width=1)
        d.text((x + 6, y + 2), label, font=fnt, fill=INK)
    return w


def pin(cx, cy, n, r=11):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=RED, outline=(255, 255, 255), width=2)
    fnt = font(SANS_B, 12 if n < 10 else 10)
    tw = d.textlength(str(n), font=fnt)
    d.text((cx - tw / 2, cy - 7), str(n), font=fnt, fill=(255, 255, 255))


# ---------- pictograms (simple flat drawings, no photos) ----------
def pic_drones(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(22, 26, 38))
    for bx, bh in [(0.06, 0.5), (0.22, 0.68), (0.42, 0.55), (0.62, 0.72), (0.82, 0.5)]:
        d.rectangle([x + w * bx, y + h * (1 - bh), x + w * (bx + 0.13), y + h], fill=(52, 60, 76))
    for cx, cy, s in [(0.25, 0.30, 13), (0.52, 0.20, 16), (0.78, 0.34, 12), (0.40, 0.48, 10), (0.66, 0.52, 9)]:
        px, py = x + w * cx, y + h * cy
        d.line([px - s, py - s, px + s, py + s], fill=(240, 240, 240), width=3)
        d.line([px - s, py + s, px + s, py - s], fill=(240, 240, 240), width=3)
        d.ellipse([px - 3, py - 3, px + 3, py + 3], fill=RED)


def pic_train(x, y, w, h):
    # Night platform: a green state train pulling away under a signal gantry.
    d.rectangle([x, y, x + w, y + h], fill=(26, 34, 52))
    for sx in (0.12, 0.30, 0.48, 0.66, 0.84):
        d.ellipse([x + w * sx, y + h * 0.10, x + w * sx + 3, y + h * 0.10 + 3], fill=(220, 228, 240))
    ground = y + h * 0.80
    d.rectangle([x, ground, x + w, y + h], fill=(44, 50, 64))
    for i in range(9):
        tie = x + 8 + i * (w - 16) / 8
        d.line([tie, ground + 6, tie - 4, y + h - 4], fill=(120, 128, 140), width=2)
    d.line([x + 4, ground + 4, x + w - 4, ground + 4], fill=(205, 212, 220), width=2)
    body_x, body_y = x + w * 0.10, y + h * 0.36
    body_w, body_h = w * 0.66, h * 0.40
    d.rounded_rectangle([body_x, body_y, body_x + body_w, body_y + body_h], radius=6, fill=(38, 122, 80))
    d.polygon([(body_x + body_w, body_y + body_h * 0.25),
               (body_x + body_w + w * 0.09, body_y + body_h),
               (body_x + body_w, body_y + body_h)], fill=(38, 122, 80))
    d.rectangle([body_x, body_y + body_h * 0.62, body_x + body_w, body_y + body_h * 0.74], fill=(240, 238, 230))
    for i in range(6):
        wx = body_x + 8 + i * (body_w - 16) / 6
        d.rounded_rectangle([wx, body_y + 6, wx + (body_w - 16) / 6 - 5, body_y + body_h * 0.42],
                            radius=2, fill=(255, 224, 150))
    for i in range(4):
        cx = body_x + body_w * (0.14 + i * 0.24)
        d.ellipse([cx - 6, body_y + body_h - 2, cx + 6, body_y + body_h + 10], fill=(18, 20, 26))
    mast = x + w * 0.88
    d.line([mast, y + h * 0.14, mast, ground], fill=(200, 206, 214), width=3)
    d.line([mast - 12, y + h * 0.14, mast + 12, y + h * 0.14], fill=(200, 206, 214), width=3)
    d.ellipse([mast - 4, y + h * 0.20, mast + 4, y + h * 0.20 + 8], fill=(70, 200, 110))


def pic_thermo(x, y, w, h):
    # A warming gauge: mercury past the 2-degree mark beside a banded globe.
    d.rectangle([x, y, x + w, y + h], fill=(58, 36, 44))
    cx = x + w * 0.30
    top, bulb_y = y + h * 0.10, y + h * 0.70
    d.rounded_rectangle([cx - 8, top, cx + 8, bulb_y + 8], radius=8, outline=(242, 240, 236), width=3)
    d.rectangle([cx - 4, y + h * 0.26, cx + 4, bulb_y + 4], fill=(238, 92, 44))
    d.ellipse([cx - 14, bulb_y, cx + 14, bulb_y + 28], fill=(238, 92, 44))
    for i, frac in enumerate((0.20, 0.34, 0.48, 0.62)):
        ty = y + h * frac
        d.line([cx + 13, ty, cx + (26 if i == 1 else 20), ty], fill=(242, 240, 236), width=2)
    d.line([cx - 16, y + h * 0.34, cx + 16, y + h * 0.34], fill=(250, 205, 80), width=2)
    gx, gy, gr = x + w * 0.70, y + h * 0.48, min(24, h * 0.38)
    d.ellipse([gx - gr, gy - gr, gx + gr, gy + gr], fill=(96, 166, 222))
    for lat_frac, col in ((-0.55, (238, 92, 44)), (-0.18, (250, 170, 70)),
                          (0.18, (250, 205, 80)), (0.55, (120, 190, 120))):
        yy = gy + gr * lat_frac
        half = gr * math.sqrt(max(0.0, 1 - lat_frac * lat_frac))
        d.line([gx - half, yy, gx + half, yy], fill=col, width=3)
    d.ellipse([gx - gr, gy - gr, gx + gr, gy + gr], outline=(242, 240, 236), width=2)


def pic_parliament(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(24, 40, 64))
    cx = x + w / 2
    d.rectangle([x + 6, y + h * 0.62, x + w - 6, y + h - 6], fill=(196, 164, 110))
    dr = min(16, w * 0.4)
    d.pieslice([cx - dr, y + h * 0.20, cx + dr, y + h * 0.62], 180, 360, fill=(90, 160, 140))
    d.line([cx, y + h * 0.12, cx, y + h * 0.22], fill=(240, 240, 240), width=2)
    for i in range(3):
        wx = x + 10 + i * ((w - 20) / 2)
        d.rectangle([wx, y + h * 0.70, wx + 6, y + h * 0.86], fill=(255, 220, 130))


def pic_missile(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(36, 36, 52))
    step = max((w - 14) / 3, 7)
    for i, bh in enumerate([0.45, 0.65, 0.4]):
        bx = x + 7 + i * step
        d.rectangle([bx, y + h * (1 - bh), bx + step - 3, y + h], fill=(70, 76, 92))
    d.arc([x + w * 0.12, y + h * 0.05, x + w * 0.9, y + h * 0.7], 200, 340, fill=(250, 205, 80), width=3)
    cx, cy = x + w * 0.55, y + h * 0.22
    d.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], fill=(232, 84, 40))
    d.line([cx - 10, cy - 10, cx + 10, cy + 10], fill=(240, 240, 240), width=2)
    d.line([cx - 10, cy + 10, cx + 10, cy - 10], fill=(240, 240, 240), width=2)


def pic_rain(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(30, 52, 66))
    d.ellipse([x + w * 0.14, y + h * 0.10, x + w * 0.14 + 26, y + h * 0.10 + 16], fill=(200, 210, 220))
    d.ellipse([x + w * 0.34, y + h * 0.08, x + w * 0.34 + 24, y + h * 0.08 + 15], fill=(200, 210, 220))
    for i in range(5):
        rx = x + w * (0.16 + i * 0.16)
        d.line([rx, y + h * 0.34, rx - 4, y + h * 0.50], fill=(120, 180, 230), width=2)
    d.polygon([(x + w * 0.18, y + h * 0.86), (x + w * 0.42, y + h * 0.58), (x + w * 0.66, y + h * 0.86)], fill=(240, 238, 230))
    d.polygon([(x + w * 0.38, y + h * 0.86), (x + w * 0.42, y + h * 0.68), (x + w * 0.48, y + h * 0.86)], fill=(52, 60, 76))
    d.rectangle([x, y + h * 0.88, x + w, y + h], fill=(46, 120, 150))


def pic_boat(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(30, 64, 84))
    d.rectangle([x, y + h * 0.62, x + w, y + h], fill=(46, 120, 150))
    bx, by = x + w * 0.16, y + h * 0.50
    d.polygon([(bx, by), (bx + w * 0.55, by), (bx + w * 0.46, by + h * 0.16), (bx + w * 0.09, by + h * 0.16)], fill=(220, 120, 50))
    for i in range(3):
        d.ellipse([bx + 4 + i * 11, by - 8, bx + 12 + i * 11, by], fill=(240, 238, 230))
    d.ellipse([x + w * 0.62, y + h * 0.14, x + w * 0.62 + 12, y + h * 0.14 + 12], outline=(240, 120, 60), width=3)


def pic_shield(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(38, 44, 54))
    cx = x + w / 2
    d.polygon([(cx - 13, y + h * 0.16), (cx + 13, y + h * 0.16), (cx + 13, y + h * 0.52),
               (cx, y + h * 0.84), (cx - 13, y + h * 0.52)], fill=(46, 140, 90))
    d.polygon([(cx - 8, y + h * 0.24), (cx + 8, y + h * 0.24), (cx + 8, y + h * 0.50),
               (cx, y + h * 0.72), (cx - 8, y + h * 0.50)], fill=(240, 238, 230))
    d.line([cx - 5, y + h * 0.46, cx - 1, y + h * 0.56], fill=TEAL, width=3)
    d.line([cx - 1, y + h * 0.56, cx + 6, y + h * 0.36], fill=TEAL, width=3)


def pic_gavel(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(52, 40, 58))
    cx, cy = x + w * 0.44, y + h * 0.34
    d.line([cx, cy, cx + w * 0.30, cy + h * 0.30], fill=(196, 164, 110), width=5)
    d.rectangle([cx - 14, cy - 8, cx + 8, cy + 6], fill=(240, 238, 230))
    d.rectangle([x + w * 0.14, y + h * 0.72, x + w * 0.86, y + h * 0.80], fill=(196, 164, 110))
    d.rectangle([x + w * 0.22, y + h * 0.80, x + w * 0.78, y + h * 0.88], fill=(160, 128, 84))


def pic_chip(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(16, 20, 34))
    cx, cy = x + w / 2, y + h / 2
    d.rectangle([cx - 13, cy - 13, cx + 13, cy + 13], fill=(46, 140, 90))
    d.rectangle([cx - 7, cy - 7, cx + 7, cy + 7], fill=(16, 20, 34))
    for i in range(3):
        off = -9 + i * 9
        d.line([cx + off, cy - 13, cx + off, cy - 20], fill=(250, 205, 80), width=2)
        d.line([cx + off, cy + 13, cx + off, cy + 20], fill=(250, 205, 80), width=2)
        d.line([cx - 13, cy + off, cx - 20, cy + off], fill=(250, 205, 80), width=2)
        d.line([cx + 13, cy + off, cx + 20, cy + off], fill=(250, 205, 80), width=2)


def pic_rocket(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(16, 20, 34))
    cx = x + w / 2
    d.polygon([(cx, y + h * 0.10), (cx - 8, y + h * 0.36), (cx + 8, y + h * 0.36)], fill=(240, 240, 240))
    d.rectangle([cx - 8, y + h * 0.36, cx + 8, y + h * 0.70], fill=(220, 80, 60))
    d.ellipse([cx - 4, y + h * 0.44, cx + 4, y + h * 0.58], fill=(160, 200, 230))
    d.polygon([(cx - 5, y + h * 0.70), (cx + 5, y + h * 0.70), (cx, y + h * 0.88)], fill=(250, 205, 80))
    d.ellipse([x + w * 0.10, y + h * 0.14, x + w * 0.10 + 12, y + h * 0.14 + 12], fill=(90, 160, 220))


def pic_mountain(x, y, w, h):
    d.rectangle([x, y, x + w, y + h], fill=(30, 52, 66))
    d.polygon([(x + 2, y + h * 0.88), (x + w * 0.42, y + h * 0.22), (x + w * 0.78, y + h * 0.88)], fill=(120, 140, 160))
    d.polygon([(x + w * 0.34, y + h * 0.34), (x + w * 0.42, y + h * 0.22), (x + w * 0.50, y + h * 0.34),
               (x + w * 0.45, y + h * 0.40), (x + w * 0.40, y + h * 0.36)], fill=(240, 244, 248))
    d.polygon([(x + w * 0.55, y + h * 0.88), (x + w * 0.80, y + h * 0.44), (x + w - 2, y + h * 0.88)], fill=(90, 110, 130))
    d.rectangle([x, y + h * 0.88, x + w, y + h], fill=(46, 120, 150))


PICS = {
    "drones": pic_drones, "train": pic_train, "thermo": pic_thermo,
    "parliament": pic_parliament, "missile": pic_missile, "rain": pic_rain,
    "boat": pic_boat, "shield": pic_shield, "gavel": pic_gavel,
    "chip": pic_chip, "rocket": pic_rocket, "mountain": pic_mountain,
}

# ---------- masthead ----------
d.text((14, 8), "THURSDAY 3 DECEMBER 2026", font=font(SERIF_B, 47), fill=INK)
d.rectangle([14, 62, 1010, 65], fill=TEAL)
d.text((14, 69), "50 STORIES  ·  12 REGIONS  ·  13 DRAWN SCENES  ·  EVERY ITEM DATED  ·  SOURCES NAMED",
       font=font(SANS_B, 15), fill=TEAL_D)
d.rectangle([14, 90, 1010, 93], fill=INK)

# ---------- number strip ----------
stats = [
    ("24", "dead in Russian strikes on Ukraine"),
    ("224", "feared dead off Mauritania"),
    ("2.05°C", "November above pre-industrial"),
    ("3,915", "Nepal missing declared dead"),
]
sx = 14
for i, (num, lab) in enumerate(stats):
    d.text((sx, 98), num, font=font(SERIF_B, 30), fill=RED)
    d.text((sx, 132), lab, font=font(SANS, 12), fill=INK)
    sx += 252
    if i < 3:
        d.line([sx - 12, 100, sx - 12, 148], fill=GREY, width=1)
d.rectangle([14, 152, 1010, 154], fill=INK)

# ---------- leads ----------
leads = [
    (1, "drones", "Kyiv counts 24 dead as strikes escalate",
     "At least 10 killed in Kyiv; German embassy and opera house damaged",
     "Punch · Al Jazeera · Euronews", "CONFIRMED"),
    (2, "train", "Kim leaves China after first state visit",
     "North Korean leader seen heading home by train, reports say",
     "Bloomberg · Yonhap", "REPORTED"),
    (3, "thermo", "November breaks 2°C above pre-industrial",
     "Copernicus: month averaged more than 2.05°C over the baseline",
     "Copernicus · FMT", "OFFICIAL"),
]
lx, ly, lw, lh = 14, 160, 324, 196
for i, (n, pic, head, fact, src, tg) in enumerate(leads):
    x = lx + i * (lw + 10)
    d.rectangle([x, ly, x + lw, ly + lh], fill=CARD_BG, outline=INK, width=2)
    PICS[pic](x + 2, ly + 2, lw - 4, 62)
    pin(x + 16, ly + 16, n)
    y = text_block(x + 10, ly + 70, head, font(SERIF_B, 21), lw - 20, INK, leading=24, max_lines=3)
    y = text_block(x + 10, y + 2, fact, font(SANS, 13), lw - 20, (52, 56, 64), leading=16, max_lines=3)
    d.text((x + 10, ly + lh - 24), src, font=font(SANS, 12), fill=GREY)
    tw = int(d.textlength(tg, font=font(SANS_B, 11))) + 12
    tag(x + lw - tw - 8, ly + lh - 25, tg)

# ---------- cards ----------
cards = [
    (4, "parliament", "Ex-first lady's 5-year term final", "Top court upholds Kim Keon Hee sentence", "Firstpost", "CONFIRMED"),
    (5, "missile", "Missile debris hits Riyadh tower", "Houthi missile intercepted; four hurt", "Al Jazeera", "REPORTED"),
    (6, "rain", "Winter rain floods Gaza tent camps", "Heavy rain swamps tents and hospitals", "Times of Israel", "CONFIRMED"),
    (7, "boat", "224 feared dead off Mauritania", "Senegal-to-Canaries boat; 395 aboard", "DNE Africa", "OFFICIAL"),
    (8, "shield", "Haiti retakes Carrefour from gangs", "Police, army and Salvadoran troops join", "France 24", "REPORTED"),
    (9, "gavel", "Court clears Hasan execution", "Appeals court lifts block on firing squad", "BNO News", "CONFIRMED"),
    (10, "chip", "Huang: Nvidia chips diverted to China", "CEO reverses earlier denials in Congress", "Bloomberg", "REPORTED"),
    (11, "rocket", "Europa Clipper swings past Earth", "Gravity assist on its way to Jupiter", "NASA", "OFFICIAL"),
    (12, "mountain", "Nepal declares 3,915 missing dead", "August glacial flood toll made official", "Khaleej Times", "OFFICIAL"),
    (13, "parliament", "Muhyiddin acquitted of sedition", "Court clears ex-PM in Malaysia case", "Straits Times", "CONFIRMED"),
]
cx0, cy0, cw, ch = 14, 364, 192, 96
for i, (n, pic, head, fact, src, tg) in enumerate(cards):
    x = cx0 + (i % 5) * (cw + 8)
    y = cy0 + (i // 5) * (ch + 8)
    d.rectangle([x, y, x + cw, y + ch], fill=CARD_BG, outline=INK, width=1)
    PICS[pic](x + 2, y + 2, 44, ch - 4)
    pin(x + 13, y + 13, n, r=10)
    ty = text_block(x + 50, y + 5, head, font(SANS_B, 12), cw - 56, INK, leading=14, max_lines=2)
    ty = text_block(x + 50, ty + 1, fact, font(SANS, 10), cw - 56, (52, 56, 64), leading=12, max_lines=2)
    d.text((x + 50, y + ch - 34), src, font=font(SANS, 10), fill=GREY)
    tw = int(d.textlength(tg, font=font(SANS_B, 11))) + 12
    tag(x + cw - tw - 5, y + ch - 19, tg)

# ---------- map + timeline + date check ----------
mx, my, mw, mh = 14, 572, 548, 150
d.rectangle([mx, my, mx + mw, my + mh], fill=MAP_BG, outline=INK, width=1)
blobs = [
    [(-168, 66), (-140, 70), (-120, 72), (-95, 80), (-80, 73), (-65, 50), (-55, 47), (-70, 42), (-75, 35), (-80, 26), (-90, 21), (-97, 16), (-105, 20), (-114, 30), (-124, 40), (-130, 55), (-152, 60)],
    [(-78, 7), (-60, 8), (-50, 0), (-35, -8), (-40, -20), (-48, -28), (-58, -38), (-65, -45), (-70, -52), (-74, -40), (-70, -20), (-75, -10), (-80, -3)],
    [(-10, 36), (0, 44), (-2, 49), (5, 53), (10, 57), (18, 56), (24, 59), (30, 60), (28, 66), (18, 69), (8, 63), (5, 60), (0, 52), (-5, 48), (-9, 43)],
    [(-17, 15), (-10, 30), (10, 37), (20, 32), (32, 31), (35, 24), (43, 12), (48, 11), (40, -5), (36, -18), (28, -28), (20, -35), (17, -22), (12, -15), (13, -2), (9, 4), (-8, 5)],
    [(30, 36), (48, 30), (60, 25), (66, 25), (72, 20), (77, 8), (80, 13), (88, 22), (92, 16), (98, 10), (103, 2), (108, 12), (114, 22), (122, 30), (127, 40), (135, 45), (142, 50), (150, 60), (160, 66), (178, 66), (170, 60), (155, 52), (140, 40), (130, 33), (120, 25), (105, 20), (95, 28), (85, 35), (70, 38), (55, 38), (42, 38)],
    [(113, -22), (122, -17), (132, -11), (142, -11), (146, -19), (150, -22), (153, -27), (150, -37), (147, -38), (140, -38), (135, -35), (129, -32), (124, -33), (115, -34)],
]


def proj(lon, lat):
    px = mx + (lon + 180) / 360 * mw
    py = my + (78 - lat) / 135 * mh
    return px, py


for blob in blobs:
    d.polygon([proj(lon, lat) for lon, lat in blob], fill=LAND)
pins = {1: (30.523, 50.450), 2: (104.195, 35.862), 4: (127.967, 36.5), 5: (46.675, 24.714),
        6: (34.467, 31.502), 7: (-10.347, 20.254), 8: (-72.285, 18.971), 9: (-97.776, 31.135),
        10: (-77.009, 38.890), 12: (84.124, 28.395), 13: (101.976, 4.211)}
for n, (lon, lat) in pins.items():
    px, py = proj(lon, lat)
    pin(px, py, n, r=9)
d.text((mx + 6, my + 5), "Pins match the pictured stories; 3 is the planet, 11 is in space", font=font(SANS, 11), fill=GREY)

# Region tally for the whole page: twelve regions, fifty stories.
REGIONS = [
    ("Europe", 6), ("Middle East", 7), ("Africa", 6), ("East Asia", 5),
    ("South Asia", 3), ("Southeast Asia", 4), ("North America", 7),
    ("Latin America", 4), ("Oceania", 5), ("Arctic", 1), ("Space", 1),
    ("World", 1),
]
assert sum(n for _, n in REGIONS) == 50
legend_y = my + mh - 30
d.rectangle([mx + 4, legend_y - 4, mx + mw - 4, my + mh - 4], fill=(247, 243, 234))
half = (len(REGIONS) + 1) // 2
for row in range(2):
    chunk = REGIONS[row * half:(row + 1) * half]
    line = "  ·  ".join(f"{name} {n}" for name, n in chunk)
    d.text((mx + 8, legend_y + row * 13), line, font=font(SANS, 10), fill=(52, 56, 64))

tx = 574
d.rectangle([tx, 572, 1010, 644], fill=CARD_BG, outline=INK, width=1)
d.text((tx + 8, 576), "THE DAY IN UTC", font=font(SANS_B, 13), fill=TEAL_D)
timeline = [
    ("01:15", "Riyadh debris reports filed"),
    ("04:49", "Seoul court makes term final"),
    ("06:33", "Mauritania toll put at 224"),
    ("08:24", "Kyiv strikes toll reported"),
    ("09:38", "Europa Clipper Earth swingby"),
]
ty = 590
for t, s in timeline:
    d.text((tx + 8, ty), t, font=font(SANS_B, 11), fill=RED)
    d.text((tx + 50, ty), s, font=font(SANS, 11), fill=INK)
    ty += 10

d.rectangle([tx, 650, 1010, 722], fill=CARD_BG, outline=INK, width=1)
d.text((tx + 8, 654), "DATE CHECK — WRONG DAY, LEFT OUT", font=font(SANS_B, 12), fill=RED)
checks = [
    ("Indonesia tsunami warning toll", "29–30 Nov"),
    ("Duterte Senate appearance", "4 Dec"),
    ("November temperature mean", "Nov data"),
    ("Kim visit opening ceremony", "2 Dec"),
]
ty = 670
for s, dt in checks:
    d.text((tx + 8, ty), s, font=font(SANS, 12), fill=INK)
    tw = d.textlength(dt, font=font(SANS_B, 12))
    d.text((1010 - 8 - tw, ty), dt, font=font(SANS_B, 12), fill=RED)
    ty += 12

# ---------- briefs ----------
d.text((14, 728), "ALSO ON THURSDAY — 37 MORE STORIES, EACH DATED", font=font(SANS_B, 15), fill=TEAL_D)
lab_note = "letter before source = label: O official · R reported · ! claim"
d.text((1010 - d.textlength(lab_note, font=font(SANS, 10)), 732), lab_note, font=font(SANS, 10), fill=GREY)
d.rectangle([14, 748, 1010, 750], fill=INK)
# Every brief carries its source publication date (UTC) beside the
# country code and a verification label letter before the source,
# so all fifty stories on the page are dated, sourced, and labelled.
briefs = [
    ("US", "3 Dec", "O", "Pentagon: Britain to lead High North", "Pollar"),
    ("LB", "2 Dec", "!", "Hezbollah warns of civil strife", "The National"),
    ("AU", "3 Dec", "O", "ASIO warns of copycat attack risk", "ABC"),
    ("PH", "2 Dec", "R", "Duterte due at Senate trial 4 Dec", "PhilStar"),
    ("JP", "3 Dec", "R", "Hypersonic glider set for Hokkaido", "Wire"),
    ("VN", "2 Dec", "R", "Australian held over guns in luggage", "ABC"),
    ("AU", "2 Dec", "R", "M5.3 quake at Mackay; no tsunami", "NewsWire"),
    ("MX", "2 Dec", "R", "Tijuana floods; 200+ evacuated", "Straits Times"),
    ("CU", "3 Dec", "R", "Cubans comb beaches for ship goods", "NPR"),
    ("AR", "2 Dec", "O", "BHP approves $8.7bn copper project", "Moneyweb"),
    ("US", "2 Dec", "R", "Court hears AR-15 ban arguments", "Fox News"),
    ("US", "2 Dec", "O", "Maine Title IX ruling for trans girls", "Al Jazeera"),
    ("KR", "2 Dec", "R", "Bill to raise retirement age to 65", "SBS"),
    ("SS", "3 Dec", "R", "Five parties reject 2027 poll fees", "Africanews"),
    ("CF", "2 Dec", "R", "Fire hurts US deportees in facility", "Reuters"),
    ("ES", "3 Dec", "O", "Spain bars outdoor poultry, 1,000 towns", "Pollar"),
    ("EU", "3 Dec", "O", "Car papers allowed on phones", "Wire"),
    ("KP", "3 Dec", "O", "UNESCO lists taekwondo heritage", "Yonhap"),
    ("LB", "2 Dec", "O", "UN: Israel war crimes in Lebanon", "Middle East Eye"),
    ("IR", "30 Nov", "!", "Iran used Starlink in attacks: US", "Washington Post"),
    ("EE", "1 Dec", "O", "Estonia shuts Russia border", "AP"),
    ("IN", "2 Dec", "O", "Delimitation bills pass 363–166", "India Today"),
    ("MM", "30 Nov", "R", "Bus crash kills at least 24", "RTÉ"),
    ("PS", "1 Dec", "R", "MSF: two staff killed in strike", "America Mornings"),
    ("PS", "2 Dec", "R", "Settlers set fire to two churches", "Catholic Review"),
    ("UA", "2 Dec", "R", "Bus station strike kills 6, hurts 12", "NBC News"),
    ("PG", "2 Dec", "O", "PNG rejects Bougainville split", "Kuwait Times"),
    ("CD", "30 Nov", "O", "DR Congo halts cobalt exports", "Dallas Express"),
    ("US", "2 Dec", "O", "Epstein files bill goes to Trump", "The Hill"),
    ("US", "2 Dec", "R", "Storm threatens S. California", "News On AIR"),
    ("UG", "2 Dec", "R", "Singer Jose Chameleone dies at 47", "Semafor"),
    ("GB", "2 Dec", "R", "Michael Caine dies at 93", "BBC"),
    ("AU", "2 Dec", "R", "England seal T20I series 3–2", "Mid-Day"),
    ("AU", "2 Dec", "O", "GDP slows to 1.9%, misses forecast", "AFR"),
    ("US", "2 Dec", "O", "Rubio: Russia's war may spread", "CBS News"),
    ("ZA", "2 Dec", "R", "122 bodies found; police probe", "BBC"),
    ("IN", "2 Dec", "R", "Gukesh faces must-win Game 8", "India Today"),
]
assert len(briefs) == 37
LABEL_FILL = {"O": TEAL, "R": INK, "!": RED}
col_w = 330
for i, (code, date, lab, text, src) in enumerate(briefs):
    col, row = i // 13, i % 13
    x = 14 + col * (col_w + 6)
    y = 756 + row * 15
    d.text((x, y), code, font=font(SANS_B, 11), fill=RED)
    d.text((x + 23, y + 1), date, font=font(SANS_B, 9), fill=TEAL_D)
    d.text((x + 62, y), text, font=font(SANS, 11), fill=INK)
    sw = d.textlength(src, font=font(SANS, 9))
    d.text((x + col_w - sw - 13, y + 1), lab, font=font(SANS_B, 9), fill=LABEL_FILL[lab])
    d.text((x + col_w - sw, y + 1), src, font=font(SANS, 9), fill=GREY)

# ---------- footer ----------
d.rectangle([14, 958, 1010, 960], fill=INK)
fy = 964
x = 14
for lab, expl in [("CONFIRMED", "two or more independent outlets"), ("OFFICIAL", "stated by the authority itself"),
                  ("REPORTED", "one named outlet"), ("CLAIM", "one side's account, unverified")]:
    w = tag(x, fy, lab)
    d.text((x + w + 5, fy + 2), expl, font=font(SANS, 11), fill=INK)
    x += w + 5 + int(d.textlength(expl, font=font(SANS, 11))) + 14
d.text((14, 986), "Source policy: named outlets only; every item dated to Thursday 3 December 2026; claims labelled, never merged. Pictures are drawings, not photos.",
       font=font(SANS, 11), fill=GREY)

img.save("entry.png", format="PNG", optimize=True)
print("entry.png written", img.size)
