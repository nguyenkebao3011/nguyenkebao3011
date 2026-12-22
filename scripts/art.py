"""Drawing kit: palette, lettering, willow, water, kingfisher."""
import math
import os
import random
import re

from ttf import Font

HERE = os.path.dirname(os.path.abspath(__file__))
FONTS = {k: Font(os.path.join(HERE, "fonts", f), k) for k, f in {
    "h": "Lora-SemiBold.ttf", "i": "Lora-SemiBoldItalic.ttf",
    "b": "BeVietnamPro-Bold.ttf", "t": "BeVietnamPro-SemiBold.ttf"}.items()}

# Water (black, navy, blue) feeds Wood; green is Wood itself. White and metal
# tones belong to Metal, which cuts Wood, so the lightest ink is a blue mist.
C = dict(night="#050b1c", deep="#08142e", card="#071026", line="#16294f", idle="#142a52",
         river="#1b4fa3", azure="#3f9bff", sky="#8cc8ff", mist="#d6e8fb", mute="#8ba6cd",
         teal="#1f8f96", leaf="#4fae72", willow="#a5e06a", young="#d3f59b", ember="#ff8f5c")
# Cards are drawn once, in night colours. For readers on GitHub's light theme the
# same drawing is recoloured to daylight. Upper-case hex values (the kingfisher,
# the paper boat) are left alone; ink and fills have separate maps because the
# same green has to be darker as lettering than as a leaf.
DAY = {
    "card": {"071026": "eaf3fb", "071027": "cfe1f1", "0a1736": "eaf3fb", "0a1737": "cfe1f1", "16294f": "b5cde6",
             "a5e06a": "93d65f", "7cc0ff": "79bdf8", "7fdcc8": "6fd3bd", "ff8f5c": "ee7038",
             "142a52": "c9dbec", "1d6a86": "93d0bd", "2f9d8a": "58b283", "74cf72": "2f9150", "d3f59b": "14602f",
             "24508f": "a9c6e3", "1a3f7d": "3a6db0", "4a97e8": "9cc8f2",
             "2b6fd6": "8cc3f5", "0d2a5e": "2f5f9a", "24599f": "5c8fc9", "4d8fb0": "5f9cc4",
             "dbe9f0": "f7fbfe", "bfe0dc": "cfeadf", "a4dcae": "a3dba8",
             "3f9bff": "2f7fe0", "8cc8ff": "7ab9f3", "8dc8ff": "1f6fd6", "4b6aa3": "8da6cb"},
    "scene": {"040817": "86c2f4", "0a1c48": "bfe1fa", "17498f": "ecf7fd",
              "123b7c": "c6e4f9", "0a2152": "9accf1", "050e28": "72b3e7",
              "2a5fd0": "f3faff", "2fa3b8": "f3faff", "a9d6ff": "f3faff", "071338": "9ccbf3",
              "123a78": "a9d0ef", "0b2557": "82b6e0", "4a9af0": "f3faff", "8cc8ff": "f3faff", "3f7fd6": "5a9fdb",
              "cfe6ff": "fff4e2", "8dc8ff": "ffe6c4", "dcecfd": "ffd9ab",
              "eaf4ff": "0f3a80", "b9dcff": "1a5bb8", "6fb4ff": "2f86e6",
              "174a6b": "8fc4b4", "1b5a74": "82bda4", "1d6a72": "77b596",
              "2b8a72": "4a9f68", "3a9c70": "58ab60", "4fae72": "69b757",
              "a5e06a": "86cb45", "8fd468": "7cc447", "d3f59b": "b4e36c", "6cc36f": "5fb353",
              "0c2250": "4b5f86", "0a1a3a": "4b5f86", "3f8fe0": "a9cbea", "4a97e8": "a9cbea",
              "040b1f": "3f8a55", "11456a": "7cc46a", "040818": "ecf7fd"},
    "ink": {"d6e8fb": "12305e", "8ba6cd": "4a6690", "a5e06a": "2f7d2e", "7cc0ff": "1b62c4", "7fdcc8": "0f766e",
            "ffb48f": "b5440f", "e9f4ff": "12305e", "a9c6ea": "21447a"},
}
LEVELS = [C["idle"], "#1d6a86", "#2f9d8a", "#74cf72", "#d3f59b"]


