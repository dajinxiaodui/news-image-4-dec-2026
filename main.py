#!/usr/bin/env python3
"""News image: one picture summing up Friday 4 December 2026's world news.

Pure standard library. Draws a newspaper front page with a 5x7 bitmap font
and flat vector shapes, then writes a PNG with zlib + struct.

Layout (1024 x 1024):
  masthead  -> FRIDAY 4 DECEMBER 2026
  lead      -> Strait of Hormuz standoff (Iran vows to break US oil blockade)
  row 2     -> Kim ends China visit | Kyiv mall strike | Nvidia chief grilled
  row 3     -> also today: Duterte trial, India bills, record El Nino, Nobel row
"""

import os
import struct
import zlib

W, H = 1024, 1024

PAPER = (246, 241, 227)
INK = (22, 22, 22)
NAVY = (22, 35, 63)
GOLD = (201, 162, 39)
RED = (178, 34, 34)
SEA = (38, 84, 124)
SEA_DARK = (24, 60, 94)
SKY = (183, 214, 232)
WHITE = (255, 255, 255)
GREY = (120, 120, 120)
LIGHT_GREY = (210, 210, 205)
GREEN = (18, 130, 60)
ORANGE = (224, 122, 26)
SMOKE = (96, 96, 96)
BODY = (60, 60, 60)

