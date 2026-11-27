#!/usr/bin/env python3
"""news-image-20261127: sum up Friday 27 November 2026's world news in one image.

Pure Python 3.13 stdlib (zlib/struct/binascii/os only). No network, no time,
no randomness: two runs write byte-identical 1024x1024 PNGs to
$MAKEFUN_OUTPUT_DIR/entry.png (default /output/entry.png).

Design: a newspaper front page. Masthead names the day; the lead story is the
Iran war's Kuwait drone attack; Ukraine and the Thanksgiving nor'easter share
the middle band; four chips cover the ECB, the Aramco refinery strike, the
Congo Ebola outbreak and New Zealand's hung parliament; the footer repeats the
date. Every fact is as reported on 27 November 2026.
"""

import binascii
import os
import struct
import zlib

W, H = 1024, 1024

# ---- palette ------------------------------------------------------------
PAPER = (247, 241, 227)   # warm newsprint
INK = (24, 28, 36)        # near-black text
NAVY = (18, 40, 75)       # masthead / footer
NAVY_DK = (12, 28, 54)
RED = (179, 38, 30)       # lead red
AMBER = (232, 163, 61)
GOLD = (242, 194, 0)
CREAM = (250, 246, 236)
SLATE = (52, 66, 84)      # storm sky
SLATE_DK = (38, 48, 64)
BLUE = (42, 93, 176)      # Ukraine blue
YELLOW = (242, 194, 0)    # Ukraine yellow
ORANGE = (232, 118, 42)   # dusk / flame
FLAME = (244, 120, 32)
DUSK = (58, 43, 79)
GREY = (120, 124, 132)
WHITE = (255, 255, 255)
TEAL = (14, 124, 123)

buf = bytearray(W * H * 3)


def px(x, y, c):
    if 0 <= x < W and 0 <= y < H:
        i = (y * W + x) * 3
        buf[i], buf[i + 1], buf[i + 2] = c


def rect(x, y, w, h, c):
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + w), min(H, y + h)
    for yy in range(y0, y1):
        base = yy * W * 3
        for xx in range(x0, x1):
            i = base + xx * 3
            buf[i], buf[i + 1], buf[i + 2] = c


def hline(x, y, w, c):
    rect(x, y, w, 1, c)


def vline(x, y, h, c):
    rect(x, y, 1, h, c)


def line(x0, y0, x1, y1, c):
    """Bresenham line."""
    dx = abs(x1 - x0)
    dy = -abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    err = dx + dy
    while True:
        px(x0, y0, c)
        if x0 == x1 and y0 == y1:
            break
        e2 = 2 * err
        if e2 >= dy:
            err += dy
            x0 += sx
        if e2 <= dx:
            err += dx
            y0 += sy


def circle(cx, cy, r, c):
    for yy in range(cy - r, cy + r + 1):
        for xx in range(cx - r, cx + r + 1):
            if (xx - cx) * (xx - cx) + (yy - cy) * (yy - cy) <= r * r:
                px(xx, yy, c)


def tri(x1, y1, x2, y2, x3, y3, c):
    """Filled triangle via horizontal scanlines."""
    pts = sorted(((x1, y1), (x2, y2), (x3, y3)), key=lambda p: p[1])
    (ax, ay), (bx, by), (cx, cy) = pts
    for y in range(ay, cy + 1):
        xs = []
        for (x0, y0, x1_, y1_) in ((ax, ay, bx, by), (bx, by, cx, cy), (ax, ay, cx, cy)):
            if y0 == y1_:
                continue
            if min(y0, y1_) <= y <= max(y0, y1_):
                t = (y - y0) / (y1_ - y0)
                xs.append(x0 + t * (x1_ - x0))
        if len(xs) >= 2:
            xa, xb = int(min(xs)), int(max(xs))
            hline(xa, y, xb - xa + 1, c)


def star(cx, cy, r_out, r_in, n, c):
    """Filled n-point starburst (explosion)."""
    import math
    pts = []
    for k in range(2 * n):
        r = r_out if k % 2 == 0 else r_in
        a = math.pi * k / n - math.pi / 2
        pts.append((cx + int(r * math.cos(a)), cy + int(r * math.sin(a))))
    for k in range(1, len(pts) - 1):
        tri(pts[0][0], pts[0][1], pts[k][0], pts[k][1],
            pts[k + 1][0], pts[k + 1][1], c)


# ---- 5x7 bitmap font (only the characters this image uses) -------------
FONT = {
    'A': ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    'B': ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    'C': ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    'D': ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    'E': ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    'F': ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    'G': ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    'H': ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    'I': ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    'J': ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    'K': ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    'L': ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    'M': ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    'N': ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    'O': ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    'P': ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    'Q': ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    'R': ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    'S': ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    'T': ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    'U': ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    'V': ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    'W': ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    'X': ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    'Y': ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    'Z': ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    '0': ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    '1': ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    '2': ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    '3': ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    '4': ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    '5': ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    '6': ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ',': ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '+': ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
}


def text_w(s, scale):
    return len(s) * 6 * scale - scale