def n(v):
    s = "%.1f" % v
    s = s[:-2] if s.endswith(".0") else s
    return "0" if s == "-0" else s.replace("0.", ".", 1) if s.lstrip("-").startswith("0.") else s


class Card:
    def __init__(self, w, h, title, desc, frame=True):
        self.w, self.h, self.title, self.desc = w, h, title, desc
        self.glyphs, self.defs, self.css, self.body = {}, [], [], []
        self.kind = "card"
        if frame:
            self.panel(C["card"], "#071027", 14)

    def panel(self, fill, edge, r):
        self.add('<rect x=".5" y=".5" width="%d" height="%d" rx="%d" fill="%s" stroke="%s"/>' % (
            self.w - 1, self.h - 1, r, fill, edge))

    def add(self, *s): self.body += s
    def define(self, *s): self.defs += s
    def style(self, *s): self.css += s

    def width(self, s, size, font="t", track=0):
        f = FONTS[font]
        return f.layout(s, track * f.upm / size)[1] * size / f.upm

    def text(self, x, y, s, size, font="t", fill=None, anchor="l", track=0, extra=""):
        f = FONTS[font]
        k = size / f.upm
        gl, w = f.layout(s, track / k)
        x -= {"l": 0, "m": w * k / 2, "r": w * k}[anchor]
        out = []
        for g, gx in gl:
            gid = "%s%x" % (font, g)
            if gid not in self.glyphs:
                self.glyphs[gid] = f.path(g)
            if self.glyphs[gid]:
                out.append('<use href="#%s" x="%d"/>' % (gid, round(gx)))
        self.add('<g transform="translate(%s %s) scale(%.4f -%.4f)" fill="%s"%s>%s</g>' % (
            n(x), n(y), k, k, "~" + (fill or C["mist"])[1:], (" " + extra) if extra else "", "".join(out)))
        return w * k

    def heading(self, x, y, s, note=None):
        self.text(x, y, s, 27, "h")
        if note:
            self.text(x, y + 24, note, 13.5, "t", C["mute"])

    def paint(self, s, day):
        fills, ink = (DAY[self.kind], DAY["ink"]) if day else ({}, {})
        s = re.sub("#([0-9a-f]{6})", lambda m: "#" + fills.get(m[1], m[1]), s)
        return re.sub("~([0-9a-f]{6})", lambda m: "#" + ink.get(m[1], m[1]), s)

    def svg(self, day=False):
        g = "".join('<path id="%s" d="%s"/>' % kv for kv in sorted(self.glyphs.items()) if kv[1])
        css = "".join(self.css) + "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
        return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" role="img">'
                "<title>%s</title><desc>%s</desc><style>%s</style><defs>%s%s</defs>%s</svg>\n" % (
                    self.w, self.h, self.w, self.h, esc(self.title), esc(self.desc), css, g,
                    self.paint("".join(self.defs), day), self.paint("".join(self.body), day)))


def esc(s): return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


# --- strokes ---------------------------------------------------------------
def bez(p, t):
    a, b, c, d = p
    u = 1 - t
    return tuple(u ** 3 * a[i] + 3 * u * u * t * b[i] + 3 * u * t * t * c[i] + t ** 3 * d[i] for i in (0, 1))


def tangent(p, t):
    x0, y0 = bez(p, max(0, t - .01))
    x1, y1 = bez(p, min(1, t + .01))
    return math.atan2(y1 - y0, x1 - x0)


def smooth(pts, close=False):
    """Catmull-Rom through points."""
    m = len(pts)
    d = "M%s %s" % (n(pts[0][0]), n(pts[0][1]))
    for i in range(m if close else m - 1):
        g = (lambda j: pts[j % m]) if close else (lambda j: pts[max(0, min(m - 1, j))])
        p0, p1, p2, p3 = g(i - 1), g(i), g(i + 1), g(i + 2)
        d += "C%s %s %s %s %s %s" % tuple(n(v) for v in (
            p1[0] + (p2[0] - p0[0]) / 6, p1[1] + (p2[1] - p0[1]) / 6,
            p2[0] - (p3[0] - p1[0]) / 6, p2[1] - (p3[1] - p1[1]) / 6, p2[0], p2[1]))
    return d + ("Z" if close else "")


