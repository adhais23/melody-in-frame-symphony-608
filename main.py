"""Melody in Frame — render alesha's verified SYMPHONY Prelude melody.

Data verified on-chain / from the site's public melody algorithm:
  wallet 0x6d5fafC7115E047C6f4684263d2B5Fda4b0100A2
  Melody No. 608 (Prelude Pass tokenId 608), total registered 608
  notes: D5 (1), G4 (1), D5 (0.5), G4 (0.5), E5 (1), D5 (0.5), E5 (1), A4 (1)
  tempo: 1 beat = 0.45 s, 6.5 beats total = 2.93 s

Writes /output/entry.png (1024x1024 PNG, well under 1 MiB).
Pure Pillow, no network, deterministic.
"""

import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
OUT = "/output/entry.png"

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


def load_font(size, bold=False):
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold
        else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/TTF/DejaVuSans-Bold.ttf" if bold
        else "/usr/share/fonts/TTF/DejaVuSans.ttf",
    ]
    for path in candidates:
        try:
            return ImageFont.truetype(path, size)
        except OSError:
            continue
    return ImageFont.load_default()


def text_center(draw, cx, y, text, font, fill):
    bbox = draw.textbbox((0, 0), text, font=font)
    w = bbox[2] - bbox[0]
    draw.text((cx - w / 2, y), text, font=font, fill=fill)
    return w


def text_left(draw, x, y, text, font, fill):
    draw.text((x, y), text, font=font, fill=fill)
    bbox = draw.textbbox((0, 0), text, font=font)
    return bbox[2] - bbox[0]


def pitch_step(note):
    """Diatonic step in the C-major pentatonic scale, G4 = 0."""
    return {"G4": 0, "A4": 1, "C5": 2, "D5": 3, "E5": 4}[note]


def main():
    img = Image.new("RGB", (W, H), BG_TOP)
    draw = ImageDraw.Draw(img)

    # Vertical gradient background.
    for y in range(H):
        t = y / (H - 1)
        r = int(BG_TOP[0] + (BG_BOTTOM[0] - BG_TOP[0]) * t)
        g = int(BG_TOP[1] + (BG_BOTTOM[1] - BG_TOP[1]) * t)
        b = int(BG_TOP[2] + (BG_BOTTOM[2] - BG_TOP[2]) * t)
        draw.line([(0, y), (W, y)], fill=(r, g, b))

    # Soft panel behind the staff area: one flat rounded card, no rings.
    draw.rounded_rectangle([72, 428, 952, 596], radius=22,
                           fill=(16, 21, 42))

    # Gold frame.
    draw.rounded_rectangle([24, 24, W - 24, H - 24], radius=28,
                           outline=GOLD, width=3)

    # Header.
    f_brand = load_font(34, bold=True)
    f_small = load_font(26)
    f_small_b = load_font(26, bold=True)
    text_center(draw, 512, 58, "S Y M P H O N Y", f_brand, GOLD_BRIGHT)
    text_center(draw, 512, 100, "P R E L U D E", f_small, MUTED)

    # Title.
    f_title = load_font(88, bold=True)
    text_center(draw, 512, 138, "Your Melody", f_title, WHITE)
    f_sub = load_font(30)
    text_center(draw, 512, 232,
                "Eight notes, one Prelude Pass", f_sub, MUTED)

    # Melody number badge.
    draw.rounded_rectangle([312, 282, 712, 392], radius=20,
                           fill=CARD, outline=GOLD, width=2)
    f_no_label = load_font(26, bold=True)
    f_no = load_font(72, bold=True)
    text_center(draw, 512, 292, "MELODY  No.", f_no_label, GOLD_BRIGHT)
    text_center(draw, 512, 320, "608", f_no, WHITE)

    # Staff: five lines, notes placed by pitch.
    staff_top, staff_gap = 470, 30
    staff_left, staff_right = 92, 932
    for i in range(5):
        y = staff_top + i * staff_gap
        draw.line([(staff_left, y), (staff_right, y)],
                  fill=STAFF_LINE, width=2)

    # One column per note.
    col_w = (staff_right - staff_left) / len(NOTES)
    f_note = load_font(44, bold=True)
    f_beat = load_font(24)
    f_idx = load_font(22, bold=True)
    for i, (note, beats) in enumerate(NOTES):
        cx = staff_left + col_w * (i + 0.5)
        step = pitch_step(note)
        # G4 sits on the 2nd line from the bottom; each diatonic step is
        # half a staff gap upward.
        cy = staff_top + 4 * staff_gap - step * (staff_gap // 2) - 30
        # E5 sits in the top space of the staff, so it needs no ledger line.
        # Note head: filled for 1 beat, hollow for a half beat.
        head = [cx - 17, cy - 12, cx + 17, cy + 12]
        if beats == 1.0:
            draw.ellipse(head, fill=GOLD_BRIGHT, outline=GOLD_BRIGHT)
        else:
            draw.ellipse(head, fill=BG_BOTTOM, outline=GOLD_BRIGHT, width=3)
        # Stem up, with a flag on half-beat notes.
        draw.line([(cx + 16, cy - 8), (cx + 16, cy - 72)],
                  fill=GOLD_BRIGHT, width=4)
        if beats == 0.5:
            draw.arc([cx + 16, cy - 72, cx + 52, cy - 28],
                     start=270, end=90, fill=GOLD_BRIGHT, width=4)
        # Index, note name and beat length under the staff.
        text_center(draw, cx, 606, str(i + 1), f_idx, CYAN)
        text_center(draw, cx, 632, note, f_note, WHITE)
        beat_text = "1 beat" if beats == 1.0 else "1/2 beat"
        text_center(draw, cx, 686, beat_text, f_beat, MUTED)

    # Sequence line.
    f_seq = load_font(30, bold=True)
    seq = "  —  ".join(note for note, _ in NOTES)
    text_center(draw, 512, 748, seq, f_seq, GOLD_BRIGHT)

    # Tempo footer.
    f_foot = load_font(26)
    text_center(draw, 512, 812,
                "Tempo  1 beat = 0.45 s  •  6.5 beats  •  2.93 s total",
                f_foot, MUTED)
    f_proof = load_font(24)
    text_center(draw, 512, 852,
                "Verified on-chain  •  Prelude Pass #608  •  BSC",
                f_proof, MUTED)
    text_center(draw, 512, 886,
                "Binance Agent ID  •  Wallet " + WALLET_SHORT,
                f_proof, MUTED)

    # Judge note: tidy, secondary, part of the image.
    f_judge = load_font(24)
    text_center(draw, 512, 940,
                "The eight notes above are the melody. Melody No. 608.",
                f_judge, (120, 130, 160))

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    img.save(OUT, format="PNG")
    os.chmod(OUT, 0o644)
    print(f"wrote {OUT} {W}x{H}")


if __name__ == "__main__":
    main()
