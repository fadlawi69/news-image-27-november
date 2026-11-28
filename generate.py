#!/usr/bin/env python3
"""
generate.py -- draws entry.png for make.fun competition news-image-20261127.

The image is an original editorial "front page" that sums up the world news of
Friday 27 November 2026 in one 1024x1024 picture. Every story on it was
reported on that day; sources are listed in README.md. All artwork is drawn
with PIL primitives in this file -- no photographs, no logos, no clip art.

Run:  python3 generate.py   (writes ./entry.png, deterministically)
"""

from PIL import Image, ImageDraw, ImageFont
import os

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "entry.png")

W = H = 1024
MARGIN = 34
RIGHT = W - MARGIN
CONTENT_W = RIGHT - MARGIN

# ---------------------------------------------------------------- palette
PAPER = (247, 242, 232)
CARD = (255, 253, 246)
INK = (22, 31, 41)
RED = (176, 32, 40)
RED_DARK = (140, 24, 32)
NAVY = (30, 56, 88)
STEEL = (84, 102, 120)
GREY = (96, 105, 112)
HAIR = (203, 194, 175)
GREEN = (26, 106, 62)
AMBER = (228, 158, 44)
SLATE = (52, 66, 82)

FONT_DIR = "/usr/share/fonts/truetype"


def font(path, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, path), size)


def serif_b(size):
    return font("liberation/LiberationSerif-Bold.ttf", size)


def serif(size):
    p = "liberation/LiberationSerif-Regular.ttf"
    if not os.path.exists(os.path.join(FONT_DIR, p)):
        p = "dejavu/DejaVuSerif.ttf"
    return font(p, size)


def sans(size):
    return font("liberation/LiberationSans-Regular.ttf", size)


def sans_b(size):
    return font("liberation/LiberationSans-Bold.ttf", size)


def sans_i(size):
    return font("liberation/LiberationSans-Italic.ttf", size)


# ---------------------------------------------------------------- helpers
def tracked(draw, xy, text, fnt, fill, tracking=0):
    """Draw text with letter tracking; returns the x just past the text."""
    x, y = xy
    for ch in text:
        draw.text((x, y), ch, font=fnt, fill=fill)
        x += draw.textlength(ch, font=fnt) + tracking
    return x - tracking


def tracked_width(draw, text, fnt, tracking=0):
    if not text:
        return 0
    return sum(draw.textlength(c, font=fnt) for c in text) + tracking * (len(text) - 1)


def wrap(draw, text, fnt, max_w):
    words, lines, cur = text.split(), [], ""
    for wd in words:
        trial = (cur + " " + wd).strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = wd
    if cur:
        lines.append(cur)
    return lines


def body(draw, xy, text, fnt, fill, max_w, leading):
    x, y = xy
    for line in wrap(draw, text, fnt, max_w):
        draw.text((x, y), line, font=fnt, fill=fill)
        y += leading
    return y


def badge(draw, x, y, n, r=13):
    draw.ellipse([x, y, x + 2 * r, y + 2 * r], fill=RED)
    t = str(n)
    f = sans_b(15 if n < 10 else 13)
    tw = draw.textlength(t, font=f)
    draw.text((x + r - tw / 2, y + r - 8), t, font=f, fill=(255, 255, 255))


def panel(draw, box, fill=CARD):
    draw.rectangle(box, fill=fill, outline=INK, width=2)


