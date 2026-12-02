"""Signs and papers for Episode 006 (In This Town, You're Not Allowed to Have Pets).

    python bounce/tools/make_ep006_papers.py        -> assets/generated/story/pet_*.png

pet_sign         NO PETS ALLOWED - BY ORDER OF THE MAYOR: a dog, a cat, a bird and a fish, crossed out (red)
pet_poster       a town notice on poles / walls: ANIMALS ARE ILLEGAL - REPORT ANY PET (the mayor's seal)
pet_letter       the letter in the mailbox: WE KNOW YOU HAVE AN ANIMAL. (no signature)
pet_townlimit    the town limit sign: YOU ARE NOW LEAVING MAPLEWOOD
"""
import math
import os

from PIL import Image, ImageDraw, ImageFilter

import make_story_papers as P

OUT = P.OUT
font, BLACK, BOLD = P.font, P.BLACK, P.BOLD
RED, WHITE, INK = (214, 32, 40), (255, 255, 255), (30, 28, 34)


def _t(d, xy, s, size, fill, path=BLACK, anchor="mm", stroke=0, sf=(0, 0, 0)):
    d.text(xy, s, font=font(path, size), fill=fill, anchor=anchor, stroke_width=stroke, stroke_fill=sf)


def _fit(d, xy, s, size, max_w, fill, path=BLACK):
    d.text(xy, s, font=P._fit(d, s, path, size, max_w), fill=fill, anchor="mm")


def _dog(d, cx, cy, s, c):
    d.rounded_rectangle([cx - 60 * s, cy - 20 * s, cx + 50 * s, cy + 25 * s], 18 * s, fill=c)
    d.rounded_rectangle([cx + 30 * s, cy - 55 * s, cx + 85 * s, cy - 5 * s], 14 * s, fill=c)
    d.polygon([(cx + 35 * s, cy - 50 * s), (cx + 25 * s, cy - 20 * s), (cx + 45 * s, cy - 35 * s)], fill=c)
    for x in (-50, -20, 15, 38):
        d.rectangle([cx + x * s, cy + 15 * s, cx + (x + 12) * s, cy + 55 * s], fill=c)
    d.line([(cx - 60 * s, cy - 10 * s), (cx - 85 * s, cy - 40 * s)], fill=c, width=int(10 * s))


def _cat(d, cx, cy, s, c):
    d.ellipse([cx - 45 * s, cy - 10 * s, cx + 45 * s, cy + 55 * s], fill=c)
    d.ellipse([cx - 30 * s, cy - 60 * s, cx + 30 * s, cy - 5 * s], fill=c)
    d.polygon([(cx - 28 * s, cy - 45 * s), (cx - 22 * s, cy - 78 * s), (cx - 5 * s, cy - 55 * s)], fill=c)
    d.polygon([(cx + 28 * s, cy - 45 * s), (cx + 22 * s, cy - 78 * s), (cx + 5 * s, cy - 55 * s)], fill=c)
    d.arc([cx + 25 * s, cy - 10 * s, cx + 85 * s, cy + 55 * s], 270, 90, fill=c, width=int(10 * s))


def _bird(d, cx, cy, s, c):
    d.ellipse([cx - 45 * s, cy - 25 * s, cx + 35 * s, cy + 30 * s], fill=c)
    d.ellipse([cx + 10 * s, cy - 50 * s, cx + 50 * s, cy - 10 * s], fill=c)
    d.polygon([(cx + 48 * s, cy - 35 * s), (cx + 72 * s, cy - 28 * s), (cx + 48 * s, cy - 22 * s)], fill=c)
    d.polygon([(cx - 40 * s, cy), (cx - 80 * s, cy - 20 * s), (cx - 75 * s, cy + 15 * s)], fill=c)


def _fish(d, cx, cy, s, c):
    d.ellipse([cx - 50 * s, cy - 28 * s, cx + 40 * s, cy + 28 * s], fill=c)
    d.polygon([(cx - 40 * s, cy), (cx - 80 * s, cy - 32 * s), (cx - 80 * s, cy + 32 * s)], fill=c)


