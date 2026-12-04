#!/usr/bin/env python3
"""Render the 4 December 2026 world-news image (1024x576, BREAKING NEWS style).

Local render only. main.ts never runs this file; it only copies entry.png.
"""
import textwrap

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 576
FONT_DIR = "/usr/share/fonts/truetype/dejavu/"
BOLD = FONT_DIR + "DejaVuSans-Bold.ttf"
REG = FONT_DIR + "DejaVuSans.ttf"


def font(path, size):
    return ImageFont.truetype(path, size)


def fit(draw, text, path, size, max_w):
    """Largest font size <= size that fits max_w."""
    while size > 8:
        f = font(path, size)
        if draw.textlength(text, font=f) <= max_w:
            return f
        size -= 1
    return font(path, 8)


def wrap(draw, text, f, max_w):
    """Greedy word wrap to max_w, returns list of lines."""
    lines = []
    for raw in text.split("\n"):
        words = raw.split()
        cur = ""
        for w in words:
            trial = (cur + " " + w).strip()
            if draw.textlength(trial, font=f) <= max_w:
                cur = trial
            else:
                if cur:
                    lines.append(cur)
                cur = w
        if cur:
            lines.append(cur)
    return lines


def vgrad(w, h, top, bottom):
    img = Image.new("RGB", (w, h), top)
    d = ImageDraw.Draw(img)
    for y in range(h):
        t = y / max(1, h - 1)
        c = tuple(int(top[i] + (bottom[i] - top[i]) * t) for i in range(3))
        d.line([(0, y), (w, y)], fill=c)
    return img