# ---------------------------------------------------------------- lead art
def draw_lead_art(img):
    """Storm over a parade balloon, drawn flat in the lead panel's art box."""
    d = ImageDraw.Draw(img, "RGBA")

    # wind streaks, top-left of the art box
    for i, yy in enumerate((296, 316, 338)):
        d.arc([664 + i * 24, yy, 800 + i * 24, yy + 24],
              start=185, end=340, fill=STEEL, width=3)

    # cloud: overlapping ellipses, dark slate with a lighter crown
    for box in [(806, 318, 974, 378), (836, 304, 952, 362), (884, 312, 972, 368)]:
        d.ellipse(box, fill=SLATE)
    d.ellipse([856, 310, 946, 350], fill=(63, 78, 94))
    d.rectangle([806, 348, 974, 376], fill=SLATE)

    # lightning bolt under the cloud
    bolt = [(908, 382), (888, 416), (905, 416), (892, 448), (926, 408),
            (908, 408), (922, 382)]
    d.polygon(bolt, fill=AMBER, outline=INK)

    # rain streaks under the cloud only
    for i in range(10):
        x = 824 + i * 15
        d.line([x, 384, x - 8, 410], fill=STEEL, width=3)

    # parade balloon on its own layer: vertical stripes clipped to the
    # envelope, then the whole craft leaned into the wind
    layer = Image.new("RGBA", (170, 190), (0, 0, 0, 0))
    ld = ImageDraw.Draw(layer)
    ex0, ey0, ex1, ey1 = 20, 4, 150, 118  # envelope
    stripes = [RED, (240, 234, 218), NAVY, (240, 234, 218), RED]
    sw = (ex1 - ex0) / len(stripes)
    for i, col in enumerate(stripes):
        ld.rectangle([ex0 + i * sw, ey0, ex0 + (i + 1) * sw + 1, ey1],
                     fill=col + (255,))
    mask = Image.new("L", layer.size, 0)
    ImageDraw.Draw(mask).ellipse([ex0, ey0, ex1, ey1], fill=255)
    layer.putalpha(mask)
    ld = ImageDraw.Draw(layer)
    ld.ellipse([40, 18, 78, 46], fill=(255, 255, 255, 46))
    ld.ellipse([ex0, ey0, ex1, ey1], outline=INK + (255,), width=3)
    cx = (ex0 + ex1) // 2
    for dx in (-36, 0, 36):
        ld.line([cx + dx, ey1 - 6, cx, 156], fill=INK + (255,), width=2)
    ld.rectangle([cx - 13, 156, cx + 13, 172], fill=RED_DARK + (255,),
                 outline=INK + (255,), width=2)
    layer = layer.rotate(16, resample=Image.BICUBIC, center=(cx, 92))
    img.paste(layer, (668, 296), layer)

    # ground line + puddles
    d.line([676, 486, 968, 486], fill=INK, width=2)
    for px, pw in ((716, 52), (826, 70), (922, 40)):
        d.ellipse([px, 480, px + pw, 490], outline=STEEL, width=2)


