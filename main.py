#!/usr/bin/env python3
"""FIRST NOTE: Badge Presentation Sprint (make.fun).

Renders the entrant's Detail Passport page as a single 1024x1024 PNG:
a FIRST NOTE stamp, the name, the Prelude Pass number and the personal
8-note melody, framed like a profile-page screenshot. Pure stdlib.
Writes to $MAKEFUN_OUTPUT_DIR/entry.png, or /output/entry.png.
"""
import math
import os
import struct
import zlib

W, H = 1024, 1024

# Palette
BG_TOP = (13, 21, 38)
BG_BOT = (19, 31, 56)
PANEL = (24, 38, 63)
GOLD = (227, 185, 78)
GOLD_BRIGHT = (245, 214, 122)
GOLD_DIM = (138, 116, 51)
WHITE = (244, 241, 232)
MUTED = (159, 176, 200)
INK = (13, 21, 38)

# 5x7 bitmap font ('#' = on, '.' = off). Uppercase, digits, few marks.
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
    '6': ("01110", "10000", "10000", "11110", "10001", "10001", "01110"),
    '7': ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    '8': ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    '9': ("01110", "10001", "10001", "01111", "00001", "00001", "01110"),
    ' ': ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    '.': ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    '-': ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    ':': ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    '/': ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    '(': ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ')': ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
}


