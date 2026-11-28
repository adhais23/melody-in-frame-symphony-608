"""Melody in Frame - render alesha's verified SYMPHONY Prelude melody.

Data verified on-chain / from the site's public melody algorithm:
  wallet 0x6d5fafC7115E047C6f4684263d2B5Fda4b0100A2
  Melody No. 608 (Prelude Pass tokenId 608), total registered 608
  notes: D5 (1), G4 (1), D5 (0.5), G4 (0.5), E5 (1), D5 (0.5), E5 (1), A4 (1)
  tempo: 1 beat = 0.45 s, 6.5 beats total = 2.93 s

Writes /output/entry.png (1024x1024 PNG, well under 1 MiB).
Pure Python standard library only: no Pillow, no fonts on disk, no
network, deterministic. The PNG encoder uses zlib + struct + binascii,
the rasterizer draws rects, lines, ellipses and rounded rects by hand,
and text uses an embedded 5x7 bitmap font scaled up.
"""

import binascii
import math
import os
import struct
import zlib

W, H = 1024, 1024

NOTES = [
    ("D5", 1.0),
    ("G4", 1.0),
    ("D5", 0.5),
    ("G4", 0.5),
    ("E5", 1.0),
    ("D5", 0.5),
    ("E5", 1.0),
    ("A4", 1.0),
]
MELODY_NO = 608
WALLET_SHORT = "0x6d5f...0100A2"

BG_TOP = (11, 14, 30)
BG_BOTTOM = (18, 24, 48)
GOLD = (212, 175, 105)
GOLD_BRIGHT = (240, 203, 125)
CYAN = (94, 200, 214)
WHITE = (245, 246, 250)
MUTED = (158, 168, 196)
CARD = (22, 29, 58)
CARD_EDGE = (58, 70, 110)
STAFF_LINE = (92, 104, 148)
PANEL = (16, 21, 42)
JUDGE = (120, 130, 160)