def brush(p, w, steps=9):
    """Tapered stroke along a cubic; w(t) gives its width."""
    L, R = [], []
    for i in range(steps + 1):
        t = i / steps
        x, y = bez(p, t)
        a, h = tangent(p, t) + math.pi / 2, w(t) / 2
        L.append((x + math.cos(a) * h, y + math.sin(a) * h))
        R.append((x - math.cos(a) * h, y - math.sin(a) * h))
    return smooth(L) + "L" + smooth(R[::-1])[1:] + "Z"


def leaf(x, y, a, ln, wd):
    """Lance-shaped willow leaf from its stem point, pointing along angle a."""
    ca, sa = math.cos(a), math.sin(a)
    q = lambda u, v: "%s %s" % (n(u * ca - v * sa), n(u * sa + v * ca))
    return "M%s %sc%s %s %sc%s %s %sz" % (
        n(x), n(y), q(ln * .22, -wd * .72), q(ln * .62, -wd * .6), q(ln, 0),
        q(-ln * .32, wd * .5), q(-ln * .76, wd * .62), q(-ln, 0))


# --- willow ----------------------------------------------------------------
def strand(rng, x, y, ln, lean=0, size=12, gap=8.5):
    """One hanging branchlet: (stem path, leaves path)."""
    p = ((x, y), (x + lean * .7, y + ln * .22), (x + lean, y + ln * .6), (x + lean * .8, y + ln))
    d, k, side = "", 5.0, rng.choice((-1, 1))
    while k < ln:
        t = k / ln
        px, py = bez(p, t)
        s = size * (1.05 - .45 * t) * rng.uniform(.8, 1.15)
        d += leaf(px, py, tangent(p, t) + side * rng.uniform(.3, .62), s, s * .27)
        side = -side
        k += gap * rng.uniform(.75, 1.2)
    d += leaf(p[3][0], p[3][1] - 2, math.pi / 2 + rng.uniform(-.15, .15), size * .7, size * .2)
    stem = "M%s %sC%s" % (n(x), n(y), " ".join("%s %s" % (n(a), n(b)) for a, b in p[1:]))
    return stem, d


def sway(card):
    """Gusts blow right to left; each strand's delay follows its x, so the gust travels."""
    card.style(".s{transform-box:fill-box;transform-origin:50% 0;animation:s 8s ease-in-out infinite}"
               "@keyframes s{0%,to{transform:rotate(-2deg)}16%{transform:rotate(2deg)}28%{transform:rotate(0)}"
               "46%{transform:rotate(7deg)}58%{transform:rotate(4deg)}68%{transform:rotate(6deg)}88%{transform:rotate(-3.5deg)}}")


def gust(x, w=840, spread=2.6):
    """Negative delay for something at x: the right side is ahead of the left."""
    return -(8 + x / w * spread)


def curtain(card, rng, branch, count, lens, tones, size=12, lean=7, t0=.05, t1=1.0, bunch=3):
    """Strands hung along a branch (a cubic); neighbours sway together."""
    for start in range(0, count, bunch):
        stems, tone, at = "", {}, bez(branch, t0 + (t1 - t0) * (start + .5) / count)[0]
        for i in range(start, min(count, start + bunch)):
            t = t0 + (t1 - t0) * (i + rng.uniform(.1, .9)) / count
            x, y = bez(branch, t)
            ln = lens(t) * rng.uniform(.72, 1.1)
            stem, d = strand(rng, x, y, ln, rng.uniform(-lean, lean * .4), size * rng.uniform(.85, 1.1))
            c = rng.choice(tones)
            tone[c] = tone.get(c, "") + d
            stems += '<path d="%s" fill="none" stroke="%s" stroke-width=".9" opacity=".75"/>' % (stem, c)
        card.add('<g class="s" style="animation-delay:%ss">%s%s</g>' % (
            n(gust(at) + rng.uniform(-.35, .35)), stems,
            "".join('<path d="%s" fill="%s"/>' % (d, c) for c, d in tone.items())))


