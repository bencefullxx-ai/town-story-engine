"""Signs, screens and papers for Episode 004 (The World's Most Useless Superpower). Bright, colourful, comic.

    python bounce/tools/make_ep004_papers.py        -> assets/generated/story/*.png (+ the laser_eyes face)

birthday_banner       HAPPY 18TH BIRTHDAY MAX! (bunting, balloons)
academy_1/2/3         three superhero academies: SUPERHERO ACADEMY, SKY HIGH HERO SCHOOL, MEGA HERO INSTITUTE
rejected              the academy letter: applicant MAX, power POTATO, a red REJECTED stamp
fry_sign, fry_menu    the SUPER FRIES restaurant sign and menu board
tv_news               BREAKING NEWS: SUPERHERO COMPETITION (winner = the city's official protector)
comp_banner           SUPERHERO COMPETITION - SIGN UP HERE
signup_sheet          the sign-up list (TITAN, NOVA, BOLT, BLINK ... MAX)
arena_banner          HERO CHAMPIONSHIP (the stadium)
screen_ch1/ch2/final/meteor/impact/winner   the stadium's big screen
score_10, score_0, score_1                  the judges' cards
homework              the time-stopper's homework: A+
billboard_max         MAX - THE WORLD'S MOST FAMOUS SUPERHERO (his portrait)
free_fries            FREE FRIES FOR 6 MONTHS!
faces/laser_eyes      grandma's laser face (+ .glow.png: the eyes glow red in the render)
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

import make_story_papers as P

OUT = P.OUT
FACES = os.path.join(os.path.dirname(OUT), "faces")
THUMBS = P.THUMBS
font, BLACK, BOLD = P.font, P.BLACK, P.BOLD
YEL, RED, BLUE, ORA, TEAL = (255, 210, 63), (230, 57, 70), (29, 78, 216), (255, 122, 26), (31, 163, 154)


def _text(d, xy, s, size, fill, stroke=0, sf=(0, 0, 0), path=BLACK, anchor="mm"):
    d.text(xy, s, font=font(path, size), fill=fill, stroke_width=stroke, stroke_fill=sf, anchor=anchor)


def _fit_text(d, xy, s, size, max_w, fill, stroke=0, sf=(0, 0, 0)):
    f = P._fit(d, s, BLACK, size, max_w)
    d.text(xy, s, font=f, fill=fill, stroke_width=stroke, stroke_fill=sf, anchor="mm")


def _rays(W, H, c1, c2, n=24, cx=None, cy=None):
    im = Image.new("RGB", (W, H), c1)
    d = ImageDraw.Draw(im)
    cx = W / 2 if cx is None else cx
    cy = H / 2 if cy is None else cy
    R = max(W, H) * 1.5
    for k in range(n):
        if k % 2:
            continue
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        d.polygon([(cx, cy), (cx + R * math.cos(a0), cy + R * math.sin(a0)), (cx + R * math.cos(a1),
                                                                              cy + R * math.sin(a1))], fill=c2)
    return im


def _potato(d, cx, cy, w, h, col=(176, 122, 64)):
    d.ellipse([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], fill=col, outline=(110, 70, 30), width=max(3, int(w / 40)))
    rs = random.Random(int(cx + cy))
    for k in range(6):
        x = cx + rs.uniform(-0.32, 0.32) * w
        y = cy + rs.uniform(-0.28, 0.28) * h
        r = w * 0.035
        d.ellipse([x - r, y - r * 0.7, x + r, y + r * 0.7], fill=(120, 80, 40))


def birthday_banner():
    W, H = 2400, 560
    im = Image.new("RGB", (W, H), (255, 245, 250))
    d = ImageDraw.Draw(im)
    cols = [RED, YEL, BLUE, ORA, TEAL, (168, 85, 247)]
    for k, x in enumerate(range(0, W, 120)):                          # bunting
        d.polygon([(x, 0), (x + 120, 0), (x + 60, 110)], fill=cols[k % len(cols)])
    _fit_text(d, (W / 2, 300), "HAPPY 18TH BIRTHDAY MAX!", 200, W - 160, RED, 10, (255, 255, 255))
    for k, x in enumerate((90, 2310)):
        for j in range(3):
            c = cols[(k * 3 + j) % len(cols)]
            bx, by = x + (j - 1) * 50, 400 + (j % 2) * 30
            d.ellipse([bx - 40, by - 55, bx + 40, by + 55], fill=c)
    return im


def academy(name, c1, c2):
    W, H = 1800, 560
    im = Image.new("RGB", (W, H), c1)
    d = ImageDraw.Draw(im)
    d.rectangle([14, 14, W - 15, H - 15], outline=YEL, width=18)
    pts = []
    for k in range(10):
        a = -math.pi / 2 + k * math.pi / 5
        r = 150 if k % 2 == 0 else 62
        pts.append((220 + r * math.cos(a), H / 2 + r * math.sin(a)))
    d.polygon(pts, fill=YEL)
    lines = name.split("\n")
    for i, ln in enumerate(lines):
        _fit_text(d, (1060, H / 2 + (i - (len(lines) - 1) / 2) * 190), ln, 170, 1350, (255, 255, 255), 8, c2)
    return im


def rejected():
    W, H = 900, 1200
    im = P.paper(W, H, seed=44)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 170], fill=BLUE)
    _fit_text(d, (W / 2, 85), "SUPERHERO ACADEMY", 80, W - 80, (255, 255, 255))
    y = 230
    for k, v in (("APPLICANT:", "MAX"), ("AGE:", "18"), ("SUPERPOWER:", "TURNS THINGS"), ("", "INTO POTATOES")):
        d.text((60, y + 6), k, font=font(BOLD, 38), fill=(60, 60, 60))
        d.text((400, y), v, font=font(BLACK, 50), fill=(20, 20, 20))
        y += 86
    _potato(d, W / 2, 700, 260, 170)
    st = Image.new("RGBA", (900, 300), (0, 0, 0, 0))                 # the stamp
    sd = ImageDraw.Draw(st)
    sd.rounded_rectangle([40, 50, 860, 250], radius=30, outline=(214, 30, 40, 255), width=22)
    sd.text((450, 150), "REJECTED", font=font(BLACK, 150), fill=(214, 30, 40, 255), anchor="mm")
    st = st.rotate(14, expand=True, resample=Image.BICUBIC)
    im.paste(st, ((W - st.width) // 2, 780), st)
    return im


def fry_sign():
    W, H = 2000, 520
    im = Image.new("RGB", (W, H), RED)
    d = ImageDraw.Draw(im)
    d.rectangle([12, 12, W - 13, H - 13], outline=YEL, width=16)
    for k, x in enumerate(range(90, 330, 46)):                         # fries in a box
        d.rectangle([x, 80 + (k % 2) * 30, x + 32, 300], fill=YEL, outline=(201, 154, 18), width=4)
    d.polygon([(60, 230), (360, 230), (330, 460), (90, 460)], fill=(255, 255, 255), outline=(150, 20, 30), width=6)
    _fit_text(d, (1180, H / 2), "SUPER FRIES", 300, 1450, YEL, 12, (120, 10, 20))
    return im


def fry_menu():
    W, H = 1500, 950
    im = Image.new("RGB", (W, H), (28, 30, 36))
    d = ImageDraw.Draw(im)
    _fit_text(d, (W / 2, 90), "MENU", 120, 700, YEL)
    rows = [("SMALL FRIES", "$1"), ("BIG FRIES", "$2"), ("MEGA FRIES", "$3"), ("CURLY FRIES", "$2"),
            ("POTATO OF THE DAY", "$?")]
    for i, (a, b) in enumerate(rows):
        y = 230 + i * 140
        d.text((110, y), a, font=font(BLACK, 76), fill=(255, 255, 255))
        d.text((W - 110, y), b, font=font(BLACK, 76), fill=YEL, anchor="ra")
    return im


def tv_news():
    W, H = 1600, 900
    im = _rays(W, H, (24, 64, 170), (36, 86, 200), 28, W / 2, 380)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 130], fill=RED)
    _fit_text(d, (W / 2, 65), "BREAKING NEWS", 100, W - 100, (255, 255, 255))
    # a trophy
    d.polygon([(640, 220), (960, 220), (920, 420), (680, 420)], fill=YEL, outline=(161, 98, 7))
    d.rectangle([770, 420, 830, 500], fill=YEL, outline=(161, 98, 7))
    d.rectangle([700, 500, 900, 545], fill=(161, 98, 7))
    for sx in (-1, 1):
        d.arc([800 + sx * 200 - 90, 240, 800 + sx * 200 + 90, 380], 0, 360, fill=YEL, width=18)
    d.rectangle([0, 600, W, 900], fill=(255, 255, 255))
    _fit_text(d, (W / 2, 690), "SUPERHERO COMPETITION!", 110, W - 80, RED)
    _fit_text(d, (W / 2, 820), "WINNER = THE CITY'S OFFICIAL PROTECTOR", 64, W - 80, (20, 30, 60))
    return im


def comp_banner():
    W, H = 2400, 560
    im = _rays(W, H, (29, 78, 216), (37, 99, 235), 30, W / 2, H * 0.6)
    d = ImageDraw.Draw(im)
    d.rectangle([10, 10, W - 11, H - 11], outline=YEL, width=16)
    _fit_text(d, (W / 2, 210), "SUPERHERO COMPETITION", 200, W - 140, YEL, 10, (20, 30, 80))
    _fit_text(d, (W / 2, 430), "SIGN UP HERE", 120, W - 400, (255, 255, 255), 6, (20, 30, 80))
    return im


def signup_sheet():
    W, H = 700, 950
    im = P.paper(W, H, seed=12)
    d = ImageDraw.Draw(im)
    _fit_text(d, (W / 2, 80), "SIGN UP", 90, W - 80, BLUE)
    for i, nm in enumerate(("TITAN", "NOVA", "BOLT", "BLINK", "TICK", "MAX")):
        y = 190 + i * 115
        d.line([(60, y + 70), (W - 60, y + 70)], fill=(160, 160, 160), width=3)
        d.text((80, y), "%d. %s" % (i + 1, nm), font=font(BLACK if nm == "MAX" else BOLD, 64),
               fill=(220, 40, 40) if nm == "MAX" else (40, 40, 40))
    return im


def arena_banner():
    W, H = 2400, 420
    im = Image.new("RGB", (W, H), RED)
    d = ImageDraw.Draw(im)
    for x in range(0, W, 80):
        d.polygon([(x, H), (x + 40, H - 50), (x + 80, H)], fill=YEL)
    _fit_text(d, (W / 2, 170), "HERO CHAMPIONSHIP", 220, W - 200, (255, 255, 255), 10, (120, 10, 20))
    return im


def screen(top, big, bottom=None, c1=(20, 30, 80), c2=(30, 50, 120), big_col=YEL):
    W, H = 1600, 900
    im = _rays(W, H, c1, c2, 26)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 150], fill=(0, 0, 0))
    _fit_text(d, (W / 2, 75), top, 100, W - 100, (255, 255, 255))
    lines = big.split("\n")
    for i, ln in enumerate(lines):
        _fit_text(d, (W / 2, 470 + (i - (len(lines) - 1) / 2) * 230), ln, 260, W - 140, big_col, 12, (0, 0, 0))
    if bottom:
        d.rectangle([0, H - 140, W, H], fill=(0, 0, 0))
        _fit_text(d, (W / 2, H - 70), bottom, 80, W - 100, (255, 255, 255))
    return im


def score(v, col):
    W, H = 600, 420
    im = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([8, 8, W - 9, H - 9], outline=(30, 30, 30), width=12)
    _text(d, (W / 2, H / 2), v, 300, col)
    return im


def homework():
    W, H = 800, 1000
    im = P.paper(W, H, seed=5)
    d = ImageDraw.Draw(im)
    _fit_text(d, (W / 2, 80), "HOMEWORK", 80, W - 100, (40, 40, 40))
    rs = random.Random(3)
    for i in range(9):
        y = 180 + i * 80
        d.line([(70, y), (70 + rs.randint(380, 620), y)], fill=(60, 60, 140), width=8)
    d.ellipse([440, 560, 760, 880], outline=(214, 30, 40), width=16)
    _text(d, (600, 720), "A+", 190, (214, 30, 40))
    return im


def billboard_max():
    W, H = 1800, 1100
    im = _rays(W, H, (255, 196, 40), (255, 160, 30), 30, 520, 560)
    d = ImageDraw.Draw(im)
    p = os.path.join(THUMBS, "p_max_close.png")
    if os.path.exists(p):
        src = Image.open(p).convert("RGBA")
        w, h = src.size
        crop = src.crop((int(w * 0.08), 0, int(w * 0.92), int(h * 0.86)))
        crop = crop.resize((900, int(900 * crop.height / crop.width)), Image.LANCZOS)
        im.paste(crop, (60, H - crop.height), crop)
    _fit_text(d, (1340, 300), "MAX", 330, 760, RED, 14, (255, 255, 255))
    _fit_text(d, (1340, 560), "THE POTATO HERO", 120, 780, (30, 30, 60), 6, (255, 255, 255))
    _fit_text(d, (1340, 760), "WORLD'S MOST FAMOUS", 86, 800, (255, 255, 255), 8, (120, 40, 10))
    _fit_text(d, (1340, 870), "SUPERHERO", 110, 800, (255, 255, 255), 8, (120, 40, 10))
    _potato(d, 1340, 1010, 220, 110)
    return im


def free_fries():
    W, H = 2400, 560
    im = _rays(W, H, (230, 57, 70), (244, 90, 100), 30, W / 2, H / 2)
    d = ImageDraw.Draw(im)
    d.rectangle([10, 10, W - 11, H - 11], outline=YEL, width=16)
    _fit_text(d, (W / 2, 210), "FREE FRIES", 230, W - 300, YEL, 12, (110, 10, 20))
    _fit_text(d, (W / 2, 430), "FOR 6 MONTHS!", 150, W - 500, (255, 255, 255), 10, (110, 10, 20))
    return im


def laser_face():
    """grandma's laser face in the house face style (1024x1024): determined brows, red eyes, a proud smirk;
    + a glow mask (the red eyes light up in the render)."""
    SS = 2
    S = 1024 * SS
    ink, white = (20, 20, 20, 255), (255, 255, 255, 255)
    im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    g = Image.new("RGB", (S, S), (0, 0, 0))
    gd = ImageDraw.Draw(g)
    for cx, sgn in ((341, 1), (683, -1)):
        cx, cy, r = cx * SS, 470 * SS, 112 * SS
        d.ellipse([cx - r, cy - r * 0.86, cx + r, cy + r * 0.86], fill=white, outline=ink, width=24 * SS)
        ir = r * 0.62
        d.ellipse([cx - ir, cy - ir, cx + ir, cy + ir], fill=(255, 40, 30, 255))
        pr = r * 0.22
        d.ellipse([cx - pr, cy - pr, cx + pr, cy + pr], fill=(255, 220, 200, 255))
        gd.ellipse([cx - r * 0.95, cy - r * 0.85, cx + r * 0.95, cy + r * 0.85], fill=(255, 50, 30))
        gd.ellipse([cx - pr * 1.2, cy - pr * 1.2, cx + pr * 1.2, cy + pr * 1.2], fill=(255, 230, 200))
        x0, x1 = cx - r * 1.05, cx + r * 1.05                        # determined brows (low at the middle)
        y_out, y_in = cy - r * 1.25, cy - r * 0.95
        d.line([(x0 if sgn > 0 else x1, y_out), (x1 if sgn > 0 else x0, y_in)], fill=ink, width=34 * SS)
    d.arc([380 * SS, 560 * SS, 700 * SS, 760 * SS], 15, 165, fill=ink, width=26 * SS)   # a proud smirk
    os.makedirs(FACES, exist_ok=True)
    im.resize((1024, 1024), Image.LANCZOS).save(os.path.join(FACES, "laser_eyes.png"))
    g.filter(ImageFilter.GaussianBlur(6 * SS)).resize((1024, 1024), Image.LANCZOS).save(
        os.path.join(FACES, "laser_eyes.glow.png"))


def main():
    os.makedirs(OUT, exist_ok=True)
    jobs = {
        "birthday_banner": birthday_banner(),
        "academy_1": academy("SUPERHERO\nACADEMY", (29, 78, 216), (12, 30, 90)),
        "academy_2": academy("SKY HIGH\nHERO SCHOOL", (124, 58, 237), (50, 20, 100)),
        "academy_3": academy("MEGA HERO\nINSTITUTE", (220, 38, 38), (90, 10, 10)),
        "rejected": rejected(),
        "fry_sign": fry_sign(),
        "fry_menu": fry_menu(),
        "tv_news": tv_news(),
        "comp_banner": comp_banner(),
        "signup_sheet": signup_sheet(),
        "arena_banner": arena_banner(),
        "screen_ch1": screen("CHALLENGE 1", "DESTROY\nTHE WALL"),
        "screen_ch2": screen("CHALLENGE 2", "RESCUE!", "EVERYONE OUT OF THE BUILDING", (120, 20, 10), (160, 40, 10)),
        "screen_final": screen("THE FINAL", "TITAN\nVS MAX"),
        "screen_meteor": screen("WARNING", "METEOR!", "TAKE COVER", (140, 0, 0), (190, 20, 20), (255, 255, 255)),
        "screen_impact": screen("IMPACT IN", "00:05", "EVERY HERO TO THE SKY", (140, 0, 0), (190, 20, 20),
                                (255, 255, 255)),
        "screen_winner": screen("THE WINNER", "MAX!", "THE CITY'S OFFICIAL PROTECTOR"),
        "score_10": score("10", (22, 163, 74)),
        "score_0": score("0", (220, 38, 38)),
        "score_1": score("1", (234, 88, 12)),
        "homework": homework(),
        "billboard_max": billboard_max(),
        "free_fries": free_fries(),
    }
    for k, im in jobs.items():
        im.save(os.path.join(OUT, k + ".png"))
    laser_face()
    print("wrote %d Episode 004 pictures + the laser_eyes face" % len(jobs))


if __name__ == "__main__":
    main()