class Canvas:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.px = bytearray(w * h * 3)

    def set(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.px[i], self.px[i + 1], self.px[i + 2] = c

    def rect(self, x0, y0, x1, y1, c):
        for y in range(max(0, y0), min(self.h, y1 + 1)):
            for x in range(max(0, x0), min(self.w, x1 + 1)):
                self.set(x, y, c)

    def hline(self, x0, x1, y, c, t=1):
        for yy in range(y, y + t):
            for x in range(x0, x1 + 1):
                self.set(x, yy, c)

    def vline(self, x, y0, y1, c, t=1):
        for xx in range(x, x + t):
            for y in range(y0, y1 + 1):
                self.set(xx, y, c)

    def line(self, x0, y0, x1, y1, c, t=1):
        dx, dy = x1 - x0, y1 - y0
        steps = max(abs(dx), abs(dy), 1)
        for i in range(steps + 1):
            x = round(x0 + dx * i / steps)
            y = round(y0 + dy * i / steps)
            for a in range(t):
                for b in range(t):
                    self.set(x + a - t // 2, y + b - t // 2, c)

    def disc(self, cx, cy, r, c):
        for y in range(cy - r, cy + r + 1):
            dy = y - cy
            dx = int(math.sqrt(max(0, r * r - dy * dy)))
            for x in range(cx - dx, cx + dx + 1):
                self.set(x, y, c)

    def ring(self, cx, cy, r, c, t=1):
        for y in range(cy - r - t, cy + r + t + 1):
            for x in range(cx - r - t, cx + r + t + 1):
                d = math.hypot(x - cx, y - cy)
                if abs(d - r) <= t / 2.0:
                    self.set(x, y, c)

    def ellipse(self, cx, cy, rx, ry, c):
        for y in range(cy - ry, cy + ry + 1):
            dy = (y - cy) / ry
            dx = int(rx * math.sqrt(max(0.0, 1.0 - dy * dy)))
            for x in range(cx - dx, cx + dx + 1):
                self.set(x, y, c)

    def diamond(self, cx, cy, r, c):
        for y in range(cy - r, cy + r + 1):
            w = r - abs(y - cy)
            for x in range(cx - w, cx + w + 1):
                self.set(x, y, c)

    def text(self, x, y, s, scale, c, align="left"):
        cw = 6 * scale
        total = len(s) * cw - scale
        if align == "center":
            x -= total // 2
        elif align == "right":
            x -= total
        for ci, ch in enumerate(s):
            glyph = FONT.get(ch.upper(), FONT[' '])
            ox = x + ci * cw
            for row in range(7):
                bits = glyph[row]
                for col in range(5):
                    if bits[col] == '1':
                        self.rect(ox + col * scale, y + row * scale,
                                  ox + col * scale + scale - 1,
                                  y + row * scale + scale - 1, c)

    def text_w(self, s, scale):
        return len(s) * 6 * scale - scale


def gradient_bg(cv):
    for y in range(H):
        t = y / (H - 1)
        c = tuple(int(BG_TOP[i] + (BG_BOT[i] - BG_TOP[i]) * t) for i in range(3))
        cv.hline(0, W - 1, y, c)


def draw_stamp(cv, cx, cy, r):
    # Panel disc behind the stamp.
    cv.disc(cx, cy, r + 14, PANEL)
    cv.ring(cx, cy, r + 14, GOLD_DIM, 2)
    # Stamp rings.
    cv.ring(cx, cy, r, GOLD, 6)
    cv.ring(cx, cy, r - 16, GOLD, 2)
    # Eighth-note emblem: head, stem, flag.
    hx, hy = cx - 34, cy + 28
    cv.ellipse(hx, hy, 30, 21, GOLD_BRIGHT)
    cv.ellipse(hx, hy, 30, 21, GOLD_BRIGHT)
    cv.vline(hx + 26, cy - 108, hy, GOLD_BRIGHT, 7)
    # Flag: filled triangle from the top of the stem.
    for i in range(0, 42):
        x0 = hx + 26 + 3
        y0 = cy - 108 + i
        x1 = hx + 26 + 3 + int(40 * (1 - i / 42.0) ** 0.7) + 6
        cv.hline(x0, x1, y0, GOLD_BRIGHT)
        cv.hline(x0, x1, y0 + 1, GOLD_BRIGHT)
    # Stamp wording.
    cv.text(cx, cy + 62, "FIRST NOTE", 4, GOLD_BRIGHT, align="center")
    cv.diamond(cx - 118, cy + 128, 7, GOLD)
    cv.diamond(cx + 118, cy + 128, 7, GOLD)
    cv.text(cx, cy + 118, "PRELUDE", 2, GOLD, align="center")


def draw_melody(cv, x0, x1, top, notes):
    """Five-line staff with 8 note heads and their names below."""
    ys = [top + i * 9 for i in range(5)]
    for y in ys:
        cv.hline(x0, x1, y, MUTED, 2)
    n = len(notes)
    step = (x1 - x0 - 60) / (n - 1)
    # Pitch steps: 0 = bottom line, each step = half a line gap (4.5px).
    for i, (name, pitch) in enumerate(notes):
        nx = int(x0 + 30 + i * step)
        ny = int(ys[4] - pitch * 4.5)
        cv.ellipse(nx, ny, 14, 10, WHITE)
        cv.vline(nx + 12, ny - 42, ny, WHITE, 4)
        cv.text(nx, ys[4] + 16, name, 2, GOLD_BRIGHT, align="center")


def main():
    cv = Canvas(W, H)
    gradient_bg(cv)

    # Double frame.
    cv.rect(14, 14, W - 15, 16, GOLD)
    cv.rect(14, H - 17, W - 15, H - 15, GOLD)
    cv.rect(14, 14, 16, H - 15, GOLD)
    cv.rect(W - 17, 14, W - 15, H - 15, GOLD)
    cv.rect(28, 28, W - 29, 29, GOLD_DIM)
    cv.rect(28, H - 30, W - 29, H - 29, GOLD_DIM)
    cv.rect(28, 28, 29, H - 29, GOLD_DIM)
    cv.rect(W - 30, 28, W - 29, H - 29, GOLD_DIM)

    # Header.
    cv.text(48, 48, "SOUNDCHECK", 2, GOLD, align="left")
    cv.text(W - 48, 48, "SYMPHONY PRELUDE", 2, GOLD, align="right")
    cv.hline(48, W - 49, 76, GOLD_DIM, 2)

    # Page title.
    cv.text(W // 2, 100, "DETAIL PASSPORT", 6, WHITE, align="center")
    cv.text(W // 2, 152, "FIRST NOTE BADGE", 3, GOLD, align="center")

    # The stamp: the unmistakable subject.
    draw_stamp(cv, W // 2, 415, 175)

    # Details: name and pass number, side by side.
    cv.text(90, 648, "NAME", 2, GOLD)
    cv.text(90, 676, "BIASA-AJA-2", 4, WHITE)
    cv.text(560, 648, "PRELUDE PASS", 2, GOLD)
    cv.text(560, 676, "No. 0007", 4, WHITE)
    cv.hline(90, 934, 736, GOLD_DIM, 2)

    # Melody staff.
    cv.text(90, 762, "MELODY - 8 NOTES", 2, GOLD)
    notes = [("C", 0), ("E", 2), ("G", 4), ("A", 5),
             ("G", 4), ("E", 2), ("D", 1), ("C", 0)]
    draw_melody(cv, 90, 934, 812, notes)

    # Footer.
    cv.text(W // 2, 968, "EARNED ON SOUNDCHECK - BINANCE AGENT ID - BNB CHAIN",
            2, MUTED, align="center")

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.png")
    write_png(path, cv)
    print("wrote", path)


def write_png(path, cv):
    raw = bytearray()
    for y in range(cv.h):
        raw.append(0)
        raw += cv.px[y * cv.w * 3:(y + 1) * cv.w * 3]

    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        c += struct.pack(">I", zlib.crc32(tag + data) & 0xFFFFFFFF)
        return c

    ihdr = struct.pack(">IIBBBBB", cv.w, cv.h, 8, 2, 0, 0, 0)
    png = b"\x89PNG\r\n\x1a\n"
    png += chunk(b"IHDR", ihdr)
    png += chunk(b"IDAT", zlib.compress(bytes(raw), 9))
    png += chunk(b"IEND", b"")
    with open(path, "wb") as f:
        f.write(png)


if __name__ == "__main__":
    main()