# --- sky and water ----------------------------------------------------------
def stars(card, rng, pos, count, colour, r=(.5, 1.5), twinkle=True):
    """Stars as zero-length round-capped strokes, grouped by size."""
    if twinkle:
        card.style(".w{animation:w 2.2s ease-in-out infinite alternate}@keyframes w{from{opacity:.12}to{opacity:1}}")
    groups = {}
    for _ in range(count):
        x, y = pos()
        k = min(3, int(rng.random() ** 2.6 * 4))
        groups.setdefault((k, rng.randrange(3) if twinkle and k else 9), []).append("M%s %sh0" % (n(x), n(y)))
    for (k, tw), d in sorted(groups.items()):
        w = r[0] + (r[1] - r[0]) * k / 3
        cls = "" if tw == 9 else ' class="w" style="animation-delay:-%ss"' % n(tw * 1.7 + k)
        card.add('<path d="%s" stroke="%s" stroke-width="%s" stroke-linecap="round" opacity="%s"%s/>' % (
            "".join(d), colour, n(w * 1.4), n(.45 + k * .18), cls))


def ripples(card, rng, cx, y0, y1, spread, count, colour, wmax=2.2, op=.8, keep=None):
    """Light broken up on water: dashes that widen toward the viewer."""
    card.style(".r{animation:r 3.6s ease-in-out infinite alternate}@keyframes r{from{transform:translateX(-11px);opacity:.35}to{transform:translateX(12px);opacity:1}}")
    g = [[], [], [], []]
    for i in range(count):
        t = rng.random() ** 1.25
        y = y0 + (y1 - y0) * t
        s = spread(t)
        x = cx(t) + rng.gauss(0, s * .42)
        ln = (3 + 26 * t) * rng.uniform(.4, 1.2)
        if keep and not keep(x, y):
            continue
        g[min(3, int(t * 4))].append("M%s %sh%s" % (n(x - ln / 2), n(y), n(ln)))
    for i, d in enumerate(g):
        if d:
            card.add('<path class="r" style="animation-delay:-%ss" d="%s" stroke="%s" stroke-width="%s" stroke-linecap="round" opacity="%s"/>' % (
                n(i * 1.4), "".join(d), colour, n(.6 + (wmax - .6) * (i + 1) / 4), op))


def kingfisher(card, x, y, s, flip=False):
    """Perched kingfisher facing left; (x, y) is where its feet hold the branch."""
    f = -s if flip else s
    card.style(".kb{animation:kb 7s ease-in-out infinite}@keyframes kb{0%,54%,to{transform:rotate(0)}58%,68%{transform:rotate(-9deg)}73%,82%{transform:rotate(5deg)}88%{transform:rotate(0)}}"
               ".kt{transform-origin:6px -12px;animation:kt 3.5s ease-in-out infinite}@keyframes kt{0%,70%,to{transform:rotate(0)}78%{transform:rotate(-16deg)}86%{transform:rotate(9deg)}}"
               ".ke{transform-origin:-16px -58px;animation:ke 4.2s infinite}@keyframes ke{0%,93%,to{transform:scaleY(1)}96%{transform:scaleY(.08)}}")
    card.add('<g transform="translate(%s %s) scale(%s %s)"><g class="kb">' % (n(x), n(y), round(f, 3), round(s, 3)),
             # tail, body, breast
             '<path class="kt" d="M10-16C17-9 20 0 21 13L13 14C10 4 5-5 1-10Z" fill="#17539e"/>'
             '<path d="M-14-46C-24-38-23-14-6-3C6 3 17-6 17-20C17-36 6-50-6-52Z" fill="%s"/>' % C["ember"].upper(),
             '<path d="M-15-44C-22-33-20-17-10-7C-16-18-15-32-8-42Z" fill="#ffb182"/>'
             # wing and back
             '<path d="M0-54C16-49 25-32 20-9C18-4 14-2 11-3C2-12-5-26-4-41Z" fill="#1f78d8"/>'
             '<path d="M3-40C14-33 20-20 18-5C15-3 13-3 11-4C5-14 1-26 3-40Z" fill="#17539e"/>'
             '<path d="M1-52C11-45 18-32 18-17C12-27 5-37-3-43Z" fill="#59b8ff"/>'
             # head
             '<path d="M-28-55C-28-68-17-76-5-75C8-74 15-64 13-53C11-44 2-40-8-41C-19-42-28-46-28-55Z" fill="#1f78d8"/>'
             '<path d="M-28-56C-27-68-17-76-5-75C6-74 13-67 13-57C5-64-14-66-28-56Z" fill="#59b8ff"/>'
             '<path d="M-27-54C-19-60-10-60-3-56C-8-49-19-46-26-50Z" fill="%s"/>' % C["ember"].upper(),
             '<path d="M-2-56C6-58 11-54 12-49C7-45 0-47-4-50Z" fill="%s"/>' % C["mist"].upper(),
             '<path d="M-26-49C-20-45-12-44-6-46C-9-39-18-38-23-42Z" fill="%s"/>' % C["mist"].upper(),
             # bill, eye, feet
             '<path d="M-25-57L-62-50L-25-50Z" fill="#0b1830"/><path d="M-26-52.5L-62-50L-25-48.5Z" fill="#c65a34"/>'
             '<g class="ke"><circle cx="-16" cy="-58" r="4" fill="#050b1c"/><circle cx="-17.4" cy="-59.4" r="1.3" fill="%s"/></g>' % C["mist"].upper(),
             '<path d="M-5-4L-7 2M1-3L0 3" stroke="#c65a34" stroke-width="2.6" stroke-linecap="round"/></g></g>')


