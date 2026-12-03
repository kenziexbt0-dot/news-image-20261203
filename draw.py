# Thursday 3 December 2026: the world in one day.
# Renders entry.png (1024x1024) from stories.json with Pillow.
# Deterministic: fixed fonts, no randomness, no clock, no network.
# Run: python3 draw.py  (writes entry.png next to this file)

import json
import math
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1024, 1024

PAPER = (248, 245, 238)
INK = (20, 20, 20)
MUTED = (96, 90, 78)
RULE = (176, 168, 150)
CARD_BG = (255, 255, 255)
CARD_EDGE = (214, 207, 188)
LAND = (216, 208, 188)
LAND_EDGE = (148, 138, 116)
OCEAN = (238, 234, 222)

CLAIM_COLOR = {
    "CONFIRMED": (22, 125, 60),
    "OFFICIAL": (37, 99, 235),
    "REPORTED": (217, 119, 6),
    "CLAIM": (220, 38, 38),
}

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)      # noqa: E731
SERIF = lambda s: font("DejaVuSerif.ttf", s)             # noqa: E731
SANS = lambda s: font("DejaVuSans.ttf", s)               # noqa: E731
SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)        # noqa: E731

WARNINGS = []


def wrap(text, fnt, max_w):
    """Greedy word wrap; returns list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if fnt.getlength(trial) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_block(d, x, y, text, fnt, max_w, max_lines, fill=INK, line_h=None):
    """Draw wrapped text; record a warning if it needs more than max_lines."""
    if line_h is None:
        line_h = fnt.size + 2
    lines = wrap(text, fnt, max_w)
    if len(lines) > max_lines:
        WARNINGS.append("overflow: %r needs %d lines, have %d"
                        % (text[:48], len(lines), max_lines))
        lines = lines[:max_lines]
    for i, ln in enumerate(lines):
        d.text((x, y + i * line_h), ln, font=fnt, fill=fill)
    return y + len(lines) * line_h


def text_w(d, text, fnt):
    return fnt.getlength(text)


def hline(d, x0, x1, y, fill=RULE, width=1):
    d.line([(x0, y), (x1, y)], fill=fill, width=width)


# ---------------------------------------------------------------- icons
# Each icon is drawn with code inside a square box (x, y, s).
# Colours: ink on a light tint of the story's region colour.

def _tint(rgb, f=0.16):
    return tuple(int(255 + (c - 255) * f) for c in rgb)


def icon_burst(d, x, y, s, col):
    cx, cy, r = x + s / 2, y + s / 2, s * 0.42
    pts = []
    for i in range(16):
        ang = math.pi * i / 8
        rr = r if i % 2 == 0 else r * 0.45
        pts.append((cx + rr * math.cos(ang), cy + rr * math.sin(ang)))
    d.polygon(pts, fill=col)
    d.ellipse([cx - r * 0.28, cy - r * 0.28, cx + r * 0.28, cy + r * 0.28],
              fill=PAPER)
    for dx, dy in ((-1, -1), (1, 1), (-1, 1), (1, -1)):
        d.ellipse([cx + dx * r * 0.62 - 2, cy + dy * r * 0.62 - 2,
                   cx + dx * r * 0.62 + 2, cy + dy * r * 0.62 + 2], fill=col)


def icon_chip(d, x, y, s, col):
    m = s * 0.16
    d.rounded_rectangle([x + m, y + m, x + s - m, y + s - m], radius=4,
                        outline=col, width=3)
    d.rectangle([x + s * 0.36, y + s * 0.36, x + s * 0.64, y + s * 0.64],
                outline=col, width=2)
    for i in range(3):
        t = m + s * 0.28 * i + s * 0.1
        d.line([(x + t, y + 2), (x + t, y + m)], fill=col, width=2)
        d.line([(x + t, y + s - m), (x + t, y + s - 2)], fill=col, width=2)
        d.line([(x + 2, y + t), (x + m, y + t)], fill=col, width=2)
        d.line([(x + s - m, y + t), (x + s - 2, y + t)], fill=col, width=2)


def icon_mountain(d, x, y, s, col):
    d.polygon([(x + 4, y + s - 8), (x + s * 0.42, y + s * 0.2),
               (x + s * 0.62, y + s * 0.55), (x + s - 4, y + s - 8)],
              fill=col)
    d.polygon([(x + s * 0.42, y + s * 0.2), (x + s * 0.5, y + s * 0.32),
               (x + s * 0.38, y + s * 0.36)], fill=PAPER)
    for k in range(3):
        yy = y + s - 8 + k * 4
        d.arc([x + 4, yy - 6, x + s - 4, yy + 6], 0, 180, fill=col, width=2)


def icon_boat(d, x, y, s, col):
    d.polygon([(x + s * 0.14, y + s * 0.62), (x + s * 0.86, y + s * 0.62),
               (x + s * 0.72, y + s * 0.8), (x + s * 0.28, y + s * 0.8)],
              fill=col)
    d.polygon([(x + s * 0.5, y + s * 0.12), (x + s * 0.5, y + s * 0.58),
               (x + s * 0.78, y + s * 0.58)], fill=col)
    d.line([(x + s * 0.5, y + s * 0.12), (x + s * 0.5, y + s * 0.62)],
           fill=col, width=2)
    for k in range(2):
        yy = y + s * 0.88 + k * 4
        d.arc([x + 6, yy - 5, x + s - 6, yy + 5], 0, 180, fill=col, width=2)


def icon_missile(d, x, y, s, col):
    d.line([(x + s * 0.2, y + s * 0.8), (x + s * 0.8, y + s * 0.2)],
           fill=col, width=5)
    d.polygon([(x + s * 0.72, y + s * 0.12), (x + s * 0.88, y + s * 0.28),
               (x + s * 0.68, y + s * 0.32)], fill=col)
    d.polygon([(x + s * 0.14, y + s * 0.86), (x + s * 0.3, y + s * 0.66),
               (x + s * 0.36, y + s * 0.82)], fill=(220, 120, 40))
    for k in range(3):
        d.line([(x + s * 0.2 + k * 6, y + s * 0.42 + k * 6),
                (x + s * 0.34 + k * 6, y + s * 0.56 + k * 6)],
               fill=MUTED, width=2)


def icon_building(d, x, y, s, col):
    d.rectangle([x + s * 0.18, y + s * 0.3, x + s * 0.48, y + s * 0.86],
                outline=col, width=2)
    d.rectangle([x + s * 0.54, y + s * 0.14, x + s * 0.84, y + s * 0.86],
                outline=col, width=2)
    for bx in (0.18, 0.54):
        for r in range(3):
            for c in range(2):
                wx = x + s * (bx + 0.04 + c * 0.13)
                wy = y + s * (0.4 + r * 0.14) if bx < 0.5 else y + s * (0.24 + r * 0.14)
                d.rectangle([wx, wy, wx + s * 0.06, wy + s * 0.06], fill=col)
    d.line([(x + s * 0.7, y + s * 0.9), (x + s * 0.7, y + s * 0.98)],
           fill=(220, 38, 38), width=3)
    d.polygon([(x + s * 0.62, y + s * 0.9), (x + s * 0.78, y + s * 0.9),
               (x + s * 0.7, y + s * 0.99)], fill=(220, 38, 38))


def icon_shield(d, x, y, s, col):
    cx = x + s / 2
    d.polygon([(cx - s * 0.34, y + s * 0.12), (cx + s * 0.34, y + s * 0.12),
               (cx + s * 0.34, y + s * 0.5), (cx, y + s * 0.88),
               (cx - s * 0.34, y + s * 0.5)], outline=col, width=3)
    d.line([(cx, y + s * 0.28), (cx, y + s * 0.58)], fill=col, width=3)
    d.ellipse([cx - 2.5, y + s * 0.64, cx + 2.5, y + s * 0.64 + 5], fill=col)


def icon_spark(d, x, y, s, col):
    cx, cy = x + s / 2, y + s / 2
    r = s * 0.36
    d.polygon([(cx, cy - r), (cx + r * 0.22, cy - r * 0.22), (cx + r, cy),
               (cx + r * 0.22, cy + r * 0.22), (cx, cy + r),
               (cx - r * 0.22, cy + r * 0.22), (cx - r, cy),
               (cx - r * 0.22, cy - r * 0.22)], fill=col)
    for dx, dy, rr in ((0.3, -0.3, 0.1), (-0.32, 0.28, 0.08), (0.34, 0.3, 0.07)):
        sx, sy = x + s * (0.5 + dx), y + s * (0.5 + dy)
        d.polygon([(sx, sy - s * rr), (sx + s * rr * 0.25, sy - s * rr * 0.25),
                   (sx + s * rr, sy), (sx + s * rr * 0.25, sy + s * rr * 0.25),
                   (sx, sy + s * rr), (sx - s * rr * 0.25, sy + s * rr * 0.25),
                   (sx - s * rr, sy), (sx - s * rr * 0.25, sy - s * rr * 0.25)],
                  fill=col)


def icon_chart(d, x, y, s, col):
    d.line([(x + 6, y + s - 8), (x + 6, y + 8)], fill=col, width=2)
    d.line([(x + 6, y + s - 8), (x + s - 6, y + s - 8)], fill=col, width=2)
    pts = [(x + 10, y + s * 0.3), (x + s * 0.35, y + s * 0.42),
           (x + s * 0.55, y + s * 0.36), (x + s * 0.8, y + s * 0.72)]
    d.line(pts, fill=(220, 38, 38), width=3, joint="curve")
    d.polygon([(x + s * 0.8, y + s * 0.72), (x + s * 0.68, y + s * 0.66),
               (x + s * 0.8, y + s * 0.58)], fill=(220, 38, 38))


def icon_scales(d, x, y, s, col):
    cx = x + s / 2
    d.line([(cx, y + s * 0.14), (cx, y + s * 0.78)], fill=col, width=3)
    d.line([(x + s * 0.14, y + s * 0.3), (x + s * 0.86, y + s * 0.3)],
           fill=col, width=3)
    for px in (0.2, 0.8):
        px = x + s * px
        d.line([(px, y + s * 0.3), (px, y + s * 0.58)], fill=col, width=2)
        d.arc([px - s * 0.13, y + s * 0.5, px + s * 0.13, y + s * 0.76],
              0, 180, fill=col, width=2)
    d.line([(x + s * 0.32, y + s * 0.82), (x + s * 0.68, y + s * 0.82)],
           fill=col, width=3)


def icon_document(d, x, y, s, col):
    d.polygon([(x + s * 0.2, y + s * 0.1), (x + s * 0.68, y + s * 0.1),
               (x + s * 0.82, y + s * 0.24), (x + s * 0.82, y + s * 0.9),
               (x + s * 0.2, y + s * 0.9)], outline=col, width=2)
    d.line([(x + s * 0.68, y + s * 0.1), (x + s * 0.68, y + s * 0.24),
            (x + s * 0.82, y + s * 0.24)], fill=col, width=2)
    for k in range(3):
        yy = y + s * (0.38 + k * 0.14)
        d.line([(x + s * 0.3, yy), (x + s * 0.72, yy)], fill=col, width=2)
    d.ellipse([x + s * 0.58, y + s * 0.68, x + s * 0.76, y + s * 0.86],
              outline=(220, 38, 38), width=2)


def icon_globe(d, x, y, s, col):
    cx, cy, r = x + s / 2, y + s / 2, s * 0.38
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=col, width=2)
    d.ellipse([cx - r * 0.45, cy - r, cx + r * 0.45, cy + r],
              outline=col, width=2)
    d.line([(cx - r, cy), (cx + r, cy)], fill=col, width=2)
    d.arc([cx - r, cy - r * 0.5, cx + r, cy + r * 0.5], 0, 180, fill=col,
          width=2)
    for dx, dy, rr in ((-0.4, -0.35, 0.12), (0.35, 0.1, 0.14), (-0.1, 0.45, 0.1)):
        d.ellipse([cx + dx * r - rr * r, cy + dy * r - rr * r,
                   cx + dx * r + rr * r, cy + dy * r + rr * r], fill=col)


def icon_flags(d, x, y, s, col):
    for fx, fcol in ((0.3, col), (0.66, (220, 38, 38))):
        px = x + s * fx
        d.line([(px, y + s * 0.14), (px, y + s * 0.88)], fill=INK, width=2)
        d.polygon([(px, y + s * 0.14), (px + s * 0.26, y + s * 0.2),
                   (px, y + s * 0.3)], fill=fcol)
    d.line([(x + s * 0.14, y + s * 0.88), (x + s * 0.86, y + s * 0.88)],
           fill=INK, width=2)


ICONS = {
    "burst": icon_burst, "chip": icon_chip, "mountain": icon_mountain,
    "boat": icon_boat, "missile": icon_missile, "building": icon_building,
    "shield": icon_shield, "spark": icon_spark, "chart": icon_chart,
    "scales": icon_scales, "document": icon_document, "globe": icon_globe,
    "flags": icon_flags,
}


def draw_icon(d, kind, x, y, s, region_rgb):
    d.rounded_rectangle([x, y, x + s, y + s], radius=5,
                        fill=_tint(region_rgb, 0.12))
    ICONS[kind](d, x + 2, y + 2, s - 4, region_rgb)


# ---------------------------------------------------------------- map
# Very rough continent outlines in (lon, lat); projected equirectangular.

CONTINENTS = [
    [(-168, 66), (-140, 70), (-125, 72), (-110, 73), (-95, 80), (-85, 70),
     (-75, 73), (-60, 60), (-55, 47), (-65, 45), (-75, 35), (-80, 25),
     (-90, 20), (-97, 16), (-105, 20), (-115, 30), (-125, 40), (-125, 49),
     (-140, 60), (-155, 58), (-165, 60)],
    [(-80, 10), (-75, 5), (-60, 0), (-50, -5), (-35, -8), (-40, -20),
     (-48, -28), (-58, -35), (-65, -45), (-70, -55), (-73, -40), (-72, -20),
     (-78, -5), (-80, 5)],
    [(-10, 36), (-9, 43), (0, 44), (3, 43), (8, 44), (12, 45), (18, 40),
     (23, 36), (28, 41), (30, 46), (28, 55), (21, 60), (18, 65), (12, 70),
     (5, 62), (0, 58), (-5, 50), (-10, 48)],
    [(-17, 15), (-10, 30), (0, 36), (10, 37), (20, 32), (30, 31), (35, 28),
     (40, 15), (48, 11), (51, 12), (43, 0), (40, -10), (35, -20), (30, -30),
     (20, -35), (15, -28), (12, -18), (13, -5), (9, 4), (-8, 5), (-15, 10)],
    [(30, 46), (40, 50), (50, 55), (60, 60), (70, 70), (80, 73), (100, 76),
     (120, 73), (140, 72), (160, 70), (178, 66), (170, 60), (160, 55),
     (150, 45), (140, 40), (130, 35), (127, 40), (122, 30), (115, 22),
     (108, 10), (105, 5), (100, 8), (95, 15), (90, 22), (85, 20), (80, 10),
     (75, 8), (70, 20), (65, 25), (58, 26), (50, 28), (48, 30), (43, 35),
     (35, 36), (30, 36)],
    [(113, -22), (114, -30), (120, -34), (130, -32), (140, -38), (150, -37),
     (153, -27), (146, -19), (142, -11), (135, -12), (130, -13), (122, -17),
     (115, -20)],
]

MARKETS = [
    ("Dollar index above 105.00, a 21-month high", "10-yr Treasury 5.07%"),
    ("Brent $95.37 (+0.6%)", "Gold below $3,700 · Bitcoin -10%"),
    ("Asia shares rise a sixth day", "MSCI Asia-Pacific +0.2% · Nikkei +0.5%"),
]


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def main():
    with open(os.path.join(HERE, "stories.json"), encoding="utf-8") as fh:
        data = json.load(fh)

    regions = {r["name"]: hex_rgb(r["color"]) for r in data["regions"]}
    featured = data["featured"]
    also = data["also_on"]

    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ---- masthead ------------------------------------------------------
    hline(d, 16, W - 16, 8, fill=INK, width=3)
    d.text((W / 2, 14), data["masthead"], font=SERIF_B(38), fill=INK,
           anchor="ma")
    for i, line in enumerate(data["subhead"]):
        d.text((W / 2, 62 + i * 15), line, font=SANS_B(12), fill=INK,
               anchor="ma")
    hline(d, 16, W - 16, 108, fill=INK, width=2)

    # ---- stats + region bar --------------------------------------------
    d.text((W / 2, 114), data["stats"], font=SANS_B(12), fill=INK,
           anchor="ma")
    total = sum(r["count"] for r in data["regions"])
    bx, bw, by = 16, W - 32, 134
    x = bx
    for r in data["regions"]:
        seg = bw * r["count"] / total
        d.rectangle([x, by, x + seg, by + 9], fill=hex_rgb(r["color"]))
        x += seg
    labels = "   ·   ".join("%s %d" % (r["name"], r["count"])
                            for r in data["regions"])
    d.text((W / 2, 146), labels, font=SANS(10), fill=MUTED, anchor="ma")

    hline(d, 16, W - 16, 162)

    # ---- timeline + in numbers -----------------------------------------
    d.text((16, 168), "THE DAY IN UTC", font=SANS_B(12), fill=INK)
    d.text((616, 168), "IN NUMBERS", font=SANS_B(12), fill=INK)
    tl = data["timeline"]
    for i, slot in enumerate(tl):
        col = i // 4
        row = i % 4
        tx = 16 + col * 300
        ty = 186 + row * 15
        d.text((tx, ty), slot["time"], font=SANS_B(10), fill=(150, 40, 40))
        draw_block(d, tx + 42, ty, slot["text"], SANS(10), 250, 1, line_h=12)
    nums = data["numbers"]
    for i, num in enumerate(nums):
        col = i % 3
        row = i // 3
        nx = 616 + col * 132
        ny = 186 + row * 34
        d.text((nx, ny), num["value"], font=SANS_B(14),
               fill=(150, 40, 40))
        draw_block(d, nx, ny + 15, num["label"], SANS(8), 122, 2, fill=MUTED,
                   line_h=8.5)

    hline(d, 16, W - 16, 254)

    # ---- featured cards -------------------------------------------------
    d.text((16, 260), "FEATURED — THE DAY'S 13 BIGGEST STORIES",
           font=SANS_B(12), fill=INK)
    d.text((W - 16, 260), "C = CONFIRMED · O = OFFICIAL · R = REPORTED",
           font=SANS(9), fill=MUTED, anchor="ra")

    col_w = 325
    gap = 8
    card_h = 80
    pitch_y = 84
    top = 278
    for idx, st in enumerate(featured):
        row, col = divmod(idx, 3)
        cx = 16 + col * (col_w + gap)
        cy = top + row * pitch_y
        rc = regions[st["region"]]
        d.rounded_rectangle([cx, cy, cx + col_w, cy + card_h], radius=4,
                            fill=CARD_BG, outline=CARD_EDGE, width=1)
        draw_icon(d, st["icon"], cx + 6, cy + 6, 40, rc)
        # number badge over the illustration's top-left corner
        bx0, by0 = cx + 6, cy + 6
        d.ellipse([bx0 - 5, by0 - 5, bx0 + 13, by0 + 13], fill=rc,
                  outline=(255, 255, 255), width=2)
        d.text((bx0 + 4, by0 + 4), str(st["n"]), font=SANS_B(10),
               fill=(255, 255, 255), anchor="mm")
        # claim + source, top right
        tag = "%s · %s" % (st["claim"], st["source"])
        d.text((cx + col_w - 6, cy + 6), tag, font=SANS_B(8),
               fill=CLAIM_COLOR[st["claim"]], anchor="ra")
        tx = cx + 52
        tw = col_w - 52 - 8
        draw_block(d, tx, cy + 18, st["headline"], SERIF_B(11.5), tw, 2,
                   line_h=13)
        draw_block(d, cx + 6, cy + 48, st["summary"], SANS(9.5),
                   col_w - 12, 3, line_h=10.5)

    # markets box fills the empty slots of the last featured row (cols 1-2)
    mx = 16 + 1 * (col_w + gap)
    my = top + 4 * pitch_y
    mw = 2 * col_w + gap
    d.rounded_rectangle([mx, my, mx + mw, my + card_h], radius=4,
                        fill=(240, 236, 224), outline=CARD_EDGE, width=1)
    d.text((mx + 10, my + 6), "MARKETS — THURSDAY 3 DECEMBER",
           font=SANS_B(10), fill=INK)
    for i, (a, b) in enumerate(MARKETS):
        yy = my + 22 + i * 19
        d.text((mx + 10, yy), a, font=SANS_B(9.5), fill=INK)
        d.text((mx + mw - 10, yy), b, font=SANS(9.5), fill=MUTED,
               anchor="ra")

    # ---- also on ---------------------------------------------------------
    ay = top + 5 * pitch_y + 4
    d.text((16, ay), "ALSO ON — 14 TO 38", font=SANS_B(12), fill=INK)
    hline(d, 16, W - 16, ay + 16)
    ly = ay + 22
    col2_w = (W - 32 - 16) // 2
    for i, st in enumerate(also):
        col = i // 13
        row = i % 13
        lx = 16 + col * (col2_w + 16)
        lyy = ly + row * 13
        rc = regions[st["region"]]
        line = "%d · %s  —  %s · %s" % (st["n"], st["headline"],
                                       st["region"], st["source"])
        d.text((lx, lyy), str(st["n"]), font=SANS_B(9.5), fill=rc)
        draw_block(d, lx + 20, lyy, line[5:], SANS(9.5), col2_w - 20, 1,
                   line_h=12)

    # ---- world map -------------------------------------------------------
    map_y0, map_y1 = 896, 968
    map_x0, map_x1 = 16, W - 16
    d.rectangle([map_x0, map_y0, map_x1, map_y1], fill=OCEAN,
                outline=CARD_EDGE, width=1)

    def proj(lon, lat):
        px = map_x0 + (lon + 180) / 360.0 * (map_x1 - map_x0)
        py = map_y0 + (75 - lat) / 130.0 * (map_y1 - map_y0)
        return (px, py)

    for poly in CONTINENTS:
        d.polygon([proj(lon, lat) for lon, lat in poly], fill=LAND,
                  outline=LAND_EDGE)
    d.text((map_x1 - 6, map_y1 - 12), "WHERE IT HAPPENED — WORLD MAP",
           font=SANS_B(9), fill=MUTED, anchor="ra")
    for st in featured:
        px, py = proj(st["lon"], st["lat"])
        px += st.get("dx", 0)
        py += st.get("dy", 0)
        rc = regions[st["region"]]
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=rc,
                  outline=(255, 255, 255), width=2)
        d.text((px, py), str(st["n"]), font=SANS_B(8), fill=(255, 255, 255),
               anchor="mm")
    legend = "  ".join("● %s" % r["name"] for r in data["regions"])
    d.text((map_x0 + 6, map_y1 - 12), legend, font=SANS(8), fill=MUTED)

    # ---- footer: date check ----------------------------------------------
    fy = 976
    hline(d, 16, W - 16, fy - 4, fill=INK, width=2)
    d.text((16, fy), "DATE CHECK — LEFT OUT ON PURPOSE (NOT 3 DECEMBER NEWS):",
           font=SANS_B(9.5), fill=INK)
    excl = "  ·  ".join(data["date_check"])
    draw_block(d, 16, fy + 13, excl, SANS(9), W - 32, 2, fill=MUTED,
               line_h=11)
    d.text((16, fy + 36), data["claim_legend"], font=SANS(9), fill=MUTED)

    out = os.path.join(HERE, "entry.png")
    img.save(out, "PNG")
    size = os.path.getsize(out)
    print("wrote %s (%d bytes, %dx%d)" % (out, size, W, H))
    print("overflow warnings: %d" % len(WARNINGS))
    for w in WARNINGS:
        print("  -", w)
    # sanity: region counts must sum to the story total
    n_stories = len(featured) + len(also)
    n_regions = sum(r["count"] for r in data["regions"])
    print("stories: %d, region total: %d, match: %s"
          % (n_stories, n_regions, n_stories == n_regions))
    assert n_stories == n_regions, "region bar does not sum to story total"
    assert size <= 1048576, "image over 1 MiB"


if __name__ == "__main__":
    main()
