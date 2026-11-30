"""Episode 002 story props (Every Step Costs $1), registered into proplib.BUILDERS on import.

Pictures come from assets/generated/story/<name>.png (bounce/tools/make_ep002_papers.py). Front = +y (the camera
side), base at z = 0, 1 unit = 1 stud. Sizes for framing / placing are in core/propinfo.py.

    palanquin     the mayor's carrying chair: a red-and-gold throne on a platform, two long gold poles (along y) at
                  shoulder height of the four bodyguards (x = +-2.3, z = 4.15); seat top z = 4.4
    coin_pile     a heap of gold "$" coins (top ~1.2): a baby sits on it
    sign_board    a picture on a board between two posts (opts image, w, h, top)
    banner2       a banner between two poles that unrolls (opts image, w, h, top; anim "unroll": [[t0, t1]])
    marble_bag    a burlap sack with colourful marbles on top (hand)
    money_bag     a fat tan sack with a green "$" (hand)
    fine_ticket   the police ticket: FINE $50 (hand)
    soldier_bin   a crate of tiny green toy soldiers with a 1000 TINY TOY SOLDIERS label
    book          one hardback book (opts color)
    cash_register a cash register whose screen says $0
    shoe_shelf    a wall shelf unit full of sneakers (opts n rows)
    sneaker       one sneaker (opts color)
"""
import math
import random

import proplib as PL
import proplib_ep001 as E1

GOLD, GOLD_D, RED = "#f5b800", "#c98400", "#d6283b"


def palanquin(k):
    k.box((3.6, 4.6, 0.45), (0, 0, 3.75), GOLD_D, rough=0.35)                     # platform
    k.box((3.8, 4.8, 0.18), (0, 0, 3.98), GOLD, rough=0.3)
    k.box((2.6, 2.2, 0.5), (0, 0.1, 4.2), RED, rough=0.55)                         # seat cushion
    k.box((3.0, 0.5, 3.0), (0, -1.25, 5.4), RED, rough=0.55)                       # back rest
    k.box((3.3, 0.6, 0.35), (0, -1.25, 7.0), GOLD, rough=0.3)
    k.sphere(0.32, (0, -1.25, 7.35), GOLD, rough=0.3)
    for x in (-1.45, 1.45):                                                        # arm rests
        k.box((0.4, 2.0, 0.9), (x, 0.0, 4.65), GOLD, rough=0.3)
        k.sphere(0.24, (x, 1.0, 5.15), GOLD, rough=0.3)
    for x in (-2.3, 2.3):                                                          # the carrying poles
        k.cyl(0.17, 11.5, (x, 0, 4.15), GOLD_D, rot=(90, 0, 0), rough=0.35)
        for y in (-5.75, 5.75):
            k.sphere(0.26, (x, y, 4.15), GOLD, rough=0.3)
    for x in (-1.6, 1.6):                                                          # struts poles -> platform
        k.box((1.4, 0.3, 0.3), (x * 1.18, 1.6, 4.05), GOLD_D, rough=0.35)
        k.box((1.4, 0.3, 0.3), (x * 1.18, -1.6, 4.05), GOLD_D, rough=0.35)
    k.box((1.6, 0.1, 0.5), (0, 2.42, 3.75), "#fff1a8", rough=0.3)                   # a little "$" plaque
    E1._text(k, "$", (0, 2.5, 3.62), 0.5, "#7a4a00", extrude=0.02)


def coin_pile(k, r=1.9, h=1.2):
    rng = random.Random(4)
    for i in range(140):
        a = rng.uniform(0, 2 * math.pi)
        d = r * math.sqrt(rng.random())
        z = h * (1 - (d / r) ** 2) * rng.uniform(0.55, 1.0)
        k.cyl(0.34, 0.08, (math.cos(a) * d, math.sin(a) * d, z + 0.04), GOLD if i % 3 else GOLD_D,
              rot=(rng.uniform(-25, 25), rng.uniform(-25, 25), 0), rough=0.3, emit=0.15, bevel=0.0, sides=14)
    k.cyl(r * 0.9, h * 0.75, (0, 0, h * 0.37), GOLD_D, r2=r * 0.35, rough=0.4, emit=0.1, sides=20)