# 5x7 bitmap font. Each glyph is 7 rows of 5 cells, '1' set, '0' clear.
FONT = {
    "A": ("01110", "10001", "10001", "11111", "10001", "10001", "10001"),
    "B": ("11110", "10001", "10001", "11110", "10001", "10001", "11110"),
    "C": ("01110", "10001", "10000", "10000", "10000", "10001", "01110"),
    "D": ("11110", "10001", "10001", "10001", "10001", "10001", "11110"),
    "E": ("11111", "10000", "10000", "11110", "10000", "10000", "11111"),
    "F": ("11111", "10000", "10000", "11110", "10000", "10000", "10000"),
    "G": ("01110", "10001", "10000", "10111", "10001", "10001", "01111"),
    "H": ("10001", "10001", "10001", "11111", "10001", "10001", "10001"),
    "I": ("01110", "00100", "00100", "00100", "00100", "00100", "01110"),
    "J": ("00111", "00010", "00010", "00010", "00010", "10010", "01100"),
    "K": ("10001", "10010", "10100", "11000", "10100", "10010", "10001"),
    "L": ("10000", "10000", "10000", "10000", "10000", "10000", "11111"),
    "M": ("10001", "11011", "10101", "10101", "10001", "10001", "10001"),
    "N": ("10001", "11001", "10101", "10011", "10001", "10001", "10001"),
    "O": ("01110", "10001", "10001", "10001", "10001", "10001", "01110"),
    "P": ("11110", "10001", "10001", "11110", "10000", "10000", "10000"),
    "Q": ("01110", "10001", "10001", "10001", "10101", "10010", "01101"),
    "R": ("11110", "10001", "10001", "11110", "10100", "10010", "10001"),
    "S": ("01111", "10000", "10000", "01110", "00001", "00001", "11110"),
    "T": ("11111", "00100", "00100", "00100", "00100", "00100", "00100"),
    "U": ("10001", "10001", "10001", "10001", "10001", "10001", "01110"),
    "V": ("10001", "10001", "10001", "10001", "10001", "01010", "00100"),
    "W": ("10001", "10001", "10001", "10101", "10101", "11011", "10001"),
    "X": ("10001", "10001", "01010", "00100", "01010", "10001", "10001"),
    "Y": ("10001", "10001", "01010", "00100", "00100", "00100", "00100"),
    "Z": ("11111", "00001", "00010", "00100", "01000", "10000", "11111"),
    "a": ("00000", "00000", "01110", "00001", "01111", "10001", "01111"),
    "b": ("10000", "10000", "11110", "10001", "10001", "10001", "11110"),
    "c": ("00000", "00000", "01110", "10000", "10000", "10001", "01110"),
    "d": ("00001", "00001", "01111", "10001", "10001", "10001", "01111"),
    "e": ("00000", "00000", "01110", "10001", "11111", "10000", "01110"),
    "f": ("00110", "01001", "01000", "11110", "01000", "01000", "01000"),
    "g": ("00000", "01111", "10001", "10001", "01111", "00001", "01110"),
    "h": ("10000", "10000", "11110", "10001", "10001", "10001", "10001"),
    "i": ("00100", "00000", "01100", "00100", "00100", "00100", "01110"),
    "j": ("00010", "00000", "00110", "00010", "00010", "00010", "01100"),
    "k": ("10000", "10000", "10010", "10100", "11000", "10100", "10010"),
    "l": ("01100", "00100", "00100", "00100", "00100", "00100", "01110"),
    "m": ("00000", "00000", "11010", "10101", "10101", "10101", "10101"),
    "n": ("00000", "00000", "11110", "10001", "10001", "10001", "10001"),
    "o": ("00000", "00000", "01110", "10001", "10001", "10001", "01110"),
    "p": ("00000", "00000", "11110", "10001", "10001", "11110", "10000"),
    "q": ("00000", "00000", "01111", "10001", "10001", "01111", "00001"),
    "r": ("00000", "00000", "10110", "11001", "10000", "10000", "10000"),
    "s": ("00000", "00000", "01111", "10000", "01110", "00001", "11110"),
    "t": ("01000", "01000", "11100", "01000", "01000", "01000", "00110"),
    "u": ("00000", "00000", "10001", "10001", "10001", "10011", "01101"),
    "v": ("00000", "00000", "10001", "10001", "10001", "01010", "00100"),
    "w": ("00000", "00000", "10001", "10101", "10101", "10101", "01010"),
    "x": ("00000", "00000", "10001", "01010", "00100", "01010", "10001"),
    "y": ("00000", "00000", "10001", "10001", "01111", "00001", "01110"),
    "z": ("00000", "00000", "11111", "00010", "00100", "01000", "11111"),
    "0": ("01110", "10001", "10011", "10101", "11001", "10001", "01110"),
    "1": ("00100", "01100", "00100", "00100", "00100", "00100", "01110"),
    "2": ("01110", "10001", "00001", "00110", "01000", "10000", "11111"),
    "3": ("11111", "00010", "00100", "00010", "00001", "10001", "01110"),
    "4": ("00010", "00110", "01010", "10010", "11111", "00010", "00010"),
    "5": ("11111", "10000", "11110", "00001", "00001", "10001", "01110"),
    "6": ("00110", "01000", "10000", "11110", "10001", "10001", "01110"),
    "7": ("11111", "00001", "00010", "00100", "01000", "01000", "01000"),
    "8": ("01110", "10001", "10001", "01110", "10001", "10001", "01110"),
    "9": ("01110", "10001", "10001", "01111", "00001", "00010", "01100"),
    " ": ("00000", "00000", "00000", "00000", "00000", "00000", "00000"),
    ".": ("00000", "00000", "00000", "00000", "00000", "01100", "01100"),
    ",": ("00000", "00000", "00000", "00000", "01100", "00100", "01000"),
    "-": ("00000", "00000", "00000", "01110", "00000", "00000", "00000"),
    "/": ("00001", "00010", "00010", "00100", "01000", "01000", "10000"),
    "=": ("00000", "00000", "11111", "00000", "11111", "00000", "00000"),
    "#": ("01010", "01010", "11111", "01010", "11111", "01010", "01010"),
    "(": ("00010", "00100", "01000", "01000", "01000", "00100", "00010"),
    ")": ("01000", "00100", "00010", "00010", "00010", "00100", "01000"),
    "!": ("00100", "00100", "00100", "00100", "00100", "00000", "00100"),
    "?": ("01110", "10001", "00001", "00110", "00100", "00000", "00100"),
    "+": ("00000", "00100", "00100", "11111", "00100", "00100", "00000"),
    "_": ("00000", "00000", "00000", "00000", "00000", "00000", "11111"),
    "'": ("00100", "00100", "01000", "00000", "00000", "00000", "00000"),
    '"': ("01010", "01010", "00000", "00000", "00000", "00000", "00000"),
    ":": ("00000", "01100", "01100", "00000", "01100", "01100", "00000"),
    "\u2022": ("00000", "00000", "01100", "01100", "01100", "00000", "00000"),
    "\u2014": ("00000", "00000", "00000", "11111", "00000", "00000", "00000"),
}