def paper_boat(card, x, y, s, day=False, sail=(-40, 16)):
    """Folded paper boat carrying a lit lantern."""
    glow = .22 if day else .75
    hull = ("#F7FBFF", "#E3F0FC", "#BDD9F4", "#8DB9E6") if day else ("#D6E8FB", "#8CC8FF", "#74B4EE", "#5C9FE0")
    card.style(".bs{animation:bs 13s ease-in-out infinite alternate}@keyframes bs{from{transform:translate(%dpx,0)}to{transform:translate(%dpx,2px)}}" % (sail[1], sail[0]),
               ".br{animation:br 2.4s ease-in-out infinite alternate}@keyframes br{from{transform:rotate(-5deg)}to{transform:translateY(-1.5px) rotate(5deg)}}"
               ".bl{animation:bl 1.3s ease-in-out infinite alternate}@keyframes bl{from{opacity:.55}60%{opacity:.95}to{opacity:.8}}")
    card.define('<radialGradient id="lamp"><stop offset="0" stop-color="%s" stop-opacity="%s"/><stop offset="1" stop-color="%s" stop-opacity="0"/></radialGradient>' % (C["ember"], glow, C["ember"]))
    card.add('<g class="bs"><g transform="translate(%s %s) scale(%s)">' % (n(x), n(y), s),
             '<circle class="bl" cx="0" cy="-16" r="44" fill="url(#lamp)"/>'
             '<path d="M-7 9h14M-12 14h24M-5 19h11M-9 25h17" stroke="%s" stroke-width="2" stroke-linecap="round" opacity=".6"/><g class="br">' % C["ember"].upper(),
             '<path d="M-7-10h14l-1.5-15h-11z" fill="#ffc79f"/><path d="M-3-10h6l-.8-12h-4.4z" fill="#fff0dc"/>'
             '<path d="M-30-12L-13-6L0-14L13-6L30-12L19 5H-19Z" fill="%s"/>' % hull[1],
             '<path d="M-30-12L-13-6L-19 5Z" fill="%s"/><path d="M30-12L13-6L19 5Z" fill="%s"/>'
             '<path d="M0-14L13-6L19 5H0Z" fill="%s"/></g></g></g>' % (hull[0], hull[3], hull[2]))


# --- things carried by the wind ---------------------------------------------
def falling_leaves(card, rng, count, x, y, dx, dy, tones):
    """Leaves let go of the willow, tumble downwind and settle on the water."""
    card.style(".d{opacity:0;animation:d linear infinite}@keyframes d{0%{opacity:0;transform:translate(0,0)}5%{opacity:1}"
               "45%{transform:translate(calc(var(--x)*.38),calc(var(--y)*.5))}90%{opacity:1}to{opacity:0;transform:translate(var(--x),var(--y))}}"
               ".e{animation:e 1.7s ease-in-out infinite alternate}@keyframes e{from{transform:translate(-9px,3px) rotate(-55deg)}to{transform:translate(9px,-3px) rotate(75deg)}}")
    for i in range(count):
        t = rng.uniform(9, 14)
        card.add('<g transform="translate(%s %s)"><g class="d" style="--x:%spx;--y:%spx;animation-duration:%ss;animation-delay:-%ss">'
                 '<path class="e" style="animation-delay:-%ss" d="%s" fill="%s"/></g></g>' % (
                     n(rng.uniform(*x)), n(rng.uniform(*y)), n(rng.uniform(*dx)), n(rng.uniform(*dy)), n(t), n(t * (i + rng.random()) / count),
                     n(rng.uniform(0, 3)), leaf(-6, 0, 0, 13, 4.2), rng.choice(tones)))


