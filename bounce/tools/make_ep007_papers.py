"""Pictures for Episode 007 (Every Punch Makes You $1,000 Richer): phone screens, signs, the town rule.

    python bounce/tools/make_ep007_papers.py        -> assets/generated/story/p7_*.png

p7_bank_<state>.png   Alex's / Brad's bank app on the phone (portrait 580 x 1030): the balance big in the middle, a
                      notification card on top (green = money in, red = money out), the last transactions below.
                      States: a5, a1005, a2005, a12005, a7005, a5end (Alex); b8000, b1000, b0 (Brad)
p7_rule.png           the town rule billboard: GET PUNCHED +$1,000 / THROW A PUNCH -$1,000
p7_motors.png         the dealership sign: LUXURY MOTORS
p7_price.png          the hero car's price stand: MOST EXPENSIVE CAR IN TOWN $7,000
"""
import os

from PIL import Image, ImageDraw

import make_story_papers as P

OUT = P.OUT
font, BLACK, BOLD = P.font, P.BLACK, P.BOLD
GREEN, RED, GOLD, WHITE = (46, 204, 113), (231, 60, 60), (255, 210, 26), (255, 255, 255)
NAVY, NAVY2, INK = (14, 22, 48), (28, 44, 96), (30, 28, 34)


def _t(d, xy, s, size, fill, path=BLACK, anchor="mm", stroke=0, sf=(0, 0, 0)):
    d.text(xy, s, font=font(path, size), fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=sf)


def _fit(d, xy, s, size, max_w, fill, path=BLACK, stroke=0, sf=(0, 0, 0)):
    d.text(xy, s, font=P._fit(d, s, path, size, max_w), fill=fill, anchor="mm", stroke_width=stroke, stroke_fill=sf)


def _fist(d, cx, cy, s, col):
    d.rounded_rectangle([cx - 26 * s, cy - 18 * s, cx + 26 * s, cy + 22 * s], 10 * s, fill=col)
    for k in range(4):
        x = cx - 24 * s + k * 12.5 * s
        d.rounded_rectangle([x, cy - 30 * s, x + 11 * s, cy - 10 * s], 5 * s, fill=col)
    d.rounded_rectangle([cx - 34 * s, cy - 6 * s, cx - 18 * s, cy + 14 * s], 6 * s, fill=col)


def bank(balance, note, note_col, rows, owner="ALEX", neg=False):
    W, H = 580, 1030
    im = Image.new("RGB", (W, H), NAVY)
    d = ImageDraw.Draw(im)
    for y in range(H):                                                   # soft navy gradient
        k = y / H
        d.line([(0, y), (W, y)], fill=tuple(int(NAVY[i] * (1 - k) + NAVY2[i] * k) for i in range(3)))
    _t(d, (W / 2, 34), "9:41", 26, WHITE, BOLD)
    _fist(d, 70, 110, 0.9, GOLD)
    _t(d, (W / 2 + 26, 110), "PUNCH BANK", 44, GOLD)
    if note:                                                             # the notification card
        d.rounded_rectangle([28, 160, W - 28, 290], 26, fill=note_col)
        _fit(d, (W / 2, 205), note[0], 52, W - 90, WHITE)
        _fit(d, (W / 2, 258), note[1], 28, W - 90, WHITE, BOLD)
    _t(d, (W / 2, 360), owner + "'S BALANCE", 32, (170, 186, 230), BOLD)
    _fit(d, (W / 2, 470), balance, 150, W - 60, RED if neg else WHITE, stroke=0)
    d.line([(40, 580), (W - 40, 580)], fill=(70, 88, 140), width=3)
    _t(d, (48, 625), "RECENT", 28, (170, 186, 230), BOLD, anchor="lm")
    y = 690
    for label, amt in rows:
        d.rounded_rectangle([34, y - 42, W - 34, y + 42], 20, fill=(24, 36, 78))
        d.text((60, y), label, font=P._fit(d, label, BOLD, 28, W - 290), fill=WHITE, anchor="lm")
        _t(d, (W - 60, y), amt, 34, GREEN if amt.startswith("+") else RED, anchor="rm")
        y += 100
    return im


