"""Papers, signs and screens for Episode 003 (Never Look at the Moon After Midnight).

    python bounce/tools/make_ep003_papers.py        -> assets/generated/story/*.png

missing_emily.png       MISSING: EMILY, AGE 7, LAST SEEN OCTOBER 1986 (her portrait from the thumbnails)
missing_wall.png        twelve MISSING posters on one board: "12 MISSING IN 7 DAYS"
newspaper_1986.png      THE MAPLE GAZETTE, 1986: SCIENTISTS CONFIRM THE MOON HAS DISAPPEARED (an empty night sky)
sign_moon_rule.png      EMERGENCY RULE: DO NOT LOOK AT THE MOON AFTER MIDNIGHT (+ _old: 40 years later, rusty)
banner_moon_rule.png    the mayor's banner
clock_1155.png          a red digital "11:55" (the town alarm clock)
phone_photo.png         the photo Jake receives (made by make_phone_photo() from a render of the roof from above)
"""
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageOps

import make_story_papers as P

OUT = P.OUT
font, BLACK, BOLD, SERIF = P.font, P.BLACK, P.BOLD, P.SERIF


def missing_emily(small=False):
    W, H = 600, 800
    im = P.paper(W, H, seed=86)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 150], fill=(206, 28, 36))
    P._centre(d, 22, "MISSING", font(BLACK, 112), (255, 255, 255), W)
    ph = P.portrait("emma", (380, 330))
    im.paste(ph, ((W - 380) // 2, 178))
    d.rectangle([(W - 380) // 2 - 4, 174, (W + 380) // 2 + 4, 512], outline=(30, 30, 30), width=5)
    y = P._centre(d, 532, "EMILY", font(BLACK, 80), (20, 20, 20), W) + 14
    y = P._centre(d, y, "AGE 7", font(BOLD, 34), (60, 60, 60), W) + 16
    y = P._centre(d, y, "LAST SEEN OCTOBER 1986", font(BLACK, 38), (206, 28, 36), W) + 14
    y = P._centre(d, y, "SHE SAID THE MOON WAS BLINKING", font(BOLD, 24), (60, 60, 60), W) + 10
    P._centre(d, y, "CALL MAPLE TOWN POLICE  555-0142", font(BOLD, 24), (20, 20, 20), W)
    return P.age(im, 0.9, seed=7)


def missing_wall():
    W, H = 1600, 1100
    im = Image.new("RGB", (W, H), (120, 92, 62))
    d = ImageDraw.Draw(im)
    rs = random.Random(12)
    for k in range(400):                                             # cork
        x, y = rs.randrange(W), rs.randrange(H)
        d.ellipse([x, y, x + 4, y + 4], fill=(100 + rs.randint(0, 30), 76, 50))
    d.rectangle([0, 0, W, 130], fill=(30, 30, 30))
    P._centre(d, 20, "12 MISSING IN 7 DAYS", font(BLACK, 90), (255, 230, 120), W)
    kids = ["emma", "oliver", "mia", "lucas", "jake", "driver"]
    names = ["EMILY", "TOMMY", "RUTH", "LEO", "SAM", "OFFICER HAYES", "MARY", "BEN", "ANNA", "PAUL", "JOE", "LILY"]
    pw, ph = 330, 300
    for k in range(12):
        c, r = k % 4, k // 4
        x, y = 50 + c * (pw + 60), 160 + r * (ph + 10)
        card = P.paper(pw, ph - 20, seed=k + 3)
        cd = ImageDraw.Draw(card)
        cd.rectangle([0, 0, pw, 46], fill=(206, 28, 36))
        P._centre(cd, 6, "MISSING", font(BLACK, 34), (255, 255, 255), pw)
        if k < 6:
            por = P.portrait(kids[k], (180, 150))
        else:
            por = Image.new("RGB", (180, 150), (170, 170, 170))
            pd = ImageDraw.Draw(por)
            pd.ellipse([60, 22, 120, 82], fill=(90, 90, 90))
            pd.rectangle([40, 86, 140, 150], fill=(90, 90, 90))
            P._centre(pd, 46, "?", font(BLACK, 40), (230, 230, 230), 180)
        card.paste(ImageOps.grayscale(por).convert("RGB"), ((pw - 180) // 2, 56))
        P._centre(cd, 214, names[k], P._fit(cd, names[k], BLACK, 34, pw - 20), (20, 20, 20), pw)
        P._centre(cd, 252, "OCT 1986", font(BOLD, 20), (80, 80, 80), pw)
        card = P.age(card, 0.6, seed=k)
        card = card.rotate(rs.uniform(-4, 4), expand=True, fillcolor=(120, 92, 62))
        im.paste(card, (x, y))
        d.ellipse([x + pw // 2 - 8, y + 2, x + pw // 2 + 8, y + 18], fill=(200, 30, 30))
    return im


def newspaper_1986():
    W, H = 900, 1200
    im = P.paper(W, H, base=(238, 232, 214), seed=19, grain=8)
    d = ImageDraw.Draw(im)
    P._centre(d, 30, "THE MAPLE GAZETTE", P._fit(d, "THE MAPLE GAZETTE", SERIF, 92, W - 80), (25, 25, 25), W)
    d.line([(40, 140), (W - 40, 140)], fill=(25, 25, 25), width=4)
    d.text((44, 150), "OCTOBER 22, 1986", font=font(BOLD, 24), fill=(40, 40, 40))
    d.text((W - 230, 150), "PRICE 25 CENTS", font=font(BOLD, 24), fill=(40, 40, 40))
    d.line([(40, 186), (W - 40, 186)], fill=(25, 25, 25), width=2)
    y = 200
    for ln in ("SCIENTISTS CONFIRM", "THE MOON HAS", "DISAPPEARED"):
        y = P._centre(d, y, ln, P._fit(d, "SCIENTISTS CONFIRM", SERIF, 104, W - 70), (12, 12, 12), W) + 10
    y += 14
    sky = Image.new("RGB", (820, 380), (14, 16, 22))                # the night sky where the moon should be
    sd = ImageDraw.Draw(sky)
    rs = random.Random(4)
    for k in range(260):
        x, yy = rs.randrange(820), rs.randrange(380)
        r = rs.choice([1, 1, 1, 2])
        sd.ellipse([x, yy, x + r, yy + r], fill=(230, 230, 230))
    for a in range(0, 360, 14):                                      # a dashed circle: "WHERE IT WAS"
        import math
        x0, y0 = 410 + 120 * math.cos(math.radians(a)), 190 + 120 * math.sin(math.radians(a))
        x1, y1 = 410 + 120 * math.cos(math.radians(a + 8)), 190 + 120 * math.sin(math.radians(a + 8))
        sd.line([(x0, y0), (x1, y1)], fill=(230, 230, 230), width=5)
    sd.text((330, 175), "?", font=font(BLACK, 60), fill=(230, 230, 230))
    sky = ImageOps.colorize(ImageOps.grayscale(sky), (20, 16, 12), (236, 226, 200))
    im.paste(sky, (40, y))
    d.rectangle([40, y, 860, y + 380], outline=(25, 25, 25), width=3)
    d.text((44, y + 390), "Observatories report an empty sky. \"What people see is not the moon,\" says one astronomer.",
           font=font(BOLD, 18), fill=(40, 40, 40))
    rs = random.Random(8)
    y0 = y + 430
    for col in range(3):
        x0 = 40 + col * 280
        for row in range((H - y0 - 40) // 16):
            w = rs.randint(200, 260) if row % 9 != 8 else rs.randint(80, 160)
            d.rectangle([x0, y0 + row * 16, x0 + w, y0 + row * 16 + 7], fill=(95, 90, 82))
    return P.age(im, 1.0, seed=11)


def rule_sign(old=False):
    W, H = 1400, 1000
    im = Image.new("RGB", (W, H), (190, 30, 34))
    d = ImageDraw.Draw(im)
    d.rectangle([24, 24, W - 25, H - 25], outline=(255, 255, 255), width=18)
    d.rectangle([60, 60, W - 61, 230], fill=(255, 255, 255))
    P._centre(d, 92, "EMERGENCY RULE", font(BLACK, 120), (190, 30, 34), W)
    y = 290
    for ln in ("DO NOT LOOK", "AT THE MOON", "AFTER MIDNIGHT"):
        y = P._centre(d, y, ln, P._fit(d, "AFTER MIDNIGHT", BLACK, 150, W - 170), (255, 255, 255), W) + 26
    P._centre(d, y + 20, "BY ORDER OF THE MAYOR  -  1986", font(BOLD, 52), (255, 228, 160), W)
    if old:
        im = P.age(im, 1.0, seed=40)
        im = Image.blend(im, Image.new("RGB", im.size, (120, 70, 40)), 0.18)
    return im


def banner():
    W, H = 2400, 520
    im = Image.new("RGB", (W, H), (20, 24, 40))
    d = ImageDraw.Draw(im)
    d.rectangle([12, 12, W - 13, H - 13], outline=(255, 210, 60), width=16)
    P._centre(d, 60, "EMERGENCY RULE", font(BLACK, 150), (255, 210, 60), W)
    P._centre(d, 260, "NEVER LOOK AT THE MOON AFTER MIDNIGHT", P._fit(d, "NEVER LOOK AT THE MOON AFTER MIDNIGHT",
                                                                   BLACK, 140, W - 120), (255, 255, 255), W)
    return im


def clock():
    W, H = 1000, 460
    im = Image.new("RGB", (W, H), (8, 8, 10))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([10, 10, W - 11, H - 11], radius=40, outline=(60, 60, 64), width=14)
    P._centre(d, 60, "11:55", font(BLACK, 300), (255, 40, 40), W)
    return im.filter(ImageFilter.GaussianBlur(0.6))


def make_phone_photo(src):
    """the photo Jake gets: a frame of the roof seen from the sky, inside a phone message screen."""
    W, H = 900, 1600
    im = Image.new("RGB", (W, H), (16, 18, 24))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 170], fill=(30, 33, 42))
    d.ellipse([40, 50, 120, 130], fill=(90, 90, 100))
    d.text((60, 62), "?", font=font(BLACK, 54), fill=(230, 230, 230))
    d.text((150, 52), "Unknown number", font=font(BOLD, 44), fill=(240, 240, 240))
    d.text((150, 108), "now", font=font(BOLD, 28), fill=(150, 150, 160))
    from PIL import ImageEnhance
    ph = Image.open(src).convert("RGB")
    ph = ImageEnhance.Brightness(ph).enhance(2.1)                    # a night photo, brightened by the phone
    ph = ImageEnhance.Contrast(ph).enhance(1.15)
    ph = ImageOps.fit(ph, (760, 1100), Image.LANCZOS)
    im.paste(ph, (70, 230))
    d.rounded_rectangle([66, 226, 834, 1334], radius=30, outline=(60, 60, 70), width=6)
    d.rounded_rectangle([70, 1380, 830, 1520], radius=50, fill=(40, 44, 56))
    d.text((110, 1420), "Message", font=font(BOLD, 40), fill=(130, 130, 140))
    return im


def main():
    os.makedirs(OUT, exist_ok=True)
    if len(sys.argv) > 2 and sys.argv[1] == "photo":
        make_phone_photo(sys.argv[2]).save(os.path.join(OUT, "phone_photo.png"))
        print("phone_photo.png")
        return
    missing_emily().save(os.path.join(OUT, "missing_emily.png"))
    missing_wall().save(os.path.join(OUT, "missing_wall.png"))
    newspaper_1986().save(os.path.join(OUT, "newspaper_1986.png"))
    rule_sign().save(os.path.join(OUT, "sign_moon_rule.png"))
    rule_sign(old=True).save(os.path.join(OUT, "sign_moon_rule_old.png"))
    banner().save(os.path.join(OUT, "banner_moon_rule.png"))
    clock().save(os.path.join(OUT, "clock_1155.png"))
    print("wrote Episode 003 papers to", OUT)


if __name__ == "__main__":
    main()
