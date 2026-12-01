"""Screens, signs and the phone message for Episode 005 (Everyone Had 10 Minutes of Oxygen Left).

    python bounce/tools/make_ep005_papers.py        -> assets/generated/story/ox_*.png

The city's logo is an EYE (a planted clue: the city was built on top of it).
ox_logo            the city screens before the blackout: the eye logo, OXYGEN 100 %, BREATHE EASY
ox_ad1 / ox_ad2 / ox_ad3   neon adverts on the towers (made-up brands)
ox_fail            OXYGEN FAILURE  10:00  MINUTES REMAINING (red)
ox_t8 / ox_t5 / ox_t1 / ox_t10s / ox_t9s / ox_t8s   the countdown on every screen
ox_restored        OXYGEN RESTORED 100 %
ox_awake           SUBJECT AWAKE (a red eye)
ox_phone           Daniel's phone: UNKNOWN NUMBER - "RESTART THE MACHINE"
ox_warn            the console: WARNING - RESTARTING WILL WAKE THE SUBJECT
ox_sign_tower      on the oxygen tower: OXYGEN MACHINE - NEVER TURN IT OFF
ox_sign_facility   the facility gate: OXYGEN FACILITY 01 - SUBJECT HOLDING - LEVEL 9 - AUTHORIZED PERSONNEL ONLY
ox_sign_level      in the tunnel: LEVEL 9 - MAIN CHAMBER (arrow)
ox_sign_power      the main power lever's plate: MAIN POWER  ON / OFF
ox_hazard          yellow / black hazard stripes
"""
import math
import os

from PIL import Image, ImageDraw, ImageFilter

import make_story_papers as P

OUT = P.OUT
font, BLACK, BOLD = P.font, P.BLACK, P.BOLD
RED, DRED, CYAN, YEL, WHITE = (255, 40, 48), (70, 0, 6), (64, 232, 255), (255, 214, 10), (255, 255, 255)


def _t(d, xy, s, size, fill, path=BLACK, stroke=0, sf=(0, 0, 0), anchor="mm"):
    d.text(xy, s, font=font(path, size), fill=fill, stroke_width=stroke, stroke_fill=sf, anchor=anchor)


def _fit(d, xy, s, size, max_w, fill, path=BLACK, stroke=0, sf=(0, 0, 0)):
    f = P._fit(d, s, path, size, max_w)
    d.text(xy, s, font=f, fill=fill, stroke_width=stroke, stroke_fill=sf, anchor="mm")


def _glow(im, r=10):
    """a soft bloom of the bright parts (screens look lit)."""
    g = im.filter(ImageFilter.GaussianBlur(r))
    return Image.blend(im, Image.eval(g, lambda v: min(255, int(v * 1.25))), 0.35)


def _eye(d, cx, cy, w, col, iris=(255, 190, 40), pupil=(10, 0, 0), line=10):
    """the eye symbol: almond outline, iris, slit pupil."""
    h = w * 0.42
    pts_top = [(cx - w / 2 + w * k / 40, cy - h * math.sin(math.pi * k / 40)) for k in range(41)]
    pts_bot = [(cx + w / 2 - w * k / 40, cy + h * math.sin(math.pi * k / 40)) for k in range(41)]
    d.polygon(pts_top + pts_bot, fill=(0, 0, 0) if iris else None, outline=col)
    d.line(pts_top + pts_bot + [pts_top[0]], fill=col, width=line)
    if iris:
        r = h * 0.78
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=iris)
        d.ellipse([cx - r * 0.18, cy - r * 0.92, cx + r * 0.18, cy + r * 0.92], fill=pupil)


def _scan(im, a=26):
    """screen scanlines."""
    d = ImageDraw.Draw(im, "RGBA")
    for y in range(0, im.height, 6):
        d.line([(0, y), (im.width, y)], fill=(0, 0, 0, a), width=2)
    return im