# ---------------------------------------------------------------- font ----
# 5x7 bitmap font, rows are 5-bit strings, '#' = on.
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
    '.': ("00000", "00000", "00000", "00000", "00000", "00000", "01100"),
    ',': ("00000", "00000", "00000", "00000", "00000", "00100", "01000"),
    ':': ("00000", "00100", "00000", "00000", "00000", "00100", "00000"),
    ';': ("00000", "00100", "00000", "00000", "00000", "00100", "01000"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '!': ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    '?': ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    '&': ("01100", "10010", "10100", "01000", "10101", "10010", "01101"),
    '%': ("11001", "11010", "00010", "00100", "01000", "01011", "10011"),
    '+': ("00000", "00100", "00100", "01110", "00100", "00100", "00000"),
    '=': ("00000", "00000", "01110", "00000", "01110", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    '*': ("00000", "10101", "01110", "10101", "00000", "00000", "00000"),
}


def text_width(text, scale):
    return len(text) * 6 * scale - scale


def draw_text(px, x, y, text, scale, color):
    """Draw uppercase ASCII text; returns width drawn."""
    cx = x
    for ch in text.upper():
        glyph = FONT.get(ch, FONT[' '])
        for row in range(7):
            bits = glyph[row]
            for col in range(5):
                if bits[col] == '1':
                    px_rect(px, cx + col * scale, y + row * scale,
                            scale, scale, color)
        cx += 6 * scale
    return cx - x - scale


def wrap_text(text, max_width, scale):
    words = text.split(' ')
    lines, cur = [], ''
    for w in words:
        trial = (cur + ' ' + w).strip()
        if text_width(trial, scale) <= max_width:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def draw_lines(px, x, y, lines, scale, color, gap=6):
    """Draw wrapped lines; returns the y just below the last line."""
    for line in lines:
        draw_text(px, x, y, line, scale, color)
        y += 7 * scale + gap
    return y - gap


# -------------------------------------------------------------- canvas ----
def new_canvas():
    return bytearray(PAPER * W * H)


def px_rect(px, x, y, w, h, color):
    x0, y0 = max(0, x), max(0, y)
    x1, y1 = min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0:
        return
    r, g, b = color
    for yy in range(y0, y1):
        base = (yy * W + x0) * 3
        for xx in range(x0, x1):
            i = base + (xx - x0) * 3
            px[i], px[i + 1], px[i + 2] = r, g, b


def px_circle(px, cx, cy, rad, color):
    r, g, b = color
    for yy in range(cy - rad, cy + rad + 1):
        for xx in range(cx - rad, cx + rad + 1):
            if 0 <= xx < W and 0 <= yy < H:
                if (xx - cx) ** 2 + (yy - cy) ** 2 <= rad * rad:
                    i = (yy * W + xx) * 3
                    px[i], px[i + 1], px[i + 2] = r, g, b


def px_poly(px, points, color):
    """Scanline fill of a simple polygon."""
    if len(points) < 3:
        return
    ys = [p[1] for p in points]
    for yy in range(max(0, min(ys)), min(H, max(ys) + 1)):
        xs = []
        n = len(points)
        for i in range(n):
            x1, y1 = points[i]
            x2, y2 = points[(i + 1) % n]
            if (y1 <= yy < y2) or (y2 <= yy < y1):
                t = (yy - y1) / (y2 - y1)
                xs.append(x1 + t * (x2 - x1))
        xs.sort()
        for j in range(0, len(xs) - 1, 2):
            px_rect(px, int(xs[j]), yy, max(1, int(xs[j + 1]) - int(xs[j])), 1, color)


def px_line(px, x0, y0, x1, y1, color, width=1):
    dx, dy = x1 - x0, y1 - y0
    steps = max(abs(dx), abs(dy), 1)
    for s in range(steps + 1):
        x = x0 + dx * s // steps
        y = y0 + dy * s // steps
        px_rect(px, x - width // 2, y - width // 2, width, width, color)


def card(px, x, y, w, h, fill=WHITE, border=INK, bw=2):
    px_rect(px, x, y, w, h, fill)
    px_rect(px, x, y, w, bw, border)
    px_rect(px, x, y + h - bw, w, bw, border)
    px_rect(px, x, y, bw, h, border)
    px_rect(px, x + w - bw, y, bw, h, border)


def kicker(px, x, y, label, color=RED, scale=2):
    draw_text(px, x, y, label, scale, color)


# -------------------------------------------------------------- scenes ----
def draw_hormuz(px, x, y, w, h):
    """Strait of Hormuz: sea, sun, oil tanker, warship, blockade buoys."""
    px_rect(px, x, y, w, h, SKY)
    px_circle(px, x + w - 70, y + 52, 32, ORANGE)          # low sun
    px_rect(px, x, y + h - 104, w, 104, SEA)               # sea
    px_rect(px, x, y + h - 104, w, 4, SEA_DARK)
    # waves
    for i in range(0, w, 46):
        px_line(px, x + i, y + h - 72, x + i + 26, y + h - 72, WHITE, 3)
        px_line(px, x + i + 12, y + h - 38, x + i + 38, y + h - 38, WHITE, 3)
    # oil tanker (left)
    tx, ty = x + 14, y + h - 102
    px_rect(px, tx, ty, 180, 32, (40, 40, 40))             # hull
    px_rect(px, tx + 6, ty - 24, 168, 24, (200, 60, 40))   # deck tanks
    px_rect(px, tx + 140, ty - 48, 22, 24, (200, 60, 40))  # funnel
    px_rect(px, tx + 144, ty - 54, 14, 6, INK)
    px_rect(px, tx + 8, ty + 8, 164, 4, GOLD)              # waterline stripe
    # blockade buoys between the ships
    for bx in (x + 212, x + 232):
        px_circle(px, bx, y + h - 62, 7, RED)
        px_rect(px, bx - 1, y + h - 74, 2, 6, RED)
    # warship (right)
    wx, wy = x + 252, y + h - 92
    px_poly(px, [(wx, wy + 28), (wx + 158, wy + 28), (wx + 142, wy + 2),
                 (wx + 52, wy + 2), (wx + 38, wy + 14), (wx, wy + 14)],
            (70, 74, 80))
    px_rect(px, wx + 82, wy - 24, 30, 26, (70, 74, 80))    # bridge
    px_line(px, wx + 97, wy - 48, wx + 97, wy - 24, (70, 74, 80), 4)
    px_rect(px, wx + 52, wy + 6, 8, 20, (70, 74, 80))
    px_circle(px, wx + 26, wy + 32, 3, RED)                # flag dot


def draw_kim_xi(px, x, y, w, h):
    """Two flags above two figures shaking hands (Beijing meeting)."""
    px_rect(px, x, y, w, h, SKY)
    # China flag (smaller, top left)
    fx, fy = x + 12, y + 8
    px_rect(px, fx, fy, 72, 44, (222, 41, 16))
    px_circle(px, fx + 16, fy + 12, 5, GOLD)
    px_circle(px, fx + 31, fy + 8, 2, GOLD)
    px_circle(px, fx + 37, fy + 16, 2, GOLD)
    px_circle(px, fx + 31, fy + 25, 2, GOLD)
    px_circle(px, fx + 22, fy + 29, 2, GOLD)
    # North Korea flag (top right)
    nx, ny = x + w - 84, y + 8
    px_rect(px, nx, ny, 72, 44, WHITE)
    px_rect(px, nx, ny + 6, 72, 9, (0, 44, 120))
    px_rect(px, nx, ny + 29, 72, 9, (0, 44, 120))
    px_rect(px, nx, ny + 15, 72, 14, (237, 28, 36))
    px_circle(px, nx + 18, ny + 22, 9, WHITE)
    px_circle(px, nx + 18, ny + 22, 5, (237, 28, 36))
    # ground line
    gy = y + h - 8
    px_rect(px, x, gy, w, 4, (150, 150, 140))
    # two figures shaking hands, standing below the flags
    hx = x + 78
    px_circle(px, hx, gy - 40, 11, NAVY)                   # head, left
    px_circle(px, x + w - 78, gy - 40, 11, RED)            # head, right
    px_poly(px, [(hx - 16, gy), (hx + 16, gy), (hx + 12, gy - 30),
                 (hx - 12, gy - 30)], NAVY)                # body, left
    px_poly(px, [(x + w - 94, gy), (x + w - 62, gy),
                 (x + w - 66, gy - 30), (x + w - 90, gy - 30)], RED)
    px_line(px, hx + 12, gy - 24, x + w // 2, gy - 14, NAVY, 4)   # arms
    px_line(px, x + w - 90, gy - 24, x + w // 2, gy - 14, RED, 4)
    px_circle(px, x + w // 2, gy - 14, 5, GOLD)            # handshake


def draw_kyiv(px, x, y, w, h):
    """Kyiv skyline at dusk, smoke and flame kept inside the panel."""
    px_rect(px, x, y, w, h, (232, 196, 150))               # dusk sky
    px_circle(px, x + w - 40, y + 26, 18, (245, 222, 170))
    street = y + h - 20
    # skyline: heights fit inside the panel
    heights = [44, 58, 38, 60, 48, 34, 54, 42]
    bx = x + 8
    bw = (w - 16) // len(heights)
    for i, hh in enumerate(heights):
        col = (52, 52, 58) if i != 3 else (40, 40, 46)
        px_rect(px, bx, street - hh, bw - 4, hh, col)
        for wy in range(street - hh + 8, street - 8, 16):
            px_rect(px, bx + 5, wy, 5, 6, GOLD)
        bx += bw
    px_rect(px, x, street, w, h - (street - y), (38, 38, 42))  # street
    # flame over the struck tower (4th building)
    sx = x + 8 + 3 * bw + (bw - 4) // 2
    top = street - heights[3]
    px_poly(px, [(sx - 12, top + 2), (sx, top - 16),
                 (sx + 12, top + 2)], ORANGE)
    px_poly(px, [(sx - 6, top + 2), (sx, top - 9),
                 (sx + 6, top + 2)], (245, 200, 40))
    # smoke puffs rising from the flame, inside the panel
    for (dx, dy, r) in ((0, -22, 8), (10, -30, 9), (-8, -36, 8)):
        px_circle(px, sx + dx, top + dy, r, SMOKE)


def draw_nvidia(px, x, y, w, h):
    """Small US Capitol dome above a green AI chip (Senate hearing)."""
    px_rect(px, x, y, w, h, (226, 232, 238))
    dx = x + w // 2
    # dome
    px_rect(px, dx - 48, y + 44, 96, 8, (178, 178, 172))
    px_rect(px, dx - 38, y + 28, 76, 16, (188, 188, 182))
    px_circle(px, dx, y + 30, 24, (192, 192, 186))
    px_rect(px, dx - 2, y + 4, 4, 8, (192, 192, 186))
    px_circle(px, dx, y + 4, 3, GOLD)
    for i in range(-2, 3):
        px_rect(px, dx + i * 16 - 3, y + 52, 6, 16, (168, 168, 162))
    # chip, lower half of the panel
    cx, cy = x + w // 2, y + h - 28
    half = 26
    for pin in range(-2, 3):
        px_rect(px, cx + pin * 14 - 2, cy - half - 9, 4, 9, INK)
        px_rect(px, cx + pin * 14 - 2, cy + half, 4, 9, INK)
        px_rect(px, cx - half - 9, cy + pin * 14 - 2, 9, 4, INK)
        px_rect(px, cx + half, cy + pin * 14 - 2, 9, 4, INK)
    px_rect(px, cx - half, cy - half, half * 2, half * 2, GREEN)
    px_rect(px, cx - half, cy - half, half * 2, 6, (14, 100, 48))
    px_rect(px, cx - 16, cy - 16, 32, 32, (20, 150, 70))
    draw_text(px, cx - 12, cy - 8, "AI", 2, WHITE)


# -------------------------------------------------------------- compose ---
def build():
    px = new_canvas()
    # outer frame
    px_rect(px, 0, 0, W, 6, NAVY)
    px_rect(px, 0, H - 6, W, 6, NAVY)
    px_rect(px, 0, 0, 6, H, NAVY)
    px_rect(px, W - 6, 0, 6, H, NAVY)

    # masthead
    px_rect(px, 6, 6, W - 12, 100, NAVY)
    draw_text(px, 6 + (W - 12 - text_width("THE WORLD IN ONE IMAGE", 2)) // 2,
              18, "THE WORLD IN ONE IMAGE", 2, GOLD)
    date = "FRIDAY 4 DECEMBER 2026"
    draw_text(px, 6 + (W - 12 - text_width(date, 4)) // 2, 48,
              date, 4, WHITE)
    px_rect(px, 6, 102, W - 12, 4, GOLD)

    # ---- lead story: Hormuz ----
    card(px, 16, 118, 992, 330)
    draw_hormuz(px, 560, 130, 436, 306)
    kicker(px, 32, 134, "STRAIT OF HORMUZ - LEAD STORY")
    y = draw_lines(px, 32, 168,
                   wrap_text("IRAN VOWS TO BREAK U.S. OIL BLOCKADE", 500, 4),
                   4, INK, gap=8)
    y = draw_lines(px, 32, y + 12,
                   wrap_text("Tehran defies the naval blockade on its oil "
                             "exports as the standoff in the Gulf deepens.",
                             500, 2), 2, BODY, gap=4)
    draw_lines(px, 32, y + 10,
               wrap_text("Washington holds the line at sea; oil and gas "
                         "prices climb on war fears.", 500, 2),
               2, BODY, gap=4)

    # ---- row 2: three stories ----
    row_y, row_h = 460, 268
    cols = [
        ("KIM ENDS CHINA VISIT",
         "Meets Xi in Beijing on first state visit in 44 years.",
         draw_kim_xi),
        ("KYIV MALL HIT",
         "Four killed as Russian strikes hit a Kyiv shopping mall.",
         draw_kyiv),
        ("NVIDIA CHIEF GRILLED",
         "Huang admits top AI chips were smuggled overseas.",
         draw_nvidia),
    ]
    for i, (head, sub, scene) in enumerate(cols):
        cx = 16 + i * 336
        card(px, cx, row_y, 320, row_h)
        scene(px, cx + 10, row_y + 10, 300, 128)
        head_y = row_y + 148
        end_y = draw_lines(px, cx + 12, head_y,
                           wrap_text(head, 296, 3), 3, INK, gap=4)
        draw_lines(px, cx + 12, end_y + 10,
                   wrap_text(sub, 296, 2), 2, BODY, gap=4)

    # ---- row 3: also today ----
    ay, ah = 740, 216
    card(px, 16, ay, 992, ah)
    draw_text(px, 32, ay + 12, "ALSO TODAY", 2, RED)
    px_rect(px, 32, ay + 34, 960, 2, LIGHT_GREY)
    items = [
        ("DUTERTE TRIAL", "Nobel laureate Maria Ressa testifies at The Hague."),
        ("INDIA", "Parliament passes women's reservation bills, 177-65."),
        ("RECORD EL NINO", "Strongest El Nino ever recorded set to peak, UN says."),
        ("NOBEL ROW", "Peace Prize chief ousted; Trump calls it political."),
    ]
    for i, (head, sub) in enumerate(items):
        ix = 32 + i * 244
        draw_text(px, ix, ay + 52, str(i + 1) + ".", 3, RED)
        end_y = draw_lines(px, ix, ay + 88, wrap_text(head, 224, 2),
                           2, INK, gap=4)
        draw_lines(px, ix, end_y + 10,
                   wrap_text(sub, 224, 2), 2, BODY, gap=4)

    # footer
    foot = "FRIDAY 4 DECEMBER 2026 - WORLD NEWS IN ONE IMAGE"
    draw_text(px, (W - text_width(foot, 2)) // 2, 976, foot, 2, NAVY)
    return px


# -------------------------------------------------------------- png ------
def write_png(px, path):
    raw = bytearray()
    for yy in range(H):
        raw.append(0)
        raw.extend(px[yy * W * 3:(yy + 1) * W * 3])
    comp = zlib.compress(bytes(raw), 9)

    def chunk(kind, data):
        c = struct.pack(">I", len(data)) + kind + data
        return c + struct.pack(">I", zlib.crc32(kind + data) & 0xFFFFFFFF)

    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
    png += chunk(b"IDAT", comp)
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)
    return len(png)


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    if not os.path.isdir(out_dir):
        out_dir = "."
    path = os.path.join(out_dir, "entry.png")
    px = build()
    size = write_png(px, path)
    print(f"wrote {path} ({size} bytes, {W}x{H})")


if __name__ == "__main__":
    main()