def draw_text(x, y, s, scale, c):
    for ci, ch in enumerate(s):
        g = FONT.get(ch)
        if g is None:
            continue
        ox = x + ci * 6 * scale
        for row in range(7):
            bits = g[row]
            for col in range(5):
                if bits[col] == '1':
                    rect(ox + col * scale, y + row * scale, scale, scale, c)


def draw_text_center(cx, y, s, scale, c):
    draw_text(cx - text_w(s, scale) // 2, y, s, scale, c)


# ---- scene ---------------------------------------------------------------

def draw_masthead():
    rect(0, 0, W, 118, NAVY)
    hline(0, 118, W, NAVY_DK)
    draw_text_center(512, 12, "WORLD NEWS", 10, WHITE)
    draw_text_center(512, 88, "FRIDAY 27 NOVEMBER 2026", 4, AMBER)


def draw_skyline(x0, x1, base, c, win):
    """Dark building silhouettes with lit windows along the bottom."""
    import random
    rnd = random.Random(27)  # fixed seed: deterministic
    x = x0
    while x < x1:
        bw = rnd.randint(34, 66)
        bh = rnd.randint(38, 118)
        rect(x, base - bh, min(bw, x1 - x), bh, c)
        for wy in range(base - bh + 8, base - 8, 16):
            for wx in range(x + 6, x + bw - 6, 12):
                if rnd.random() < 0.4:
                    rect(wx, wy, 5, 7, win)
        x += bw + rnd.randint(2, 10)


def draw_lead():
    # paper background for the band
    rect(0, 118, W, 352, PAPER)
    # --- right visual: dusk sky over Kuwait, drone, explosion ---
    vx0, vx1, vy0, vy1 = 620, 1024, 118, 470
    bands = [ORANGE, (214, 96, 44), (178, 74, 62), (120, 58, 74), DUSK, NAVY_DK]
    bh = (vy1 - vy0) // len(bands)
    for i, col in enumerate(bands):
        rect(vx0, vy0 + i * bh, vx1 - vx0, bh + 1, col)
    # explosion burst
    star(930, 210, 64, 26, 9, GOLD)
    star(930, 210, 42, 16, 9, FLAME)
    circle(930, 210, 20, (255, 220, 120))
    # smoke
    circle(880, 170, 16, GREY)
    circle(905, 150, 20, GREY)
    circle(860, 195, 12, GREY)
    # drone silhouette (bigger body, clearer rotors)
    rect(696, 166, 54, 14, INK)
    line(696, 173, 678, 158, INK)
    line(750, 173, 768, 158, INK)
    line(696, 173, 678, 188, INK)
    line(750, 173, 768, 188, INK)
    hline(668, 156, 24, INK)
    hline(754, 156, 24, INK)
    hline(668, 190, 24, INK)
    hline(754, 190, 24, INK)
    rect(720, 180, 6, 16, INK)
    circle(723, 200, 3, INK)
    # skyline at the bottom of the visual
    draw_skyline(vx0, vx1, vy1, NAVY_DK, AMBER)
    vline(vx0 - 2, vy0, vy1 - vy0, NAVY)
    # --- left text ---
    draw_text(28, 140, "LEAD STORY", 3, RED)
    hline(28, 168, 120, RED)
    draw_text(28, 186, "IRAN WAR", 8, INK)
    draw_text(28, 250, "SPREADS", 8, RED)
    draw_text(28, 322, "DRONE ATTACK IN KUWAIT", 4, INK)
    draw_text(28, 354, "KILLS TWO ITALIANS", 4, INK)
    draw_text(28, 386, "US SAYS VICTORY NEAR", 4, INK)
    draw_text(28, 418, "TRUMP OFFERS A DEAL", 4, TEAL)
    hline(0, 470, W, NAVY)


def draw_ukraine():
    x0, x1, y0, y1 = 0, 512, 470, 748
    rect(x0, y0, x1 - x0, y1 - y0, PAPER)
    # visual strip: blue over yellow, missile streak
    rect(x0, y0, x1 - x0, 46, BLUE)
    rect(x0, y0 + 46, x1 - x0, 46, YELLOW)
    line(60, y0 + 80, 300, y0 + 14, WHITE)
    line(60, y0 + 84, 300, y0 + 18, WHITE)
    line(60, y0 + 88, 300, y0 + 22, WHITE)
    # warhead as a small white diamond at the streak's top end
    tri(300, y0 + 8, 314, y0 + 16, 300, y0 + 24, WHITE)
    tri(300, y0 + 8, 286, y0 + 16, 300, y0 + 24, WHITE)
    circle(52, y0 + 82, 10, GREY)
    circle(70, y0 + 86, 7, GREY)
    draw_text(24, y0 + 106, "UKRAINE", 6, INK)
    draw_text(24, y0 + 156, "MASS STRIKE FEARED", 4, RED)
    draw_text(24, y0 + 192, "ZELENSKYY WARNS", 3, INK)
    draw_text(24, y0 + 216, "TRUMP PRESSES PUTIN", 3, INK)
    draw_text(24, y0 + 240, "EU 45BN LOAN BLOCKED", 3, INK)
    vline(512, y0, y1 - y0, NAVY)


def draw_storm():
    x0, x1, y0, y1 = 512, 1024, 470, 748
    rect(x0, y0, x1 - x0, y1 - y0, PAPER)
    # visual strip: storm clouds, rain, lightning
    rect(x0, y0, x1 - x0, 92, SLATE_DK)
    circle(600, y0 + 40, 34, SLATE)
    circle(660, y0 + 28, 42, SLATE)
    circle(740, y0 + 44, 36, SLATE)
    circle(830, y0 + 30, 40, SLATE)
    circle(920, y0 + 46, 34, SLATE)
    for rx in range(560, 1000, 34):
        line(rx, y0 + 66, rx - 12, y0 + 92, (160, 175, 195))
    # lightning bolt
    tri(800, y0 + 8, 782, y0 + 52, 806, y0 + 52, GOLD)
    tri(782, y0 + 52, 806, y0 + 52, 776, y0 + 92, GOLD)
    tri(776, y0 + 92, 806, y0 + 52, 818, y0 + 56, GOLD)
    draw_text(536, y0 + 106, "THANKSGIVING", 5, INK)
    draw_text(536, y0 + 142, "STORM", 6, RED)
    draw_text(536, y0 + 192, "NOREASTER LEAVES 1M", 3, INK)
    draw_text(536, y0 + 216, "WITHOUT POWER", 3, INK)
    draw_text(536, y0 + 240, "MACY'S PARADE POSTPONED", 3, INK)
    hline(0, 748, W, NAVY)


def draw_chip(x0, label1, label2, label3, icon):
    """One bottom chip: icon on top, up to three short label lines."""
    cx = x0 + 128
    icon(cx, 776)
    y = 852
    if label1:
        draw_text_center(cx, y, label1, 3, INK)
        y += 24
    if label2:
        draw_text_center(cx, y, label2, 3, INK)
        y += 24
    if label3:
        draw_text_center(cx, y, label3, 3, INK)
    vline(x0 + 256, 748, 200, NAVY)


def icon_ecb(cx, y):
    circle(cx, y + 26, 28, GOLD)
    circle(cx, y + 26, 28, GOLD)
    draw_text(cx - 10, y + 12, "E", 4, NAVY)


def icon_flame(cx, y):
    tri(cx - 24, y + 52, cx, y, cx + 24, y + 52, FLAME)
    tri(cx - 12, y + 52, cx, y + 18, cx + 12, y + 52, GOLD)
    rect(cx - 26, y + 52, 52, 4, RED)


def icon_cross(cx, y):
    rect(cx - 10, y + 2, 20, 52, RED)
    rect(cx - 26, y + 16, 52, 20, RED)


def icon_ballot(cx, y):
    rect(cx - 26, y + 8, 52, 44, CREAM)
    rect(cx - 26, y + 8, 52, 44, CREAM)
    for xx in (cx - 26, cx + 26):
        vline(xx, y + 8, 44, INK)
    hline(cx - 26, y + 8, 52, INK)
    hline(cx - 26, y + 52, 52, INK)
    rect(cx - 16, y + 12, 32, 6, INK)
    line(cx - 20, y + 34, cx - 6, y + 48, TEAL)
    line(cx - 6, y + 48, cx + 22, y + 18, TEAL)


def draw_bottom():
    rect(0, 748, W, 200, PAPER)
    draw_chip(0, "DE COS TO", "LEAD THE ECB", "", icon_ecb)
    draw_chip(256, "REFINERY HIT", "1 DEAD", "", icon_flame)
    draw_chip(512, "EBOLA", "12,021 CASES", "IN CONGO", icon_cross)
    draw_chip(768, "NZ HUNG", "PARLIAMENT", "1 SEAT SHORT", icon_ballot)
    draw_text_center(512, 958, "ALSO: BLACK FRIDAY SALES SURGE WORLDWIDE", 3, INK)
    rect(0, 988, W, 36, NAVY)
    draw_text_center(512, 998, "FRIDAY 27 NOVEMBER 2026 - THE WORLD IN ONE DAY", 3, WHITE)


def draw():
    rect(0, 0, W, H, PAPER)
    draw_masthead()
    draw_lead()
    draw_ukraine()
    draw_storm()
    draw_bottom()


# ---- PNG encoding (stdlib only) ------------------------------------------

def chunk(tag, data):
    return (struct.pack(">I", len(data)) + tag + data +
            struct.pack(">I", binascii.crc32(tag + data) & 0xFFFFFFFF))


def png_bytes():
    raw = bytearray()
    for y in range(H):
        raw.append(0)  # filter: none
        raw += buf[y * W * 3:(y + 1) * W * 3]
    ihdr = struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr) +
            chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b""))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    draw()
    data = png_bytes()
    path = os.path.join(out_dir, "entry.png")
    with open(path, "wb") as f:
        f.write(data)
    os.chmod(path, 0o644)


if __name__ == "__main__":
    main()