def rule():
    W, H = 1600, 900
    im = Image.new("RGB", (W, H), (255, 214, 10))
    d = ImageDraw.Draw(im)
    d.rectangle([22, 22, W - 22, H - 22], outline=INK, width=22)
    _fit(d, (W / 2, 140), "TOWN RULE", 150, W - 200, INK)
    _fist(d, 260, 470, 3.2, INK)
    _fit(d, (W / 2 + 160, 400), "GET PUNCHED", 120, 1000, INK)
    _fit(d, (W / 2 + 160, 520), "+$1,000", 150, 1000, (18, 140, 60), stroke=8, sf=WHITE)
    d.line([(120, 640), (W - 120, 640)], fill=INK, width=10)
    _fit(d, (W / 2, 740), "THROW A PUNCH  -$1,000", 110, W - 160, (200, 30, 30))
    return im


def motors():
    W, H = 1800, 420
    im = Image.new("RGB", (W, H), (12, 12, 16))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([14, 14, W - 14, H - 14], 40, outline=GOLD, width=16)
    _fit(d, (W / 2, 175), "LUXURY MOTORS", 210, W - 160, GOLD)
    _fit(d, (W / 2, 320), "THE MOST EXPENSIVE CARS IN TOWN", 64, W - 240, WHITE, BOLD)
    return im


def price():
    W, H = 900, 1100
    im = Image.new("RGB", (W, H), (250, 248, 240))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 230], fill=(12, 12, 16))
    _fit(d, (W / 2, 80), "MOST EXPENSIVE", 96, W - 120, GOLD)
    _fit(d, (W / 2, 175), "CAR IN TOWN", 80, W - 160, WHITE)
    _fit(d, (W / 2, 520), "$7,000", 300, W - 80, (200, 30, 30), stroke=6, sf=(120, 10, 10))
    _fit(d, (W / 2, 800), "GOLD TURBO GT", 90, W - 120, INK)
    _fit(d, (W / 2, 920), "PAY TODAY - DRIVE TODAY", 54, W - 140, INK, BOLD)
    return im


def main():
    os.makedirs(OUT, exist_ok=True)
    G, R = GREEN, RED
    jobs = {
        "p7_bank_a5": bank("$5", None, None, [("Lunch money", "-$3"), ("Birthday card", "+$5")]),
        "p7_bank_a1005": bank("$1,005", ("+$1,000", "PUNCH RECEIVED FROM BRAD"), G,
                              [("Punch from Brad", "+$1,000"), ("Lunch money", "-$3")]),
        "p7_bank_a2005": bank("$2,005", ("+$1,000", "PUNCH RECEIVED FROM BRAD"), G,
                              [("Punch from Brad", "+$1,000"), ("Punch from Brad", "+$1,000")]),
        "p7_bank_a12005": bank("$12,005", ("+$10,000", "10 PUNCHES FROM BRAD"), G,
                               [("10 punches from Brad", "+$10,000"), ("Punch from Brad", "+$1,000")]),
        "p7_bank_a7005": bank("$7,005", ("-$5,000", "SENT TO BRAD"), R,
                              [("Sent to Brad", "-$5,000"), ("10 punches from Brad", "+$10,000")]),
        "p7_bank_a5end": bank("$5", ("-$7,000", "LUXURY MOTORS"), R,
                              [("Luxury Motors: Gold Turbo GT", "-$7,000"), ("Sent to Brad", "-$5,000")]),
        "p7_bank_b8000": bank("$8,000", None, None, [("Allowance", "+$8,000"), ("Sneakers", "-$900")], owner="BRAD"),
        "p7_bank_b1000": bank("$1,000", ("-$7,000", "12 PUNCHES THROWN, +$5,000 FROM ALEX"), R,
                              [("10 punches thrown", "-$10,000"), ("From Alex", "+$5,000")], owner="BRAD"),
        "p7_bank_b0": bank("$0", ("-$1,000", "PUNCHED A POLICE OFFICER"), R,
                           [("Punched a police officer", "-$1,000"), ("10 punches thrown", "-$10,000")],
                           owner="BRAD", neg=True),
        "p7_rule": rule(), "p7_motors": motors(), "p7_price": price(),
    }
    for k, im in jobs.items():
        im.save(os.path.join(OUT, k + ".png"))
    print("wrote %d Episode 007 pictures" % len(jobs))


if __name__ == "__main__":
    main()