def water_rings(card, spots, colour):
    """A drop, or a fish, now and then."""
    card.style(".o{opacity:0;transform-box:fill-box;transform-origin:50% 50%;animation:o 5.5s ease-out infinite}"
               "@keyframes o{0%{opacity:0;transform:scale(.05)}6%{opacity:.9}46%,to{opacity:0;transform:scale(1)}}")
    for i, (x, y, r) in enumerate(spots):
        for k in (0, .55):
            card.add('<ellipse class="o" style="animation-delay:%ss" cx="%s" cy="%s" rx="%s" ry="%s" fill="none" stroke="%s" stroke-width="1.5"/>' % (
                n(k - i * 1.9 - 6), x, y, r, n(r * .27), colour))


def shooting_stars(card, spots):
    card.define('<linearGradient id="trail"><stop offset="0" stop-color="#EAF4FF"/><stop offset="1" stop-color="#EAF4FF" stop-opacity="0"/></linearGradient>')
    card.style(".z{opacity:0;animation:z 9s linear infinite}@keyframes z{0%{opacity:0;transform:translate(0,0)}1.5%{opacity:1}7%{opacity:1}11%,to{opacity:0;transform:translate(-230px,104px)}}")
    for x, y, every, delay in spots:
        card.add('<g class="z" style="animation-duration:%ss;animation-delay:-%ss"><path d="M%d %dl74-33l-73 35.500Z" fill="url(#trail)"/></g>' % (every, delay, x, y))


def swallows(card, w, y):
    """Swallows and willows belong together in every spring poem."""
    card.style(".y{transform:translate(-90px,0);animation:y 17s linear infinite}@keyframes y{from{transform:translate(-40px,0)}22%%{transform:translate(200px,-14px)}48%%{transform:translate(480px,16px)}74%%{transform:translate(740px,-12px)}to{transform:translate(%dpx,6px)}}" % (w + 60),
               ".v{animation:v .42s ease-in-out infinite alternate}@keyframes v{from{transform:scaleY(1.15)}to{transform:scaleY(-.35)}}")
    for i, (dx, dy, k) in enumerate(((0, 0, 1), (-34, 13, .8), (-58, -7, .66))):
        card.add('<g class="y" style="animation-delay:-%ss"><g transform="translate(%d %d) scale(%s)">' % (n(6 + i * .15), dx, y + dy, k),
                 '<path class="v" style="animation-delay:-%ss" d="M0 1C-4-6-11-9-20-8C-12-6-7-2-3 3ZM0 1C4-6 11-9 20-8C12-6 7-2 3 3Z" fill="#1D3F74"/>' % n(i * .17),
                 '<path d="M9-1C5-3-3-2-7 1L-17-1L-11 2L-17 6L-6 4C0 6 6 4 9-1Z" fill="#1D3F74"/><path d="M8 0C5 3 0 4-4 3C0 2 4 1 8 0Z" fill="#F7FBFF"/></g></g>')


def clouds(card, spots):
    card.style(".c{animation:c 38s ease-in-out infinite alternate}@keyframes c{from{transform:translateX(-46px)}to{transform:translateX(70px)}}")
    for i, (x, y, k) in enumerate(spots):
        card.add('<g class="c" style="animation-delay:-%ss"><path transform="translate(%s %s) scale(%s)" d="M-60 12C-66 0-48-8-38-4C-34-20-8-24 0-10C10-20 32-14 32 0C48-6 66 2 60 12Z" fill="#F7FBFF" opacity=".75"/></g>' % (i * 13, x, y, k))