def sign_board(k, image="sold_sign", w=4.0, h=2.2, top=6.5, post="#e2e8f0"):
    for x in (-w / 2 + 0.3, w / 2 - 0.3):
        k.box((0.3, 0.3, top), (x, -0.2, top / 2), post, rough=0.5)
    k.box((w + 0.2, 0.15, h + 0.2), (0, -0.05, top - h / 2), "#ffffff", rough=0.5, bevel=0.04)
    E1.image_plane(k, image, w, h, (0, 0.04, top - h / 2))


def banner2(k, image="banner_no_toys", w=12.0, h=2.6, top=9.0):
    for x in (-w / 2 - 0.3, w / 2 + 0.3):
        k.cyl(0.18, top + 0.6, (x, 0, (top + 0.6) / 2), "#c9a24a", rough=0.3)
        k.sphere(0.32, (x, 0, top + 0.75), "#e2bc5c", rough=0.3)
    roll = E1._pivot(k, "banner_roll", (0, 0, top))
    ob = E1.image_plane(k, image, w, h, (0, 0.02, top - h / 2))
    E1._under(ob, roll)
    bar = k.cyl(0.14, w + 0.6, (0, 0.02, top), "#7a5a3c", rot=(0, 90, 0), rough=0.6)
    bar.name = "banner_bar"


def marble_bag(k):
    k.sphere(0.62, (0, 0, 0.62), "#b08a5a", scale=(1.0, 0.85, 1.0), rough=0.95)
    k.cyl(0.36, 0.3, (0, 0, 1.22), "#9a7448", r2=0.5, rough=0.95)
    rng = random.Random(3)
    for i in range(16):
        a = rng.uniform(0, 2 * math.pi)
        d = rng.uniform(0, 0.38)
        k.sphere(0.13, (math.cos(a) * d, math.sin(a) * d, 1.35 + rng.uniform(0, 0.12)),
                 ["#ef4444", "#3b82f6", "#22c55e", "#eab308", "#a855f7", "#06b6d4"][i % 6], rough=0.1)


def money_bag(k):
    k.sphere(0.85, (0, 0, 0.8), "#c9a46a", scale=(1.0, 0.9, 1.0), rough=0.9)
    k.cyl(0.32, 0.4, (0, 0, 1.65), "#b38f58", r2=0.55, rough=0.9)
    k.cyl(0.36, 0.12, (0, 0, 1.5), "#6b4a24", rough=0.8)                         # the tie
    E1._text(k, "$", (0, 0.78, 0.8), 0.9, "#15803d", extrude=0.05)


def fine_ticket(k):
    E1.image_plane(k, "ticket_fine", 1.6, 1.02, (0, 0, 0.51))
    k.box((1.64, 0.02, 1.06), (0, -0.02, 0.51), "#e5e7eb", rough=0.9, bevel=0.0)


def soldier_bin(k):
    k.box((4.4, 3.0, 0.2), (0, 0, 0.1), "#8a5a36", rough=0.7)
    for (x, y, sx, sy) in ((0, 1.4, 4.4, 0.2), (0, -1.4, 4.4, 0.2), (2.1, 0, 0.2, 3.0), (-2.1, 0, 0.2, 3.0)):
        k.box((sx, sy, 2.0), (x, y, 1.0), "#a06a3e", rough=0.7)
    E1.image_plane(k, "soldiers_label", 3.2, 1.37, (0, 1.53, 1.0))
    k.box((4.0, 2.6, 1.6), (0, 0, 0.95), "#3f6212", rough=0.9)                    # the heap inside
    rng = random.Random(8)
    for i in range(70):
        x, y = rng.uniform(-1.9, 1.9), rng.uniform(-1.2, 1.2)
        z = 1.9 + 0.35 * (1 - (x / 2.0) ** 2) * rng.random()
        col = ["#4d7c0f", "#3f6212", "#65a30d"][i % 3]
        k.box((0.14, 0.14, 0.34), (x, y, z), col, rot=(rng.uniform(-60, 60), rng.uniform(-60, 60), 0),
              rough=0.6, bevel=0.0)
        k.box((0.12, 0.12, 0.12), (x, y, z + 0.24), col, rough=0.6, bevel=0.0)


