"""Signs and papers for Episode 002 (Every Step Costs $1): pictures the 3D props show on their faces.

    python bounce/tools/make_ep002_papers.py        -> assets/generated/story/*.png

town_rule.png        the town's rule board: EVERY STEP -$1 / EVERY OBJECT YOU CARRY +$1 PER STEP
calendar_friday.png  a wall calendar, Monday to Thursday crossed out, FRIDAY circled
plan_paper.png       the hero's plan: 1 JUMPING  2 SKATEBOARD  3 CARRY BOOKS
ticket_fine.png      the police ticket: $50 FINE, SKATEBOARD PUSHING = STEPS
banner_no_toys.png   the mayor's banner: NO CARRYING TOYS!
banner_new_rule.png  the hero's banner: NEW RULE: THE MAYOR COMPLAINS = EVERYONE GETS $100
sold_sign.png        SOLD
shoe_sign.png        SHOE STORE (the shop's sign)
shoe_sale.png        99% OFF! PLEASE BUY SHOES
soldiers_label.png   1000 TINY TOY SOLDIERS
"""
import os

from PIL import Image, ImageDraw

import make_story_papers as P

OUT = P.OUT


def card(w, h, bg, border=None, bw=0, radius=40):
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((0, 0, w - 1, h - 1), radius=radius, fill=bg, outline=border, width=bw)
    return im, d


def lines(d, W, y, items):
    for text, path, size, fill, stroke, sfill, gap in items:
        f = P._fit(d, text, path, size, W - 90)
        y = P._centre(d, y, text, f, fill, W, stroke=stroke, stroke_fill=sfill) + gap
    return y


def town_rule():
    W, H = 1400, 1000
    im, d = card(W, H, "#1f7a3a", "#f8e16c", 26, 50)
    d.rounded_rectangle((40, 40, W - 41, 210), radius=30, fill="#f8e16c")
    lines(d, W, 70, [("TOWN RULE #1", P.BLACK, 120, "#1f3b1f", 0, None, 0)])
    lines(d, W, 290, [("EVERY STEP:", P.BLACK, 110, "#ffffff", 0, None, 22),
                      ("-$1", P.BLACK, 170, "#ff5a4a", 8, "#3b0b0b", 60),
                      ("EVERY OBJECT YOU CARRY:", P.BLACK, 92, "#ffffff", 0, None, 22),
                      ("+$1 PER STEP", P.BLACK, 150, "#ffe01a", 8, "#3b2a00", 0)])
    im.save(os.path.join(OUT, "town_rule.png"))


def calendar():
    W, H = 1000, 1200
    im, d = card(W, H, "#ffffff", "#cbd5e1", 10, 30)
    d.rectangle((0, 0, W, 230), fill="#ef4444")
    lines(d, W, 50, [("THIS WEEK", P.BLACK, 120, "#ffffff", 0, None, 0)])
    days = ["MON", "TUE", "WED", "THU", "FRI"]
    for k, dy in enumerate(days):
        y = 290 + k * 175
        f = P.font(P.BLACK, 120 if dy != "FRI" else 150)
        d.text((150, y), dy if dy != "FRI" else "FRIDAY", font=f, fill="#1e293b")
        if dy != "FRI":
            d.line((120, y + 20, 520, y + 120), fill="#dc2626", width=22)
            d.line((120, y + 120, 520, y + 20), fill="#dc2626", width=22)
            d.text((620, y + 10), "-$60", font=P.font(P.BLACK, 100), fill="#dc2626")
        else:
            d.ellipse((90, y - 40, 900, y + 200), outline="#dc2626", width=16)
    im.save(os.path.join(OUT, "calendar_friday.png"))


def plan_paper():
    W, H = 1000, 1300
    im = Image.new("RGBA", (W, H), "#fefce8")
    d = ImageDraw.Draw(im)
    for y in range(230, H, 95):
        d.line((0, y, W, y), fill="#93c5fd", width=5)
    d.line((120, 0, 120, H), fill="#fca5a5", width=6)
    d.text((170, 70), "THE PLAN", font=P.font(P.ROUND, 150), fill="#1e3a8a")
    items = ["1. JUMPING", "2. SKATEBOARD", "3. CARRY BOOKS"]
    for k, t in enumerate(items):
        d.text((170, 330 + k * 270), t, font=P.font(P.ROUND, 110), fill="#111827")
    d.text((620, 1080), "$$$", font=P.font(P.ROUND, 150), fill="#16a34a")
    im.save(os.path.join(OUT, "plan_paper.png"))


def ticket():
    W, H = 1000, 640
    im, d = card(W, H, "#fff7d6", "#1e3a8a", 18, 20)
    d.rectangle((0, 0, W, 170), fill="#1e3a8a")
    lines(d, W, 40, [("POLICE TICKET", P.BLACK, 100, "#ffffff", 0, None, 0)])
    lines(d, W, 210, [("FINE: $50", P.BLACK, 190, "#dc2626", 0, None, 40),
                      ("SKATEBOARD PUSHING = STEPS", P.BLACK, 62, "#111827", 0, None, 0)])
    im.save(os.path.join(OUT, "ticket_fine.png"))


def banner(name, items, bg, border):
    W, H = 2400, 520
    im, d = card(W, H, bg, border, 22, 30)
    y = 60 if len(items) > 1 else 120
    lines(d, W, y, items)
    im.save(os.path.join(OUT, name + ".png"))


def simple(name, W, H, bg, items, border=None, bw=0):
    im, d = card(W, H, bg, border, bw, 36)
    y = (H - sum(it[2] for it in items) * 1.0) / 2
    lines(d, W, max(20, y), items)
    im.save(os.path.join(OUT, name + ".png"))


def main():
    os.makedirs(OUT, exist_ok=True)
    town_rule()
    calendar()
    plan_paper()
    ticket()
    banner("banner_no_toys", [("NO CARRYING TOYS!", P.BLACK, 260, "#ffffff", 10, "#7f1d1d", 0)], "#dc2626", "#fde047")
    banner("banner_new_rule", [("NEW RULE:", P.BLACK, 150, "#1f2937", 0, None, 18),
                               ("MAYOR COMPLAINS = EVERYONE GETS $100", P.BLACK, 140, "#15803d", 0, None, 0)],
           "#fde047", "#15803d")
    simple("sold_sign", 1200, 640, "#dc2626", [("SOLD!", P.BLACK, 330, "#ffffff", 12, "#7f1d1d", 0)], "#ffffff", 24)
    simple("shoe_sign", 2000, 520, "#7c3aed", [("SHOE STORE", P.BLACK, 280, "#fde047", 12, "#2e1065", 0)], "#fde047", 20)
    simple("shoe_sale", 900, 1100, "#facc15", [("99%", P.BLACK, 300, "#dc2626", 0, None, 10),
                                                 ("OFF!", P.BLACK, 240, "#dc2626", 0, None, 40),
                                                 ("PLEASE", P.BLACK, 120, "#111827", 0, None, 10),
                                                 ("BUY SHOES", P.BLACK, 120, "#111827", 0, None, 0)], "#dc2626", 18)
    simple("soldiers_label", 1400, 600, "#16a34a", [("1000", P.BLACK, 250, "#ffffff", 10, "#14532d", 10),
                                                      ("TINY TOY SOLDIERS", P.BLACK, 110, "#fde047", 0, None, 0)],
           "#fde047", 18)
    print("wrote Episode 002 signs to", OUT)


if __name__ == "__main__":
    main()