def logo():
    W, H = 1600, 900
    im = Image.new("RGB", (W, H), (6, 18, 44))
    d = ImageDraw.Draw(im)
    for r in range(520, 0, -8):
        c = int(40 * (1 - r / 520))
        d.ellipse([W / 2 - r * 1.6, 380 - r, W / 2 + r * 1.6, 380 + r], fill=(6 + c // 3, 18 + c, 44 + c * 2))
    d.ellipse([W / 2 - 230, 150, W / 2 + 230, 610], outline=CYAN, width=14)
    _eye(d, W / 2, 380, 330, CYAN, iris=(64, 232, 255), pupil=(6, 18, 44), line=12)
    _t(d, (W / 2, 690), "OXYGEN  100%", 92, WHITE)
    _t(d, (W / 2, 800), "BREATHE EASY", 64, CYAN, BOLD)
    return _scan(_glow(im))


def ad(top, big, c1, c2, txt=WHITE):
    W, H = 900, 1400
    im = Image.new("RGB", (W, H), c1)
    d = ImageDraw.Draw(im)
    for k in range(0, H, 70):
        d.rectangle([0, k, W, k + 34], fill=c2)
    d.rounded_rectangle([60, 260, W - 60, H - 260], 60, fill=(10, 10, 24), outline=txt, width=12)
    _fit(d, (W / 2, 520), top, 120, W - 180, txt)
    _fit(d, (W / 2, 820), big, 220, W - 160, c2 if c2 != (10, 10, 24) else txt)
    return _glow(im, 14)


def red_screen(top, big, bottom):
    W, H = 1600, 900
    im = Image.new("RGB", (W, H), DRED)
    d = ImageDraw.Draw(im)
    for r in range(700, 0, -10):
        c = int(150 * (1 - r / 700))
        d.ellipse([W / 2 - r * 1.5, H / 2 - r, W / 2 + r * 1.5, H / 2 + r], fill=(70 + c, c // 10, 6 + c // 12))
    for x in range(-200, W + 200, 120):                                  # hazard bands top and bottom
        d.polygon([(x, 0), (x + 60, 0), (x + 120, 70), (x + 60, 70)], fill=(30, 0, 0))
        d.polygon([(x, H - 70), (x + 60, H - 70), (x + 120, H), (x + 60, H)], fill=(30, 0, 0))
    d.polygon([(150, 300), (250, 130), (350, 300)], outline=WHITE, width=14)
    _t(d, (250, 248), "!", 110, WHITE)
    d.polygon([(W - 350, 300), (W - 250, 130), (W - 150, 300)], outline=WHITE, width=14)
    _t(d, (W - 250, 248), "!", 110, WHITE)
    _fit(d, (W / 2, 215), top, 110, 900, WHITE)
    _t(d, (W / 2, 500), big, 300, WHITE, stroke=6, sf=(120, 0, 0))
    _fit(d, (W / 2, 745), bottom, 74, 1300, (255, 200, 200), BOLD)
    return _scan(_glow(im, 12), 40)


def restored():
    W, H = 1600, 900
    im = Image.new("RGB", (W, H), (0, 40, 46))
    d = ImageDraw.Draw(im)
    for r in range(700, 0, -10):
        c = int(120 * (1 - r / 700))
        d.ellipse([W / 2 - r * 1.5, H / 2 - r, W / 2 + r * 1.5, H / 2 + r], fill=(0, 40 + c, 46 + c))
    _t(d, (W / 2, 250), "OXYGEN RESTORED", 120, WHITE)
    _t(d, (W / 2, 520), "100%", 300, (120, 255, 200), stroke=6, sf=(0, 60, 50))
    _t(d, (W / 2, 770), "BREATHE EASY", 74, WHITE, BOLD)
    return _scan(_glow(im, 12))


def awake():
    W, H = 1600, 900
    im = Image.new("RGB", (W, H), (0, 0, 0))
    d = ImageDraw.Draw(im)
    for r in range(600, 0, -10):
        c = int(110 * (1 - r / 600))
        d.ellipse([W / 2 - r * 1.6, 330 - r * 0.7, W / 2 + r * 1.6, 330 + r * 0.7], fill=(c, 0, 0))
    _eye(d, W / 2, 330, 640, RED, iris=(255, 170, 20), pupil=(0, 0, 0), line=14)
    _t(d, (W / 2, 720), "SUBJECT AWAKE", 150, RED, stroke=4, sf=(40, 0, 0))
    return _scan(_glow(im, 16), 50)


def phone():
    W, H = 900, 1600
    im = Image.new("RGB", (W, H), (14, 16, 22))
    d = ImageDraw.Draw(im)
    _t(d, (W / 2, 70), "2:14", 54, WHITE, BOLD)
    d.ellipse([W / 2 - 90, 170, W / 2 + 90, 350], fill=(70, 74, 86))
    _t(d, (W / 2, 262), "?", 120, WHITE)
    _t(d, (W / 2, 420), "UNKNOWN NUMBER", 62, (255, 90, 90))
    d.line([(60, 500), (W - 60, 500)], fill=(60, 64, 76), width=4)
    d.rounded_rectangle([70, 610, W - 70, 1000], 56, fill=(232, 236, 245))
    _fit(d, (W / 2, 735), "RESTART", 150, W - 220, (200, 0, 20))
    _fit(d, (W / 2, 890), "THE MACHINE", 110, W - 220, (200, 0, 20))
    _t(d, (110, 1045), "now", 40, (150, 155, 170), BOLD, anchor="lm")
    d.rounded_rectangle([60, H - 190, W - 60, H - 90], 50, fill=(40, 44, 56))
    _t(d, (110, H - 140), "Message", 46, (120, 125, 140), BOLD, anchor="lm")
    return im


def warn():
    W, H = 1600, 900
    im = Image.new("RGB", (W, H), (20, 0, 0))
    d = ImageDraw.Draw(im)
    d.rectangle([30, 30, W - 30, H - 30], outline=RED, width=16)
    _t(d, (W / 2, 150), "WARNING", 150, RED, stroke=3, sf=(60, 0, 0))
    _fit(d, (W / 2, 370), "RESTARTING WILL", 120, W - 220, WHITE)
    _fit(d, (W / 2, 520), "WAKE THE SUBJECT", 130, W - 200, (255, 210, 40))
    d.rounded_rectangle([W / 2 - 330, 640, W / 2 + 330, 800], 30, fill=(160, 0, 10), outline=WHITE, width=8)
    _t(d, (W / 2, 720), "RESTART ?", 90, WHITE)
    return _scan(_glow(im, 12), 44)


def sign_tower():
    W, H = 1400, 700
    im = Image.new("RGB", (W, H), (8, 20, 40))
    d = ImageDraw.Draw(im)
    d.rectangle([14, 14, W - 14, H - 14], outline=CYAN, width=14)
    _eye(d, 220, H / 2, 260, CYAN, iris=(64, 232, 255), pupil=(8, 20, 40), line=10)
    _fit(d, (840, 210), "OXYGEN MACHINE", 120, 900, WHITE)
    _fit(d, (840, 400), "NEVER TURN IT OFF", 110, 920, (255, 70, 70))
    _fit(d, (840, 560), "10 MINUTES OF AIR WITHOUT IT", 56, 900, CYAN, BOLD)
    return _glow(im, 10)


def sign_facility():
    W, H = 1800, 900
    im = Image.new("RGB", (W, H), (34, 36, 40))
    d = ImageDraw.Draw(im)
    for x in range(-300, W + 300, 140):
        d.polygon([(x, 0), (x + 70, 0), (x + 170, 110), (x + 100, 110)], fill=YEL)
        d.polygon([(x, H - 110), (x + 70, H - 110), (x + 170, H), (x + 100, H)], fill=YEL)
    _eye(d, 250, 450, 280, (230, 230, 230), iris=(200, 30, 30), pupil=(0, 0, 0), line=10)
    _fit(d, (1060, 250), "OXYGEN FACILITY 01", 130, 1250, WHITE)
    _fit(d, (1060, 430), "SUBJECT HOLDING - LEVEL 9", 96, 1250, (255, 70, 70))
    _fit(d, (1060, 600), "AUTHORIZED PERSONNEL ONLY", 72, 1200, YEL, BOLD)
    _t(d, (1060, 715), "EST. 2004", 56, (180, 180, 180), BOLD)
    return im


def sign_level():
    W, H = 1400, 600
    im = Image.new("RGB", (W, H), (30, 32, 30))
    d = ImageDraw.Draw(im)
    d.rectangle([12, 12, W - 12, H - 12], outline=YEL, width=12)
    _t(d, (520, 200), "LEVEL 9", 150, YEL)
    _t(d, (520, 400), "MAIN CHAMBER", 100, WHITE)
    d.polygon([(1080, 160), (1280, 300), (1080, 440), (1080, 360), (960, 360), (960, 240), (1080, 240)], fill=YEL)
    return im


def sign_power():
    W, H = 800, 1000
    im = Image.new("RGB", (W, H), (40, 42, 46))
    d = ImageDraw.Draw(im)
    d.rectangle([10, 10, W - 10, H - 10], outline=YEL, width=12)
    _t(d, (W / 2, 120), "MAIN POWER", 96, WHITE)
    _t(d, (W / 2, 300), "ON", 140, (90, 230, 120))
    _t(d, (W / 2, 800), "OFF", 140, (255, 60, 60))
    _t(d, (W / 2, 930), "NEVER TURN OFF", 52, YEL, BOLD)
    return im


def hazard():
    W, H = 1024, 256
    im = Image.new("RGB", (W, H), (20, 20, 20))
    d = ImageDraw.Draw(im)
    for x in range(-256, W + 256, 128):
        d.polygon([(x, 0), (x + 64, 0), (x + 64 + H, H), (x + H, H)], fill=YEL)
    return im


def main():
    os.makedirs(OUT, exist_ok=True)
    jobs = {
        "ox_logo": logo(),
        "ox_ad1": ad("HOVER", "PIZZA", (180, 20, 120), (255, 80, 200)),
        "ox_ad2": ad("BLOX", "COLA", (20, 60, 180), (60, 200, 255)),
        "ox_ad3": ad("SKY", "TRAIN", (150, 90, 0), (255, 200, 40)),
        "ox_fail": red_screen("OXYGEN FAILURE", "10:00", "MINUTES OF AIR REMAINING"),
        "ox_t8": red_screen("OXYGEN FAILURE", "08:00", "MINUTES OF AIR REMAINING"),
        "ox_t5": red_screen("OXYGEN FAILURE", "05:00", "MINUTES OF AIR REMAINING"),
        "ox_t1": red_screen("OXYGEN FAILURE", "01:00", "LAST MINUTE OF AIR"),
        "ox_t10s": red_screen("OXYGEN FAILURE", "00:10", "SECONDS OF AIR REMAINING"),
        "ox_t9s": red_screen("OXYGEN FAILURE", "00:09", "SECONDS OF AIR REMAINING"),
        "ox_t8s": red_screen("OXYGEN FAILURE", "00:08", "SECONDS OF AIR REMAINING"),
        "ox_restored": restored(),
        "ox_awake": awake(),
        "ox_phone": phone(),
        "ox_warn": warn(),
        "ox_sign_tower": sign_tower(),
        "ox_sign_facility": sign_facility(),
        "ox_sign_level": sign_level(),
        "ox_sign_power": sign_power(),
        "ox_hazard": hazard(),
    }
    for k, im in jobs.items():
        im.save(os.path.join(OUT, k + ".png"))
    print("wrote %d Episode 005 pictures" % len(jobs))


if __name__ == "__main__":
    main()