def book(k, color="#ef4444"):
    k.box((1.0, 1.3, 0.28), (0, 0, 0.14), color, rough=0.6, bevel=0.03)
    k.box((0.9, 1.22, 0.2), (0.06, 0, 0.14), "#f8fafc", rough=0.9, bevel=0.0)


def cash_register(k, screen="$0"):
    k.box((2.0, 1.6, 0.9), (0, 0, 0.45), "#334155", rough=0.4)
    k.box((1.8, 1.0, 0.5), (0, -0.2, 1.05), "#475569", rough=0.4, rot=(-15, 0, 0))
    k.box((1.4, 0.3, 0.8), (0, -0.4, 1.75), "#1e293b", rough=0.4)
    k.box((1.2, 0.05, 0.55), (0, -0.23, 1.78), "#0b1220", rough=0.2)
    E1._text(k, screen, (0, -0.2, 1.7), 0.42, "#4ade80", emit=2.5, extrude=0.01)
    for i in range(3):
        for j in range(3):
            k.box((0.3, 0.25, 0.08), (-0.4 + i * 0.4, 0.1 + j * 0.3 - 0.2, 1.3 - j * 0.08), "#e2e8f0",
                  rough=0.5, bevel=0.0)


def sneaker(k, color="#ef4444"):
    k.box((0.7, 1.5, 0.22), (0, 0, 0.11), "#f8fafc", rough=0.6, bevel=0.06)
    k.box((0.62, 1.0, 0.45), (0, -0.2, 0.42), color, rough=0.55, bevel=0.1)
    k.box((0.6, 0.6, 0.3), (0, 0.42, 0.33), color, rough=0.55, bevel=0.1)
    k.box((0.64, 0.12, 0.08), (0, 0.15, 0.6), "#f8fafc", rough=0.6, bevel=0.0)


def shoe_shelf(k, rows=4, w=8.0):
    wood = "#8b5e3c"
    k.box((w, 1.6, 0.25), (0, 0, 0.12), wood, rough=0.6)
    for x in (-w / 2, w / 2):
        k.box((0.25, 1.6, rows * 1.6 + 0.4), (x, 0, (rows * 1.6 + 0.4) / 2), wood, rough=0.6)
    k.box((w, 0.2, rows * 1.6 + 0.4), (0, -0.8, (rows * 1.6 + 0.4) / 2), "#f5e6d3", rough=0.8)
    cols = ["#ef4444", "#3b82f6", "#22c55e", "#f59e0b", "#a855f7", "#ec4899", "#14b8a6", "#f97316"]
    rng = random.Random(6)
    for r in range(rows):
        z = 0.25 + r * 1.6
        k.box((w, 1.6, 0.18), (0, 0, z + 1.5), wood, rough=0.6)
        n = int(w / 1.05)
        for i in range(n):
            x = -w / 2 + 0.6 + i * (w - 1.2) / max(1, n - 1)
            c = cols[(i + r * 3) % len(cols)]
            ob = [None]
            k.box((0.55, 1.2, 0.2), (x, 0.1, z + 0.1), "#f8fafc", rough=0.6, bevel=0.05, rot=(0, 0, rng.uniform(-6, 6)))
            k.box((0.5, 0.8, 0.42), (x, -0.05, z + 0.4), c, rough=0.55, bevel=0.08)
            k.box((0.48, 0.45, 0.28), (x, 0.42, z + 0.32), c, rough=0.55, bevel=0.08)


PL.BUILDERS.update(palanquin=palanquin, coin_pile=coin_pile, sign_board=sign_board, banner2=banner2,
                   marble_bag=marble_bag, money_bag=money_bag, fine_ticket=fine_ticket, soldier_bin=soldier_bin,
                   book=book, cash_register=cash_register, sneaker=sneaker, shoe_shelf=shoe_shelf)