def draw_chip(d, cx, cy, s):
    """Stylised glowing microchip, centred at (cx, cy), side s."""
    # glow halo
    for r, col in ((s * 0.78, (34, 197, 94)), (s * 0.66, (16, 120, 60))):
        d.rounded_rectangle(
            [cx - r, cy - r, cx + r, cy + r], radius=18, fill=col
        )
    # body
    d.rounded_rectangle(
        [cx - s // 2, cy - s // 2, cx + s // 2, cy + s // 2],
        radius=10,
        fill=(6, 40, 26),
        outline=(74, 222, 128),
        width=3,
    )
    # inner die
    d.rounded_rectangle(
        [cx - s // 4, cy - s // 4, cx + s // 4, cy + s // 4],
        radius=6,
        fill=(34, 197, 94),
    )
    # pins on all four sides
    pin_len, pin_w, gap = 14, 8, 22
    for i in range(-2, 3):
        off = i * gap
        # top / bottom
        d.rectangle([cx + off - pin_w // 2, cy - s // 2 - pin_len,
                     cx + off + pin_w // 2, cy - s // 2], fill=(148, 163, 184))
        d.rectangle([cx + off - pin_w // 2, cy + s // 2,
                     cx + off + pin_w // 2, cy + s // 2 + pin_len], fill=(148, 163, 184))
        # left / right
        d.rectangle([cx - s // 2 - pin_len, cy + off - pin_w // 2,
                     cx - s // 2, cy + off + pin_w // 2], fill=(148, 163, 184))
        d.rectangle([cx + s // 2, cy + off - pin_w // 2,
                     cx + s // 2 + pin_len, cy + off + pin_w // 2], fill=(148, 163, 184))


def circuit_traces(d, x0, y0, x1, y1):
    """Angular circuit traces with pads, inside the hero panel."""
    import random

    rnd = random.Random(20261204)
    col = (45, 160, 110)
    for _ in range(9):
        x = rnd.randint(x0 + 10, x1 - 60)
        y = rnd.randint(y0 + 10, y1 - 10)
        dx = rnd.choice((-1, 1)) * rnd.randint(20, 70)
        dy = rnd.choice((-1, 1)) * rnd.randint(10, 40)
        pts = [(x, y), (x + dx, y), (x + dx, y + dy)]
        d.line(pts, fill=col, width=2)
        d.ellipse([x + dx - 4, y + dy - 4, x + dx + 4, y + dy + 4],
                  outline=col, width=2)


def main():
    img = vgrad(W, H, (154, 14, 14), (88, 5, 5))
    d = ImageDraw.Draw(img, "RGBA")

    # ---- header: BREAKING NEWS + LIVE bug ----
    f_head = font(BOLD, 50)
    d.text((24, 6), "BREAKING NEWS", font=f_head, fill=(255, 255, 255))
    live_w = 118
    d.rounded_rectangle([W - 24 - live_w, 14, W - 24, 56],
                        radius=8, fill=(255, 255, 255))
    f_live = font(BOLD, 26)
    d.text((W - 24 - live_w + 16, 18), "● LIVE", font=f_live, fill=(200, 10, 10))

    # ---- date line ----
    f_date = font(BOLD, 21)
    d.text((24, 62), "FRIDAY  4  DECEMBER  2026", font=f_date, fill=(255, 214, 64))
    d.line([(24, 90), (W - 24, 90)], fill=(255, 255, 255), width=2)

    # ---- hero panel: chip art ----
    hx0, hy0, hx1, hy1 = 24, 100, W - 24, 272
    d.rounded_rectangle([hx0, hy0, hx1, hy1], radius=10, fill=(8, 20, 36))
    d.rounded_rectangle([hx0, hy0, hx1, hy1], radius=10,
                        outline=(255, 255, 255), width=2)
    circuit_traces(d, hx0 + 200, hy0, hx1, hy1)
    # faint horizontal scan lines
    for y in range(hy0 + 12, hy1, 18):
        d.line([(hx0 + 8, y), (hx1 - 8, y)], fill=(255, 255, 255, 8), width=1)
    draw_chip(d, 150, (hy0 + hy1) // 2, 110)
    # hero caption inside panel, right of chip
    f_cap = font(BOLD, 26)
    cap = "A COMPUTER CHIP\nAT THE CENTRE OF\nA SMUGGLING ROW"
    cy = hy0 + 34
    for line in cap.split("\n"):
        d.text((300, cy), line, font=f_cap, fill=(220, 240, 255))
        cy += 36
    f_cap2 = font(REG, 17)
    d.text((300, cy + 8), "US Senate hearing  •  3 December 2026",
           font=f_cap2, fill=(148, 197, 255))

    # ---- lead headline ----
    f_lead = font(BOLD, 46)
    d.text((24, 280), "NVIDIA CHIPS SMUGGLED", font=f_lead, fill=(255, 255, 255))
    d.text((24, 328), "INTO CHINA", font=f_lead, fill=(255, 255, 255))
    f_sub = font(REG, 19)
    d.text((24, 378),
           "CEO Huang tells US Senate: computers with Nvidia chips are being smuggled in",
           font=f_sub, fill=(255, 235, 200))

    # ---- secondary stories (two columns) ----
    stories = [
        ("KIM JONG UN RETURNS TO NORTH KOREA",
         "Back by special train after state visit to China"),
        ("GERMANY SENDS MORE MISSILES TO UKRAINE",
         "More IRIS-T air defences \u201cas soon as possible\u201d"),
        ("KYIV SHOPPING MALL HIT, 4 KILLED",
         "Deadly wave of Russian strikes on the capital"),
        ("MONASH IVF DATA BREACH",
         "Sensitive health data exposed in Australia"),
        ("INDIA PASSES WOMEN\u2019S RESERVATION BILLS",
         "Rajya Sabha passes 132nd Amendment 177\u201365"),
    ]
    f_t = font(BOLD, 16)
    f_d = font(REG, 13)
    col_x = [24, 524]
    col_y = [402, 402]
    for i, (title, detail) in enumerate(stories):
        c = 0 if i < 3 else 1
        x = col_x[c]
        y = col_y[c]
        d.rectangle([x, y + 3, x + 10, y + 13], fill=(255, 214, 64))
        d.text((x + 18, y), title, font=f_t, fill=(255, 255, 255))
        d.text((x + 18, y + 20), detail, font=f_d, fill=(255, 220, 180))
        col_y[c] = y + 42
    d.line([(24, 522), (W - 24, 522)], fill=(255, 255, 255), width=1)

    # ---- ticker strip ----
    d.rectangle([0, 528, W, H], fill=(0, 0, 0))
    ticker = ("UAE quits Sudan Quad  \u2022  Norway removes Nobel chair  \u2022  "
              "Gukesh draws Game 7 in Geneva  \u2022  US to send 500 troops to Gaza  \u2022  "
              "Rubio: Russia \u201cnot serious\u201d on peace  \u2022  "
              "UN seeks $2.8bn for Horn of Africa hunger")
    f_tick = fit(d, ticker, BOLD, 16, W - 32)
    d.text((16, 542), ticker, font=f_tick, fill=(255, 255, 255))

    img.save("entry.png", optimize=True)
    print("saved entry.png")


if __name__ == "__main__":
    main()