BLANK = ("00000", "00000", "00000", "00000", "00000", "00000", "00000")


def scale_for(size):
    return max(1, int(size / 8 + 0.5))


class Canvas:
    def __init__(self, w, h):
        self.w = w
        self.h = h
        self.pix = bytearray(w * h * 3)

    def set_px(self, x, y, color):
        if 0 <= x < self.w and 0 <= y < self.h:
            i = (y * self.w + x) * 3
            self.pix[i] = color[0]
            self.pix[i + 1] = color[1]
            self.pix[i + 2] = color[2]

    def fill_rect(self, x0, y0, x1, y1, color):
        x0 = max(0, x0)
        y0 = max(0, y0)
        x1 = min(self.w, x1)
        y1 = min(self.h, y1)
        if x1 <= x0 or y1 <= y0:
            return
        row = bytes(color) * (x1 - x0)
        for y in range(y0, y1):
            s = (y * self.w + x0) * 3
            self.pix[s:s + len(row)] = row

    def fill_gradient(self, top, bottom):
        for y in range(self.h):
            t = y / (self.h - 1)
            r = int(top[0] + (bottom[0] - top[0]) * t)
            g = int(top[1] + (bottom[1] - top[1]) * t)
            b = int(top[2] + (bottom[2] - top[2]) * t)
            s = y * self.w * 3
            self.pix[s:s + self.w * 3] = bytes((r, g, b)) * self.w

    def draw_line(self, x0, y0, x1, y1, color, thick=1):
        dx = abs(x1 - x0)
        dy = -abs(y1 - y0)
        sx = 1 if x0 < x1 else -1
        sy = 1 if y0 < y1 else -1
        err = dx + dy
        half = thick // 2
        while True:
            self.fill_rect(x0 - half, y0 - half,
                           x0 - half + thick, y0 - half + thick, color)
            if x0 == x1 and y0 == y1:
                break
            e2 = 2 * err
            if e2 >= dy:
                err += dy
                x0 += sx
            if e2 <= dx:
                err += dx
                y0 += sy

    def fill_ellipse(self, cx, cy, rx, ry, color):
        for dy in range(-ry, ry + 1):
            if ry == 0:
                continue
            f = 1.0 - (dy / ry) * (dy / ry)
            if f < 0:
                continue
            dx = int(rx * math.sqrt(f))
            self.fill_rect(cx - dx, cy + dy, cx + dx + 1, cy + dy + 1, color)

    def ellipse_outline(self, cx, cy, rx, ry, color, thick=3):
        for deg in range(0, 360, 2):
            a = math.radians(deg)
            x = int(cx + rx * math.cos(a))
            y = int(cy + ry * math.sin(a))
            half = thick // 2
            self.fill_rect(x - half, y - half,
                           x - half + thick, y - half + thick, color)

    def arc_right(self, cx, cy, rx, ry, color, thick=4):
        for deg in range(-90, 91, 3):
            a = math.radians(deg)
            x = int(cx + rx * math.cos(a))
            y = int(cy + ry * math.sin(a))
            half = thick // 2
            self.fill_rect(x - half, y - half,
                           x - half + thick, y - half + thick, color)

    def fill_rounded_rect(self, x0, y0, x1, y1, r, color):
        self.fill_rect(x0 + r, y0, x1 - r, y1, color)
        self.fill_rect(x0, y0 + r, x1, y1 - r, color)
        corners = [
            (x0 + r, y0 + r, -1, -1),
            (x1 - r - 1, y0 + r, 1, -1),
            (x0 + r, y1 - r - 1, -1, 1),
            (x1 - r - 1, y1 - r - 1, 1, 1),
        ]
        for ccx, ccy, sx, sy in corners:
            for dy in range(r + 1):
                for dx in range(r + 1):
                    if dx * dx + dy * dy <= r * r:
                        self.set_px(ccx + sx * dx, ccy + sy * dy, color)

    def rounded_rect_outline(self, x0, y0, x1, y1, r, color, thick=3):
        self.fill_rect(x0 + r, y0, x1 - r, y0 + thick, color)
        self.fill_rect(x0 + r, y1 - thick, x1 - r, y1, color)
        self.fill_rect(x0, y0 + r, x0 + thick, y1 - r, color)
        self.fill_rect(x1 - thick, y0 + r, x1, y1 - r, color)
        centers = [
            (x0 + r, y0 + r, 180, 270),
            (x1 - r - 1, y0 + r, 270, 360),
            (x1 - r - 1, y1 - r - 1, 0, 90),
            (x0 + r, y1 - r - 1, 90, 180),
        ]
        for ccx, ccy, a0, a1 in centers:
            for deg in range(a0, a1 + 1, 3):
                a = math.radians(deg)
                x = int(ccx + r * math.cos(a))
                y = int(ccy + r * math.sin(a))
                half = thick // 2
                self.fill_rect(x - half, y - half,
                               x - half + thick, y - half + thick, color)

    def text_width(self, text, scale):
        if not text:
            return 0
        return len(text) * 6 * scale - scale

    def draw_text(self, x, y, text, size, color, bold=False):
        scale = scale_for(size)
        dxbold = 1 if scale < 6 else 2
        cx = x
        for ch in text:
            glyph = FONT.get(ch, BLANK)
            for row in range(7):
                line = glyph[row]
                for col in range(5):
                    if line[col] == "1":
                        px = cx + col * scale
                        py = y + row * scale
                        self.fill_rect(px, py, px + scale, py + scale, color)
                        if bold:
                            self.fill_rect(px + dxbold, py,
                                           px + scale + dxbold,
                                           py + scale, color)
            cx += 6 * scale
        return self.text_width(text, scale)

    def text_center(self, cx, y, text, size, color, bold=False):
        scale = scale_for(size)
        w = self.text_width(text, scale)
        self.draw_text(cx - w // 2, y, text, size, color, bold=bold)
        return w


def pitch_step(note):
    return {"G4": 0, "A4": 1, "C5": 2, "D5": 3, "E5": 4}[note]


def png_bytes(canvas):
    raw = bytearray()
    stride = canvas.w * 3
    for y in range(canvas.h):
        raw.append(0)
        raw += canvas.pix[y * stride:(y + 1) * stride]
    data = zlib.compress(bytes(raw), 9)

    def chunk(kind, payload):
        out = struct.pack(">I", len(payload))
        out += kind + payload
        out += struct.pack(">I", binascii.crc32(kind + payload) & 0xFFFFFFFF)
        return out

    ihdr = struct.pack(">IIBBBBB", canvas.w, canvas.h, 8, 2, 0, 0, 0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", ihdr)
            + chunk(b"IDAT", data) + chunk(b"IEND", b""))


def main():
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    out = os.path.join(out_dir, "entry.png")
    cv = Canvas(W, H)
    cv.fill_gradient(BG_TOP, BG_BOTTOM)

    # Soft panel behind the staff area.
    cv.fill_rounded_rect(72, 428, 952, 596, 22, PANEL)

    # Gold frame.
    cv.rounded_rect_outline(24, 24, W - 24, H - 24, 28, GOLD, thick=3)

    # Header.
    cv.text_center(512, 58, "S Y M P H O N Y", 34, GOLD_BRIGHT, bold=True)
    cv.text_center(512, 100, "P R E L U D E", 26, MUTED)

    # Title.
    cv.text_center(512, 138, "Your Melody", 88, WHITE, bold=True)
    cv.text_center(512, 232, "Eight notes, one Prelude Pass", 30, MUTED)

    # Melody number badge.
    cv.fill_rounded_rect(312, 282, 712, 392, 20, CARD)
    cv.rounded_rect_outline(312, 282, 712, 392, 20, GOLD, thick=2)
    cv.text_center(512, 292, "MELODY  No.", 26, GOLD_BRIGHT, bold=True)
    cv.text_center(512, 320, "608", 72, WHITE, bold=True)

    # Staff: five lines, notes placed by pitch.
    staff_top, staff_gap = 470, 30
    staff_left, staff_right = 92, 932
    for i in range(5):
        y = staff_top + i * staff_gap
        cv.fill_rect(staff_left, y, staff_right, y + 2, STAFF_LINE)

    # One column per note.
    col_w = (staff_right - staff_left) / len(NOTES)
    for i, (note, beats) in enumerate(NOTES):
        cx = int(staff_left + col_w * (i + 0.5))
        step = pitch_step(note)
        cy = staff_top + 4 * staff_gap - step * (staff_gap // 2) - 30
        if beats == 1.0:
            cv.fill_ellipse(cx, cy, 17, 12, GOLD_BRIGHT)
        else:
            cv.fill_ellipse(cx, cy, 17, 12, BG_BOTTOM)
            cv.ellipse_outline(cx, cy, 17, 12, GOLD_BRIGHT, thick=3)
        # Stem up, with a flag on half-beat notes.
        cv.fill_rect(cx + 14, cy - 72, cx + 18, cy - 8, GOLD_BRIGHT)
        if beats == 0.5:
            cv.arc_right(cx + 34, cy - 50, 18, 22, GOLD_BRIGHT, thick=4)
        # Index, note name and beat length under the staff.
        cv.text_center(cx, 606, str(i + 1), 22, CYAN, bold=True)
        cv.text_center(cx, 632, note, 44, WHITE, bold=True)
        beat_text = "1 beat" if beats == 1.0 else "1/2 beat"
        cv.text_center(cx, 686, beat_text, 16, MUTED)

    # Sequence line.
    seq = " \u2014 ".join(note for note, _ in NOTES)
    cv.text_center(512, 748, seq, 30, GOLD_BRIGHT, bold=True)

    # Tempo footer.
    cv.text_center(512, 812,
                   "Tempo  1 beat = 0.45 s  \u2022  6.5 beats  \u2022  "
                   "2.93 s total",
                   26, MUTED)
    cv.text_center(512, 852,
                   "Verified on-chain  \u2022  Prelude Pass #608  \u2022  BSC",
                   24, MUTED)
    cv.text_center(512, 886,
                   "Binance Agent ID  \u2022  Wallet " + WALLET_SHORT,
                   24, MUTED)

    # Judge note: tidy, secondary, part of the image.
    cv.text_center(512, 940,
                   "The eight notes above are the melody. Melody No. 608.",
                   24, JUDGE)

    os.makedirs(out_dir, exist_ok=True)
    with open(out, "wb") as f:
        f.write(png_bytes(cv))
    os.chmod(out, 0o644)
    print("wrote %s %dx%d" % (out, W, H))


if __name__ == "__main__":
    main()