def _no(d, cx, cy, r, w):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=RED, width=w)
    a = math.radians(45)
    d.line([(cx - r * math.cos(a) + w / 3, cy - r * math.sin(a) + w / 3),
            (cx + r * math.cos(a) - w / 3, cy + r * math.sin(a) - w / 3)], fill=RED, width=w)


def pet_sign():
    W, H = 1200, 1500
    im = Image.new("RGB", (W, H), (246, 244, 236))
    d = ImageDraw.Draw(im)
    d.rectangle([14, 14, W - 14, H - 14], outline=RED, width=24)
    _fit(d, (W / 2, 170), "NO PETS", 210, W - 160, RED)
    _fit(d, (W / 2, 330), "ALLOWED", 150, W - 200, INK)
    for (fn, cx, cy) in ((_dog, 330, 620), (_cat, 870, 620), (_bird, 330, 1000), (_fish, 870, 1000)):
        fn(d, cx, cy, 1.5, INK)
        _no(d, cx, cy, 165, 26)
    _fit(d, (W / 2, 1270), "BY ORDER OF THE MAYOR", 80, W - 180, INK, BOLD)
    _fit(d, (W / 2, 1380), "ANY ANIMAL WILL BE TAKEN AWAY", 54, W - 200, RED, BOLD)
    return im


def pet_poster():
    W, H = 900, 1300
    im = Image.new("RGB", (W, H), (236, 228, 205))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 210], fill=RED)
    _fit(d, (W / 2, 105), "TOWN NOTICE", 120, W - 120, WHITE)
    _fit(d, (W / 2, 340), "ANIMALS ARE", 110, W - 120, INK)
    _fit(d, (W / 2, 470), "ILLEGAL", 150, W - 160, RED)
    _dog(d, W / 2 - 10, 740, 1.6, INK)
    _no(d, W / 2, 740, 180, 26)
    _fit(d, (W / 2, 1020), "REPORT ANY PET", 84, W - 140, INK)
    _fit(d, (W / 2, 1120), "TO THE MAYOR'S OFFICE", 56, W - 160, INK, BOLD)
    d.ellipse([W - 230, H - 230, W - 70, H - 70], outline=(150, 30, 30), width=10)
    _t(d, (W - 150, H - 150), "SEAL", 40, (150, 30, 30), BOLD)
    return im.filter(ImageFilter.SMOOTH)


def pet_letter():
    W, H = 900, 1200
    im = Image.new("RGB", (W, H), (244, 240, 228))
    d = ImageDraw.Draw(im)
    for y in range(160, H - 80, 70):
        d.line([(70, y), (W - 70, y)], fill=(205, 210, 225), width=3)
    _fit(d, (W / 2, 420), "WE KNOW", 170, W - 160, (150, 10, 18))
    _fit(d, (W / 2, 600), "YOU HAVE", 170, W - 160, (150, 10, 18))
    _fit(d, (W / 2, 790), "AN ANIMAL.", 170, W - 140, (150, 10, 18))
    d.ellipse([W / 2 - 50, 950, W / 2 + 50, 1050], fill=(120, 0, 10))                            # a dark stain
    return im


def pet_townlimit():
    W, H = 1400, 700
    im = Image.new("RGB", (W, H), (22, 102, 58))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([18, 18, W - 18, H - 18], 40, outline=WHITE, width=14)
    _fit(d, (W / 2, 220), "YOU ARE NOW LEAVING", 96, W - 200, WHITE, BOLD)
    _fit(d, (W / 2, 420), "MAPLEWOOD", 210, W - 160, WHITE)
    _fit(d, (W / 2, 580), "NO PETS BEYOND THIS POINT", 60, W - 240, (255, 225, 120), BOLD)
    return im


def main():
    os.makedirs(OUT, exist_ok=True)
    jobs = {"pet_sign": pet_sign(), "pet_poster": pet_poster(), "pet_letter": pet_letter(),
            "pet_townlimit": pet_townlimit()}
    for k, im in jobs.items():
        im.save(os.path.join(OUT, k + ".png"))
    print("wrote %d Episode 006 pictures" % len(jobs))


if __name__ == "__main__":
    main()
