"""The two painted banners: the willow under the sky river, and the quiet shore."""
import math
import random

from art import (C, Card, bez, brush, clouds, curtain, falling_leaves, kingfisher, leaf, n,
                 paper_boat, ripples, shooting_stars, smooth, stars, swallows, sway, water_rings)


def sky(card, w, h, horizon):
    card.kind = "scene"
    card.define('<linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#040817"/>'
                '<stop offset=".55" stop-color="#0a1c48"/><stop offset="1" stop-color="#17498f"/></linearGradient>',
                '<linearGradient id="water" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#123b7c"/>'
                '<stop offset=".5" stop-color="#0a2152"/><stop offset="1" stop-color="#050e28"/></linearGradient>',
                '<clipPath id="frame"><rect width="%d" height="%d" rx="14"/></clipPath>' % (w, h))
    card.add('<g clip-path="url(#frame)"><rect width="%d" height="%d" fill="url(#sky)"/>' % (w, horizon + 1))


def milky_way(card, rng, p, horizon, count, day):
    """p: cubic centre line falling from the top of the sky to the horizon."""
    d = "%s %sC" % (n(p[0][0]), n(p[0][1])) + " ".join("%s %s" % (n(a), n(b)) for a, b in p[1:])
    # stacked strokes, not a blur filter: cheap to repaint while the leaves move
    for col, wide, layers, op in (("#2a5fd0", 230, 16, .055), ("#2fa3b8", 130, 11, .05), ("#a9d6ff", 62, 9, .045)):
        card.add('<g fill="none" stroke="%s" stroke-linecap="round" opacity="1">%s</g>' % (col, "".join(
            '<path d="M%s" stroke-width="%s" opacity="%s"/>' % (d, n(wide * (i + 1) / layers), op) for i in range(layers))))
    if day:  # by day the band is a drift of thin cloud: no dust, no stars
        return
    q = [(x + 9, y + 5) for x, y in p]
    for i in range(6):  # the dust lane that splits the band
        card.add('<path d="%s" fill="#071338" opacity=".055"/>' % brush(q, lambda t: (4 + 5 * i) * math.sin(math.pi * t) ** 1.5))

    def in_band(sp):
        def f():
            while True:
                t = rng.random()
                x, y = bez(p, t)
                x, y = x + rng.gauss(0, sp), y + rng.gauss(0, sp * .7)
                if -4 < y < horizon - 2:
                    return x, y
        return f
    stars(card, rng, in_band(30), count, C["mist"], (.5, 1.7))
    card.style(".j{stroke-linecap:round;fill:none;animation:j linear infinite}@keyframes j{to{stroke-dashoffset:-420}}")
    for off, wd, gap, sec, op in ((-30, 1.6, 70, 26, .8), (-17, 2.3, 105, 20, 1), (-5, 1.5, 60, 23, .85), (8, 2.6, 140, 18, 1), (21, 1.7, 84, 25, .8)):
        card.add('<path class="j" d="M%s" stroke="#e4f2ff" stroke-width="%s" stroke-dasharray="0 %d" opacity="%s" style="animation-duration:%ss"/>' % (
            "%s %sC" % (n(p[0][0] + off), n(p[0][1])) + " ".join("%s %s" % (n(a + off * (1 - .2 * k)), n(b)) for k, (a, b) in enumerate(p[1:], 1)),
            wd, gap, op, sec))
    stars(card, rng, in_band(15), count // 2, "#bfe0ff", (.4, 1.1), False)


def hills(card, rng, w, y, amp, colour, step=60):
    pts = [(x, y - amp * (.35 + .65 * rng.random())) for x in range(-step, w + 2 * step, step)]
    card.add('<path d="%sL%d %dL%d %dZ" fill="%s"/>' % (smooth(pts), w + step, y + 14, -step, y + 14, colour))


# KAYBI, drawn as five letters of cut willow; cap height 100
LETTERS = [
    (74, [((6, 2), (3, 34), (4, 68), (7, 101)), ((62, 0), (44, 18), (24, 38), (9, 57)), ((24, 42), (36, 62), (50, 84), (69, 99))]),
    (80, [((38, 0), (28, 32), (16, 68), (0, 101)), ((38, 0), (49, 34), (60, 68), (75, 100)), ((14, 68), (30, 62), (46, 62), (62, 66))]),
    (72, [((0, 1), (9, 20), (20, 38), (34, 53)), ((68, -2), (57, 20), (45, 38), (34, 53)), ((34, 50), (33, 66), (33, 84), (35, 101))]),
    (69, [((6, 1), (3, 34), (4, 68), (7, 101)), ((9, 9), (62, -2), (56, 50), (9, 49)), ((9, 49), (76, 44), (68, 101), (10, 93))]),
    (18, [((9, 1), (6, 34), (7, 68), (10, 101))]),
]


def wordmark(card, x, y, h):
    k = h / 100
    card.define('<linearGradient id="ink" gradientUnits="userSpaceOnUse" x1="0" y1="%s" x2="0" y2="%s"><stop offset="0" stop-color="#eaf4ff"/>'
                '<stop offset=".55" stop-color="#b9dcff"/><stop offset="1" stop-color="#6fb4ff"/></linearGradient>' % (n(y), n(y + h)))
    d, ends = "", {}
    for li, (adv, strokes) in enumerate(LETTERS):
        for si, p in enumerate(strokes):
            q = [(x + a * k, y + b * k) for a, b in p]
            thin = (li, si) in ((1, 2),)
            big, small = (11, 6) if thin else (17.5, 9.5)
            d += brush(q, lambda t: k * (small + (big - small) * (math.sin(math.pi * min(1, .28 + t * .72)) ** .8 if si or li == 4 else 1 - .3 * t)))
            ends[li, si] = q
        x += (adv + 17) * k
    card.add('<path d="%s" fill="url(#ink)"/>' % d)
    # new leaves breaking from the cut ends
    card.style(".u{animation:u 2.8s ease-in-out infinite alternate}@keyframes u{from{transform:rotate(-9deg)}to{transform:rotate(13deg)}}")
    for key, t, angs in (((0, 1), 0, (-.95, -.15)), ((2, 1), 0, (-1.15, -.35, .35)), ((1, 0), 1, (2.7,)), ((3, 2), .62, (.35, -.35))):
        px, py = bez(ends[key], t)
        for i, a in enumerate(angs):
            card.add('<path class="u" style="transform-origin:%spx %spx;animation-delay:-%ss" d="%s" fill="%s"/>' % (
                n(px), n(py), n(i * .5 + px * .01), leaf(px + 2 * k * math.cos(a), py + 2 * k * math.sin(a), a, k * (30 - 5 * i), k * 8.5), C["willow"]))
    return x


def tree(card, rng, base, s=1.0, front=20):
    """Leaning willow. base: foot of the trunk."""
    bx, by = base
    P = lambda x, y: (bx + x * s, by + y * s)
    trunk = (P(0, 14), P(18, -50), P(-34, -96), P(-14, -178))
    limbs = [
        (P(-22, -118), P(-60, -190), P(-140, -214), P(-232, -176)),
        (P(-18, -160), P(-34, -222), P(-88, -246), P(-168, -226)),
        (P(-14, -170), P(8, -232), P(70, -244), P(128, -206)),
        (P(-6, -120), P(30, -170), P(84, -182), P(140, -150)),
        (P(-15, -165), P(-30, -206), P(-4, -250), P(56, -246)),
    ]
    back = ["#174a6b", "#1b5a74", "#1d6a72"]
    mid = ["#2b8a72", "#3a9c70", "#4fae72"]
    lit = [C["willow"], "#8fd468", C["young"], "#6cc36f"]
    curtain(card, rng, limbs[1], 27, lambda t: (176 - 90 * t) * s, back, 12, t0=.1)
    curtain(card, rng, limbs[4], 18, lambda t: (150 + 40 * t) * s, back, 12, t0=.1)
    curtain(card, rng, limbs[2], 18, lambda t: (190 - 20 * t) * s, back, 12)
    curtain(card, rng, limbs[3], 12, lambda t: 120 * s, back, 11)
    bark, edge = "#0c2250", "#4a97e8"
    for p, w0, w1 in ((trunk, 34, 17), (limbs[0], 14, 3), (limbs[1], 11, 2), (limbs[2], 13, 3), (limbs[3], 10, 2.5), (limbs[4], 10, 2)):
        card.add('<path d="%s" fill="%s"/>' % (brush(p, lambda t: s * (w0 + (w1 - w0) * t)), bark))
    rim = tuple((x - 13 * s, y) for x, y in trunk)
    card.add('<path d="%s" fill="%s" opacity=".8"/>' % (brush(rim, lambda t: s * 3.6 * math.sin(math.pi * t)), edge))
    for li in (0, 1):
        top = tuple((x, y - 4 * s) for x, y in limbs[li])
        card.add('<path d="%s" fill="%s" opacity=".55"/>' % (brush(top, lambda t: s * 2.4 * math.sin(math.pi * t)), edge))
    curtain(card, rng, limbs[1], 18, lambda t: (96 - 40 * t) * s, mid, 12, t0=.12)
    curtain(card, rng, limbs[4], 12, lambda t: 88 * s, mid, 12, t0=.2)
    curtain(card, rng, limbs[2], 15, lambda t: (120 + 30 * t) * s, mid, 13)
    curtain(card, rng, limbs[0], 24, lambda t: (108 + 46 * math.sin(t * 3)) * s, mid, 13, t0=.12)
    curtain(card, rng, limbs[0], front, lambda t: (92 + 52 * t) * s, lit, 14, t0=.2)
    curtain(card, rng, limbs[1], 9, lambda t: 58 * s, lit, 12, t0=.2)
    curtain(card, rng, limbs[2], 9, lambda t: 92 * s, lit, 13, t0=.25)
    curtain(card, rng, limbs[4], 6, lambda t: 60 * s, lit, 12, t0=.25)
    return limbs


def grass(card, rng, x0, x1, y, h, colour, count):
    d = ""
    for _ in range(count):
        x = rng.uniform(x0, x1)
        k = h * rng.uniform(.5, 1.2)
        b = rng.uniform(-7, 7)
        yy = y(x)
        d += "M%s %sQ%s %s %s %sQ%s %s %s %sZ" % tuple(n(v) for v in (
            x - 1.4, yy, x + b * .2, yy - k * .6, x + b, yy - k, x + b * .3 + 1, yy - k * .5, x + 1.4, yy))
    card.add('<path d="%s" fill="%s"/>' % (d, colour))


def hero(handle, role, day=False):
    w, h, hz = 840, 320, 214
    rng = random.Random(2027)
    c = Card(w, h, "KayBi", "A willow leans over a river %s, with a kingfisher in its branches and a small paper boat on the water. %s, @%s." % (
        "in daylight" if day else "under the Milky Way", role, handle), False)
    sway(c)
    sky(c, w, h, hz)
    if not day:
        stars(c, rng, lambda: (rng.uniform(0, w), rng.uniform(0, hz - 20)), 150, C["sky"], (.5, 1.3))
    band = ((250, -60), (330, 60), (420, 110), (452, 236))
    milky_way(c, rng, band, hz, 420, day)
    rng = random.Random(1130)  # same willow by day and by night
    if day:
        clouds(c, ((560, 44, .8), (140, 34, .55)))
        swallows(c, w, 30)
    else:
        shooting_stars(c, ((452, 14, 9, 8.6), (250, 10, 14, 6)))
    hills(c, rng, w, hz - 2, 38, "#123a78", 74)
    hills(c, rng, w, hz, 20, "#0b2557", 46)
    c.add('<rect y="%d" width="%d" height="%d" fill="url(#water)"/>' % (hz, w, h - hz))
    for i in range(9):
        k = 1 - i / 10
        c.add('<path d="M%d %dC%d 250 %d 290 %d 330H%dC%d 290 %d 250 %d %dZ" fill="#4a9af0" opacity=".06"/>' % (
            462 - 70 * k, hz, 462 - 60 * k, 470 - 90 * k, 480 - 140 * k, 480 + 140 * k, 470 + 90 * k, 462 + 60 * k, 462 + 70 * k, hz))
    ripples(c, rng, lambda t: 455 + 22 * t, hz + 3, h - 4, lambda t: 34 + 90 * t, 120, C["sky"])
    ripples(c, rng, lambda t: 300, hz + 6, h - 6, lambda t: 420, 46, "#3f7fd6", 1.4, .5)
    water_rings(c, ((250, 262, 34), (384, 298, 44), (120, 290, 38)), C["sky"])
    paper_boat(c, 456, 262, .82, day, (-74, 10))
    limbs = tree(c, rng, (704, 284))
    bank = lambda x: 288 - 20 * math.exp(-((x - 730) / 80) ** 2) + max(0, 610 - x) * .32
    pts = [(x, bank(x)) for x in range(520, 881, 30)]
    c.add('<path d="%sL880 330L500 330Z" fill="#040b1f"/>' % smooth(pts))
    grass(c, rng, 560, 840, lambda x: bank(x) + 3, 15, "#040b1f", 110)
    grass(c, rng, 590, 840, lambda x: bank(x) + 12, 11, "#11456a", 46)
    kx, ky = bez(limbs[0], .86)
    kingfisher(c, kx, ky - 1, .56)
    falling_leaves(c, rng, 11, (500, 690), (120, 190), (-330, -120), (90, 130), [C["willow"], C["young"], "#8fd468", "#6cc36f"])
    # fireflies
    c.style(".f{animation:f 4s ease-in-out infinite alternate}@keyframes f{0%{opacity:.1;transform:translate(0,0)}40%{opacity:1;transform:translate(14px,-12px)}to{opacity:.3;transform:translate(-9px,-26px)}}")
    for i in range(13):
        x, y = rng.uniform(540, 820), rng.uniform(222, 282)
        c.add('<circle class="f" style="animation-delay:-%ss" cx="%s" cy="%s" r="1.9" fill="%s"/>' % (n(i * 1.1), n(x), n(y), C["young"]))
    c.define('<linearGradient id="fade"><stop offset="0" stop-color="#040818" stop-opacity=".62"/><stop offset="1" stop-color="#040818" stop-opacity="0"/></linearGradient>')
    c.add('<rect width="430" height="%d" fill="url(#fade)"/>' % h)
    wordmark(c, 42, 66, 88)
    c.text(43, 196, role, 20, "h", C["mist"])
    c.text(43, 221, "@" + handle, 14, "t", "#7cc0ff")
    c.add("</g>")
    return c


def shore(line, sub, day=False):
    w, h, hz = 840, 270, 150
    rng = random.Random(1130)
    c = Card(w, h, line, "%s %s A kingfisher rests on a willow branch above calm water while a paper boat drifts under the %s." % (line, sub, "sun" if day else "moon"), False)
    sway(c)
    sky(c, w, h, hz)
    if not day:
        stars(c, rng, lambda: (rng.uniform(0, w), rng.uniform(0, hz - 16)), 230, C["sky"], (.5, 1.4))
    c.define('<radialGradient id="halo"><stop offset="0" stop-color="#8dc8ff" stop-opacity=".55"/><stop offset="1" stop-color="#8dc8ff" stop-opacity="0"/></radialGradient>')
    c.style(".h{transform-origin:640px 104px;animation:h 5s ease-in-out infinite alternate}@keyframes h{from{opacity:.6;transform:scale(.9)}to{opacity:1;transform:scale(1.1)}}")
    if not day:
        shooting_stars(c, ((560, 20, 11, 9.8),))
    c.add('<circle class="h" cx="640" cy="104" r="150" fill="url(#halo)"/><circle cx="640" cy="104" r="46" fill="#dcecfd"/>')
    if not day:
        c.add('<path d="M620 84a11 9 0 1 0 14 12a9 8 0 1 0-14-12zM652 112a13 11 0 1 0 13 14a10 9 0 1 0-13-14zM650 76a6 5 0 1 0 7 6a5 4 0 1 0-7-6z" fill="#b4d3f3" opacity=".75"/>')
    if day:
        clouds(c, ((470, 60, .7),))
        swallows(c, w, 74)
    hills(c, rng, w, hz - 2, 34, "#123a78", 90)
    hills(c, rng, w, hz, 17, "#0b2557", 52)
    c.add('<rect y="%d" width="%d" height="%d" fill="url(#water)"/>' % (hz, w, h - hz))
    ripples(c, rng, lambda t: 640, hz + 3, h - 4, lambda t: 46 + 70 * t, 110, "#cfe6ff")
    ripples(c, rng, lambda t: 380, hz + 5, h - 5, lambda t: 420, 60, "#3f7fd6", 1.5, .5, lambda x, y: x > 500 or y < 184)
    water_rings(c, ((400, 184, 30), (720, 226, 46), (250, 176, 26)), C["sky"])
    paper_boat(c, 560, 200, .95, day, (-34, 150))
    limb = ((-20, 36), (70, 10), (180, 24), (304, 88))
    twig = ((90, 22), (170, -4), (270, 0), (372, 22))
    curtain(c, rng, ((-20, -8), (120, -14), (260, -14), (420, -10)), 24, lambda t: 128 - 84 * t, ["#174a6b", "#1d6a72"], 12)
    curtain(c, rng, ((640, -12), (700, -12), (780, -12), (850, -12)), 11, lambda t: 40 + 74 * t, ["#1d6a72", "#2b8a72", C["leaf"]], 12)
    for p, a in ((limb, 15), (twig, 6)):
        c.add('<path d="%s" fill="#0a1a3a"/>' % brush(p, lambda t: a * (1 - .8 * t)))
    c.add('<path d="%s" fill="#3f8fe0" opacity=".6"/>' % brush(tuple((x, y - 4) for x, y in limb), lambda t: 2.6 * math.sin(math.pi * t)))
    curtain(c, rng, limb, 13, lambda t: 128 - 60 * t, [C["willow"], C["leaf"], "#6cc36f"], 14, t0=.08, t1=.62)
    curtain(c, rng, twig, 7, lambda t: 52, [C["leaf"], C["willow"]], 12, t0=.4)
    kx, ky = bez(limb, .9)
    kingfisher(c, kx, ky + 1, .74, True)
    falling_leaves(c, rng, 8, (60, 420), (30, 70), (-60, 190), (110, 150), [C["willow"], C["leaf"], "#6cc36f"])
    c.text(40, 220, line, 25, "h", "#e9f4ff")
    c.text(40, 244, sub, 13.5, "t", "#a9c6ea")
    c.add("</g>")
    return c