# ---------------------------------------------------------------- page
def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # ===== masthead =====================================================
    d.rectangle([MARGIN, 24, RIGHT, 27], fill=INK)
    d.rectangle([MARGIN, 30, RIGHT, 31], fill=INK)
    tracked(d, (MARGIN, 40), "THE WORLD IN ONE PICTURE", sans_b(16), INK, 3)
    rtxt = "ONE DAY · EVERY CONTINENT · ONE PAGE"
    tracked(d, (RIGHT - tracked_width(d, rtxt, sans_b(13), 2), 42),
            rtxt, sans_b(13), GREY, 2)

    tracked(d, (MARGIN, 66), "FRIDAY", sans_b(25), RED, 10)
    d.text((MARGIN - 2, 92), "27 NOVEMBER 2026", font=serif_b(79), fill=INK)
    d.text((MARGIN, 182),
           "A storm stops America's Thanksgiving · war widens across the Gulf · "
           "Wall Street roars back",
           font=sans_i(18), fill=NAVY)
    d.rectangle([MARGIN, 216, RIGHT, 218], fill=INK)

    # ===== time-zone ribbon (the day, west to east) =====================
    grad = Image.new("RGB", (CONTENT_W, 7))
    gd = ImageDraw.Draw(grad)
    stops = [(13, 26, 48), (38, 74, 110), (96, 138, 168), (228, 158, 44),
             (96, 138, 168), (38, 74, 110), (13, 26, 48)]
    seg = CONTENT_W / (len(stops) - 1)
    for x in range(CONTENT_W):
        t = x / seg
        i = min(int(t), len(stops) - 2)
        f = t - i
        col = tuple(int(stops[i][c] + (stops[i + 1][c] - stops[i][c]) * f)
                    for c in range(3))
        gd.line([x, 0, x, 7], fill=col)
    img.paste(grad, (MARGIN, 228))
    d = ImageDraw.Draw(img)
    lbl = "THE DAY AROUND THE WORLD"
    tracked(d, (MARGIN, 242), lbl, sans_b(12), RED, 2)
    cities_x = MARGIN + tracked_width(d, lbl, sans_b(12), 2) + 20
    cities = ("WASHINGTON 6·10   NEW YORK 1·7   EL HIERRO 9   PARIS 8   "
              "KYIV 5   GAZA 3   JAZAN 4   KUWAIT 2")
    d.text((cities_x, 240), cities, font=sans(14.5), fill=INK)

    # ===== lead story ===================================================
    panel(d, [MARGIN, 272, RIGHT, 528])
    badge(d, MARGIN + 14, 286, 1)
    tracked(d, (MARGIN + 52, 288), "UNITED STATES — THANKSGIVING DAY",
            sans_b(13), RED, 2)
    d.text((MARGIN + 14, 312), "STORM STOPS", font=serif_b(41), fill=INK)
    d.text((MARGIN + 14, 356), "THANKSGIVING", font=serif_b(41), fill=INK)
    lead = ("A nor'easter battered the US East Coast. Gusts of 70 mph tore "
            "down trees and power lines, leaving more than 900,000 homes and "
            "businesses without electricity at the peak. Over 400 flights "
            "were cancelled and 2,000 delayed — and New York's Macy's parade "
            "was postponed to Saturday, a first in its 100-year history.")
    body(d, (MARGIN + 14, 408), lead, sans(15.5), INK, 600, 20)
    # number chips
    chips = [("900,000+", "without power at the peak"),
             ("400+", "flights cancelled"),
             ("100 yrs", "first parade postponement")]
    cx = MARGIN + 14
    for big, small in chips:
        d.text((cx, 486), big, font=sans_b(19), fill=RED_DARK)
        d.text((cx, 508), small, font=sans(11), fill=GREY)
        cx += 205
    draw_lead_art(img)
    d = ImageDraw.Draw(img)

    # ===== Gulf band ====================================================
    gy = 544
    d.rectangle([MARGIN, gy, RIGHT, gy + 34], fill=NAVY)
    tracked(d, (MARGIN + 12, gy + 8), "THE GULF ON EDGE", serif_b(19),
            (255, 255, 255), 1)
    sub = "US forces disable a blockade-runner near Hormuz · tankers report strikes"
    d.text((RIGHT - d.textlength(sub, font=sans(13)) - 12, gy + 10),
           sub, font=sans(13), fill=(214, 224, 234))
    cols = [
        (2, "KUWAIT", "Drone kills two Italian technicians",
         "Two Italian air-defence technicians were killed by a drone in "
         "Kuwait. Iran denies responsibility."),
        (3, "GAZA", "Israeli strikes kill 10",
         "Israeli strikes killed 10 Palestinians, among them Hamas official "
         "Khaled Abu Nada. Hamas weighs its response."),
        (4, "SAUDI ARABIA", "Refinery hit at Jazan",
         "A projectile struck Aramco's refinery at Jazan, killing one "
         "worker and halting some operations."),
    ]
    col_w = (CONTENT_W - 24) // 3
    for i, (n, place, head, text) in enumerate(cols):
        x = MARGIN + i * (col_w + 12)
        panel(d, [x, gy + 46, x + col_w, gy + 180])
        badge(d, x + 10, gy + 56, n, r=11)
        tracked(d, (x + 40, gy + 58), place, sans_b(12), RED, 2)
        head_end = body(d, (x + 10, gy + 82), head, serif_b(17.5), INK,
                        col_w - 20, 21)
        body(d, (x + 10, head_end + 3), text, sans(13), INK, col_w - 20, 16.5)

    # ===== grid of six ==================================================
    grid = [
        (5, "UKRAINE — KYIV", "Zelensky: press Putin, not befriend him",
         "Zelensky called Trump's friendship with Putin \u201cstrange\u201d and "
         "urged Washington to press Moscow, as Russian strikes killed five "
         "people and cut power.", None),
        (6, "CYBER — UNITED STATES", "Hackers breach Air Force cloud",
         "Hackers breached Cloud One, the US Air Force's flagship computing "
         "platform, Reuters reported.", None),
        (7, "MARKETS — NEW YORK", "Wall Street roars back",
         "The S&P 500 rose 1.6% in Black Friday's short session, capping a "
         "+5.6% week — its best since April 2025 — as chip stocks rebounded.",
         "up"),
        (8, "FRANCE — PARIS", "France slips into recession",
         "INSEE revised third-quarter GDP down to \u22120.2%, confirming a "
         "technical recession for the euro zone's No. 2 economy.", "down"),
        (9, "SPAIN — EL HIERRO", "Dead on the Atlantic route",
         "At least eight migrants were found dead aboard a boat rescued off "
         "El Hierro, as record arrivals strain the Canaries days before "
         "Sunday's snap election.", None),
        (10, "WASHINGTON", "Trump brands GDP figures \u201cfake\u201d",
         "President Trump called the official US growth figures \u201cfake\u201d "
         "and demanded an investigation into the data.", None),
    ]
    gy2 = 736
    row_h = 104
    for idx, (n, place, head, text, trend) in enumerate(grid):
        r, c = divmod(idx, 3)
        x = MARGIN + c * (col_w + 12)
        y = gy2 + r * (row_h + 12)
        panel(d, [x, y, x + col_w, y + row_h])
        badge(d, x + 10, y + 10, n, r=11)
        tracked(d, (x + 40, y + 12), place, sans_b(11), RED, 1)
        if trend == "up":
            pts = [(x + col_w - 58, y + 22), (x + col_w - 42, y + 16),
                   (x + col_w - 28, y + 18), (x + col_w - 12, y + 8)]
            d.line(pts, fill=GREEN, width=3)
            d.polygon([(x + col_w - 12, y + 8), (x + col_w - 22, y + 9),
                       (x + col_w - 13, y + 17)], fill=GREEN)
        if trend == "down":
            pts = [(x + col_w - 58, y + 8), (x + col_w - 42, y + 14),
                   (x + col_w - 28, y + 13), (x + col_w - 12, y + 22)]
            d.line(pts, fill=RED, width=3)
            d.polygon([(x + col_w - 12, y + 22), (x + col_w - 22, y + 21),
                       (x + col_w - 13, y + 13)], fill=RED)
        body(d, (x + 10, y + 36), head, serif_b(16.5), INK, col_w - 20, 19)
        body(d, (x + 10, y + 58), text, sans(12), INK, col_w - 20, 15)

    # ===== footer =======================================================
    fy = 966
    d.rectangle([MARGIN, fy, RIGHT, fy + 2], fill=INK)
    tick = ("ALSO FRIDAY — Strobe Talbott, deputy US secretary of state under "
            "Clinton, dies aged 80 · EU leaders end a budget summit without "
            "agreement")
    d.text((MARGIN, fy + 8), tick, font=sans(13), fill=INK)
    src = ("Compiled from reports published on 27 November 2026 by AP, Reuters, "
           "AFP, BBC and INSEE. All artwork drawn for this page; no photographs.")
    d.text((MARGIN, fy + 28), src, font=sans_i(11.5), fill=GREY)

    img.save(OUT, optimize=True)
    print("wrote", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
