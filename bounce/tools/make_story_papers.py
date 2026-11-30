"""Paper props for Episode 001 (Never Buy Ice Cream After Sunset): pictures the 3D props show on their faces.

    python bounce/tools/make_story_papers.py        -> assets/generated/story/*.png

missing_<kid>.png / missing_<kid>_old.png   MISSING posters with the kid's portrait (old = yellowed, twenty years)
newspaper_old.png                            THE MAPLE GAZETTE, twenty years ago: the truck and the smiling driver
crayon_drawing.png                           Emma's drawing: a very tall figure with long arms and a huge smile
sign_rule.png / sign_rule_rusty.png          NO ICE CREAM AFTER SUNSET (new, and rusty twenty years later)
banner_rule.png                              the mayor's banner
truck_photo.png, note_*.png, town_map.png    the officer's corkboard: photos, notes, a map with the route
face_<kid>.png                               faint round faces for the glowing music notes

Portraits come from bounce/out/thumbs/p_<kid>_close.png (bounce/tools/thumb.py, see PORTRAITS below); the newspaper
photo is assets/generated/story/src_truck_photo.png (a day render of the truck with the driver beside it).
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = os.path.join(ROOT, "assets", "generated", "story")
FONTS = os.path.join(ROOT, "assets", "fonts")
THUMBS = os.path.join(ROOT, "bounce", "out", "thumbs")
BLACK = os.path.join(FONTS, "Montserrat-900.ttf")
BOLD = os.path.join(FONTS, "Montserrat-800.ttf")
ROUND = os.path.join(FONTS, "Fredoka-var.ttf")
SERIF = next((p for p in ("/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf",
                          "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf", "C:/Windows/Fonts/timesbd.ttf")
              if os.path.exists(p)), BLACK)
KIDS = {"oliver": ("OLIVER", "AGE 8"), "mia": ("MIA", "AGE 7"), "lucas": ("LUCAS", "AGE 9"),
        "jake": ("JAKE", "AGE 11"), "emma": ("EMMA", "AGE 7")}


def font(path, size):
    f = ImageFont.truetype(path, size)
    if path == ROUND:                                                 # Fredoka is a variable font: use it bold
        try:
            f.set_variation_by_axes([650])
        except Exception:
            pass
    return f


def _centre(d, y, text, f, fill, W, stroke=0, stroke_fill=None):
    bb = d.textbbox((0, 0), text, font=f, stroke_width=stroke)
    d.text(((W - (bb[2] - bb[0])) / 2 - bb[0], y - bb[1]), text, font=f, fill=fill, stroke_width=stroke,
           stroke_fill=stroke_fill)
    return y + (bb[3] - bb[1])


def _fit(d, text, path, size, max_w):
    while size > 10:
        f = font(path, size)
        bb = d.textbbox((0, 0), text, font=f)
        if bb[2] - bb[0] <= max_w:
            return f
        size -= 2
    return font(path, size)


def paper(W, H, base=(246, 244, 236), seed=0, grain=6):
    rs = random.Random(seed)
    im = Image.new("RGB", (W, H), base)
    px = im.load()
    for _ in range(W * H // 30):
        x, y = rs.randrange(W), rs.randrange(H)
        v = rs.randint(-grain, grain)
        r, g, b = px[x, y]
        px[x, y] = (max(0, min(255, r + v)), max(0, min(255, g + v)), max(0, min(255, b + v)))
    return im


def age(im, amount=1.0, seed=1):
    """twenty years on a wall: yellowed, darker edges, a few stains and creases."""
    rs = random.Random(seed)
    W, H = im.size
    yellow = Image.new("RGB", (W, H), (214, 186, 120))
    im = Image.blend(im, yellow, 0.28 * amount)
    vig = Image.new("L", (W, H), 0)
    dv = ImageDraw.Draw(vig)
    for k in range(40):
        dv.rectangle([k * 2, k * 2, W - k * 2, H - k * 2], outline=int(150 * (1 - k / 40) * amount))
    im = Image.composite(Image.new("RGB", (W, H), (120, 92, 50)), im, vig.filter(ImageFilter.GaussianBlur(14)))
    st = Image.new("L", (W, H), 0)
    ds = ImageDraw.Draw(st)
    for _ in range(int(6 * amount)):
        x, y, r = rs.randrange(W), rs.randrange(H), rs.randint(20, 70)
        ds.ellipse([x - r, y - r, x + r, y + r], fill=rs.randint(40, 90))
    im = Image.composite(Image.new("RGB", (W, H), (150, 115, 60)), im, st.filter(ImageFilter.GaussianBlur(18)))
    d = ImageDraw.Draw(im)
    for _ in range(int(3 * amount)):                                  # creases
        if rs.random() < 0.5:
            y = rs.randrange(H // 5, H * 4 // 5)
            d.line([(0, y), (W, y + rs.randint(-8, 8))], fill=(200, 180, 140), width=3)
        else:
            x = rs.randrange(W // 5, W * 4 // 5)
            d.line([(x, 0), (x + rs.randint(-8, 8), H)], fill=(200, 180, 140), width=3)
    return im


def portrait(kid, size, bg=(170, 196, 222)):
    """head and shoulders from the thumbnail render, on a school-photo backdrop."""
    p = os.path.join(THUMBS, "p_%s_close.png" % kid)
    src = Image.open(p).convert("RGBA")
    W, H = src.size
    crop = src.crop((int(W * 0.14), 0, int(W * 0.86), int(H * 0.72)))
    crop = crop.resize(size, Image.LANCZOS)
    back = Image.new("RGB", size, bg)
    grad = Image.linear_gradient("L").resize(size)
    back = Image.composite(Image.new("RGB", size, tuple(int(c * 0.75) for c in bg)), back, grad)
    back.paste(crop, (0, 0), crop)
    return back


def missing(kid, old=False):
    W, H = 600, 800
    name, years = KIDS[kid]
    im = paper(W, H, seed=hash(kid) % 100)
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 150], fill=(206, 28, 36))
    _centre(d, 22, "MISSING", font(BLACK, 112), (255, 255, 255), W)
    ph = portrait(kid, (380, 330))
    im.paste(ph, ((W - 380) // 2, 178))
    d.rectangle([(W - 380) // 2 - 4, 174, (W + 380) // 2 + 4, 512], outline=(30, 30, 30), width=5)
    y = _centre(d, 532, name, font(BLACK, 76), (20, 20, 20), W) + 14
    y = _centre(d, y, years, font(BOLD, 34), (60, 60, 60), W) + 16
    y = _centre(d, y, "HAVE YOU SEEN ME?", font(BLACK, 40), (206, 28, 36), W) + 14
    y = _centre(d, y, "LAST SEEN NEAR HIS HOME AT NIGHT" if kid != "mia" else "LAST SEEN NEAR HER HOME AT NIGHT",
                font(BOLD, 22), (60, 60, 60), W) + 10
    _centre(d, y, "CALL MAPLE TOWN POLICE  555-0142", font(BOLD, 24), (20, 20, 20), W)
    if old:
        im = age(im, 1.0, seed=len(kid))
    return im


def newspaper():
    W, H = 900, 1200
    im = paper(W, H, base=(238, 232, 214), seed=3, grain=8)
    d = ImageDraw.Draw(im)
    _centre(d, 30, "THE MAPLE GAZETTE", _fit(d, "THE MAPLE GAZETTE", SERIF, 92, W - 80), (25, 25, 25), W)
    d.line([(40, 140), (W - 40, 140)], fill=(25, 25, 25), width=4)
    d.text((44, 150), "OCTOBER 14, 2006", font=font(BOLD, 24), fill=(40, 40, 40))
    d.text((W - 230, 150), "PRICE 50 CENTS", font=font(BOLD, 24), fill=(40, 40, 40))
    d.line([(40, 186), (W - 40, 186)], fill=(25, 25, 25), width=2)
    hf = _fit(d, "FREE ICE CREAM TRUCK", SERIF, 96, W - 80)
    y = _centre(d, 204, "FREE ICE CREAM TRUCK", hf, (15, 15, 15), W) + 8
    y = _centre(d, y + 6, "WHO IS THE MYSTERIOUS DRIVER?", _fit(d, "WHO IS THE MYSTERIOUS DRIVER?", SERIF, 54, W - 80),
                (40, 40, 40), W) + 18
    photo = Image.open(os.path.join(OUT, "src_truck_photo.png")).convert("RGB")
    photo = ImageOps.fit(photo, (520, 390), Image.LANCZOS, centering=(0.62, 0.5))
    sep = ImageOps.colorize(ImageOps.grayscale(photo), (40, 30, 20), (236, 226, 200))
    im.paste(sep, (40, y))
    d.rectangle([40, y, 560, y + 390], outline=(25, 25, 25), width=3)
    face = portrait("driver", (260, 260), bg=(200, 200, 200))
    face = ImageOps.colorize(ImageOps.grayscale(face), (40, 30, 20), (236, 226, 200))
    im.paste(face, (W - 300, y))
    d.rectangle([W - 300, y, W - 40, y + 260], outline=(25, 25, 25), width=3)
    d.text((W - 300, y + 270), "THE DRIVER. NOBODY", font=font(BOLD, 20), fill=(40, 40, 40))
    d.text((W - 300, y + 296), "KNOWS HIS NAME.", font=font(BOLD, 20), fill=(40, 40, 40))
    d.text((40, y + 400), "Every night at 11 PM the truck hands out free ice cream on Maple Street.",
           font=font(BOLD, 19), fill=(40, 40, 40))
    rs = random.Random(5)
    y0 = y + 446
    for col in range(3):                                              # columns of small grey text lines
        x0 = 40 + col * 280
        for row in range((H - y0 - 40) // 16):
            w = rs.randint(200, 260) if row % 9 != 8 else rs.randint(80, 160)
            d.rectangle([x0, y0 + row * 16, x0 + w, y0 + row * 16 + 7], fill=(95, 90, 82))
    return age(im, 0.85, seed=9)


def crayon_line(d, pts, colour, width=9, rs=None, passes=3):
    rs = rs or random.Random(1)
    for _ in range(passes):
        j = [(x + rs.uniform(-3, 3), y + rs.uniform(-3, 3)) for x, y in pts]
        d.line(j, fill=colour, width=width, joint="curve")


def crayon_fill(d, box, colour, rs, step=7):
    x0, y0, x1, y1 = box
    y = y0
    while y < y1:
        d.line([(x0 + rs.uniform(-4, 4), y), (x1 + rs.uniform(-4, 4), y + rs.uniform(-6, 6))], fill=colour, width=6)
        y += step


def crayon_drawing():
    W, H = 900, 700
    rs = random.Random(11)
    im = paper(W, H, base=(250, 250, 246), seed=4, grain=4)
    d = ImageDraw.Draw(im)
    crayon_line(d, [(0, 600), (W, 590)], (60, 150, 60), 12, rs)                     # grass
    crayon_fill(d, (0, 0, W, 90), (40, 40, 120), rs, 12)                             # night sky
    d.ellipse([760, 20, 840, 100], outline=(240, 220, 60), width=10)                 # moon
    crayon_fill(d, (60, 380, 400, 560), (244, 244, 244), rs)                         # the truck
    crayon_line(d, [(60, 380), (400, 380), (400, 560), (60, 560), (60, 380)], (230, 90, 160), 10, rs)
    crayon_line(d, [(60, 500), (400, 500)], (230, 90, 160), 8, rs)
    for cx in (130, 330):
        d.ellipse([cx - 38, 530, cx + 38, 606], fill=(30, 30, 30))
    d.text((110, 405), "ICE CREAM", font=font(ROUND, 46), fill=(230, 90, 160))
    # the tall figure: long thin body, very long arms down to the ground, white eyes, a huge red smile
    crayon_fill(d, (560, 170, 660, 470), (30, 30, 30), rs, 6)                         # body
    crayon_fill(d, (560, 470, 590, 600), (30, 30, 30), rs, 6)                         # legs
    crayon_fill(d, (630, 470, 660, 600), (30, 30, 30), rs, 6)
    crayon_line(d, [(560, 190), (500, 330), (470, 520), (455, 610)], (30, 30, 30), 14, rs)   # long arms
    crayon_line(d, [(660, 190), (720, 330), (750, 520), (765, 610)], (30, 30, 30), 14, rs)
    for x in (440, 455, 470):
        crayon_line(d, [(455, 610), (x - 10, 650)], (30, 30, 30), 6, rs)
    for x in (765, 780, 795):
        crayon_line(d, [(765, 610), (x + 10, 650)], (30, 30, 30), 6, rs)
    crayon_fill(d, (550, 60, 670, 175), (30, 30, 30), rs, 6)                          # head
    for ex in (580, 640):
        d.ellipse([ex - 17, 90, ex + 17, 124], fill=(255, 255, 255), outline=(250, 230, 70), width=5)
    crayon_line(d, [(548, 130), (575, 160), (610, 168), (645, 160), (672, 130)], (220, 30, 40), 10, rs)
    crayon_line(d, [(548, 130), (672, 130)], (220, 30, 40), 6, rs)
    for k in range(7):                                                                # teeth
        x = 560 + k * 16
        d.line([(x, 132), (x + 6, 146), (x + 12, 132)], fill=(255, 255, 255), width=4)
    crayon_fill(d, (540, 40, 680, 62), (245, 245, 245), rs, 5)                        # white cap
    d.text((60, 120), "HE IS", font=font(ROUND, 70), fill=(200, 30, 40))
    d.text((60, 205), "NOT HUMAN", font=font(ROUND, 70), fill=(200, 30, 40))
    d.text((W - 160, H - 60), "EMMA", font=font(ROUND, 40), fill=(60, 90, 200))
    return im


def sign(rusty=False):
    W, H = 800, 600
    im = Image.new("RGB", (W, H), (250, 250, 246))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([10, 10, W - 10, H - 10], 30, outline=(200, 30, 36), width=26)
    cx, cy, r = W // 2, 190, 120                                                      # crossed-out cone + moon
    d.polygon([(cx - 45, cy - 10), (cx + 45, cy - 10), (cx, cy + 105)], fill=(226, 168, 87), outline=(120, 80, 30))
    d.ellipse([cx - 55, cy - 90, cx + 55, cy + 5], fill=(255, 140, 180), outline=(170, 60, 100), width=5)
    d.ellipse([cx + 70, cy - 105, cx + 120, cy - 55], fill=(250, 220, 90))
    d.ellipse([cx + 85, cy - 112, cx + 132, cy - 66], fill=(250, 250, 246))
    d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(200, 30, 36), width=22)
    d.line([(cx - r * 0.7, cy + r * 0.7), (cx + r * 0.7, cy - r * 0.7)], fill=(200, 30, 36), width=22)
    y = _centre(d, 335, "NO ICE CREAM", _fit(d, "NO ICE CREAM", BLACK, 96, W - 90), (20, 20, 20), W) + 12
    y = _centre(d, y, "AFTER SUNSET", _fit(d, "AFTER SUNSET", BLACK, 96, W - 90), (200, 30, 36), W) + 18
    _centre(d, y, "BY ORDER OF THE MAYOR", font(BOLD, 30), (60, 60, 60), W)
    if rusty:
        rs = random.Random(21)
        im = Image.blend(im, Image.new("RGB", (W, H), (180, 160, 120)), 0.25)
        rust = Image.new("L", (W, H), 0)
        dr = ImageDraw.Draw(rust)
        for _ in range(140):
            x, y0 = rs.randrange(W), rs.randrange(H)
            if rs.random() < 0.7:                                                     # drips run down
                dr.line([(x, y0), (x + rs.randint(-4, 4), y0 + rs.randint(30, 200))], fill=rs.randint(60, 170),
                        width=rs.randint(2, 7))
            elif min(x, W - x, y0, H - y0) < 120:                                     # patches near the edges
                rr = rs.randint(10, 40)
                dr.ellipse([x - rr, y0 - rr * 0.6, x + rr, y0 + rr * 0.6], fill=rs.randint(90, 200))
        for x in (0, W):                                                              # rusted edges and bolts
            dr.rectangle([x - 40, 0, x + 40, H], fill=120)
        rust = rust.filter(ImageFilter.GaussianBlur(5))
        im = Image.composite(Image.new("RGB", (W, H), (128, 62, 28)), im, rust)
        d = ImageDraw.Draw(im)
        for _ in range(40):                                                           # scratches
            x, y0 = rs.randrange(W), rs.randrange(H)
            d.line([(x, y0), (x + rs.randint(-60, 60), y0 + rs.randint(-10, 10))], fill=(210, 200, 180), width=2)
    for bx, by in ((40, 40), (W - 40, 40), (40, H - 40), (W - 40, H - 40)):
        d.ellipse([bx - 10, by - 10, bx + 10, by + 10], fill=(140, 140, 140) if not rusty else (110, 60, 30))
    return im


def banner():
    W, H = 2000, 420
    im = Image.new("RGB", (W, H), (176, 24, 32))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 26], fill=(240, 200, 70))
    d.rectangle([0, H - 26, W, H], fill=(240, 200, 70))
    _centre(d, 70, "NO ICE CREAM AFTER SUNSET", _fit(d, "NO ICE CREAM AFTER SUNSET", BLACK, 220, W - 120),
            (255, 255, 255), W, stroke=6, stroke_fill=(90, 10, 16))
    _centre(d, 320, "A NEW RULE FOR MAPLE TOWN", font(BOLD, 54), (250, 220, 120), W)
    return im


def truck_photo():
    photo = Image.open(os.path.join(OUT, "src_truck_photo.png")).convert("RGB")
    photo = ImageOps.fit(photo, (500, 380), Image.LANCZOS)
    im = Image.new("RGB", (540, 480), (250, 250, 246))                                # a polaroid
    im.paste(photo, (20, 20))
    ImageDraw.Draw(im).text((30, 412), "THE TRUCK - 11 PM", font=font(ROUND, 34), fill=(40, 40, 120))
    return age(im, 0.5, seed=13)


def note(text, colour=(255, 240, 120), seed=0):
    rs = random.Random(seed)
    im = Image.new("RGB", (400, 400), colour)
    d = ImageDraw.Draw(im)
    y = 40
    for line in text.split("\n"):
        d.text((30 + rs.randint(-6, 6), y), line, font=font(ROUND, 52), fill=(30, 30, 90))
        y += 80
    return im


def town_map():
    W, H = 800, 600
    im = paper(W, H, base=(232, 236, 214), seed=8)
    d = ImageDraw.Draw(im)
    for y in (150, 330, 500):
        d.line([(0, y), (W, y + 20)], fill=(250, 250, 250), width=26)
    for x in (180, 430, 650):
        d.line([(x, 0), (x - 30, H)], fill=(250, 250, 246), width=22)
    rs = random.Random(2)
    for _ in range(60):
        x, y = rs.randrange(20, W - 40), rs.randrange(20, H - 40)
        d.rectangle([x, y, x + 24, y + 18], fill=(190, 170, 150))
    d.text((30, 20), "MAPLE TOWN", font=font(BLACK, 44), fill=(60, 60, 60))
    route = [(60, 160), (300, 170), (430, 330), (650, 350), (620, 510)]
    d.line(route, fill=(210, 30, 40), width=8, joint="curve")
    for (x, y) in route[1:4]:
        d.ellipse([x - 16, y - 16, x + 16, y + 16], outline=(210, 30, 40), width=6)
    d.text((660, 520), "11 PM", font=font(BLACK, 40), fill=(210, 30, 40))
    return im


def note_face(kid, colour=(255, 214, 240)):
    """a faint, round face for the glowing music notes (the note's colour around it)."""
    n = 256
    ph = portrait(kid, (n, n), bg=colour)
    ph = Image.blend(Image.new("RGB", (n, n), colour), ph, 0.55)
    mask = Image.new("L", (n, n), 0)
    ImageDraw.Draw(mask).ellipse([10, 10, n - 10, n - 10], fill=255)
    out = Image.new("RGB", (n, n), colour)
    out.paste(ph, (0, 0), mask.filter(ImageFilter.GaussianBlur(10)))
    return out


def main():
    os.makedirs(OUT, exist_ok=True)
    out = {}
    for kid in ("oliver", "mia", "lucas"):
        out["missing_%s_old" % kid] = missing(kid, old=True)
        out["missing_%s" % kid] = missing(kid)
    out["missing_jake"] = missing("jake")
    out["newspaper_old"] = newspaper()
    out["crayon_drawing"] = crayon_drawing()
    out["sign_rule"] = sign()
    out["sign_rule_rusty"] = sign(rusty=True)
    out["banner_rule"] = banner()
    out["truck_photo"] = truck_photo()
    out["note_11pm"] = note("EVERY NIGHT\n11 PM\nSAME SONG?", seed=1)
    out["note_melody"] = note("MELODY\nCHANGES\nAFTER EACH\nCHILD", (255, 200, 210), seed=2)
    out["town_map"] = town_map()
    for kid in ("oliver", "mia", "lucas", "jake"):
        out["face_%s" % kid] = note_face(kid)
    for nm, im in out.items():
        p = os.path.join(OUT, nm + ".png")
        im.save(p, optimize=True)
        print(p)


if __name__ == "__main__":
    main()
