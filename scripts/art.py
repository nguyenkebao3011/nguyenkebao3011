"""Drawing kit: palette, lettering, willow, water, kingfisher."""
import math
import os
import random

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
LEVELS = [C["idle"], "#1d6a86", "#2f9d8a", "#74cf72", "#d3f59b"]


def n(v):
    s = "%.1f" % v
    s = s[:-2] if s.endswith(".0") else s
    return "0" if s == "-0" else s.replace("0.", ".", 1) if s.lstrip("-").startswith("0.") else s


class Card:
    def __init__(self, w, h, title, desc, frame=True):
        self.w, self.h, self.title, self.desc = w, h, title, desc
        self.glyphs, self.defs, self.css, self.body = {}, [], [], []
        if frame:
            self.add('<rect width="%d" height="%d" rx="14" fill="%s"/>' % (w, h, C["card"]))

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
            n(x), n(y), k, k, fill or C["mist"], (" " + extra) if extra else "", "".join(out)))
        return w * k

    def heading(self, x, y, s, note=None):
        self.text(x, y, s, 27, "h")
        if note:
            self.text(x, y + 24, note, 13.5, "t", C["mute"])

    def svg(self):
        g = "".join('<path id="%s" d="%s"/>' % kv for kv in sorted(self.glyphs.items()) if kv[1])
        css = "".join(self.css) + "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"
        return ('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d" role="img">'
                "<title>%s</title><desc>%s</desc><style>%s</style><defs>%s%s</defs>%s</svg>\n" % (
                    self.w, self.h, self.w, self.h, esc(self.title), esc(self.desc), css, g,
                    "".join(self.defs), "".join(self.body)))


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
    card.style(".s{transform-box:fill-box;transform-origin:50% 0;animation:s 6s ease-in-out infinite alternate}"
               "@keyframes s{from{transform:rotate(-1.7deg)}to{transform:rotate(2.1deg)}}")


def curtain(card, rng, branch, count, lens, tones, size=12, lean=7, t0=.05, t1=1.0, bunch=3):
    """Strands hung along a branch (a cubic); neighbours sway together."""
    for start in range(0, count, bunch):
        stems, tone = "", {}
        for i in range(start, min(count, start + bunch)):
            t = t0 + (t1 - t0) * (i + rng.uniform(.1, .9)) / count
            x, y = bez(branch, t)
            ln = lens(t) * rng.uniform(.72, 1.1)
            stem, d = strand(rng, x, y, ln, rng.uniform(-lean, lean * .4), size * rng.uniform(.85, 1.1))
            c = rng.choice(tones)
            tone[c] = tone.get(c, "") + d
            stems += '<path d="%s" fill="none" stroke="%s" stroke-width=".9" opacity=".75"/>' % (stem, c)
        card.add('<g class="s" style="animation-delay:-%ss;animation-duration:%ss">%s%s</g>' % (
            n(rng.uniform(0, 9)), n(rng.uniform(5, 8.5)), stems,
            "".join('<path d="%s" fill="%s"/>' % (d, c) for c, d in tone.items())))


# --- sky and water ----------------------------------------------------------
def stars(card, rng, pos, count, colour, r=(.5, 1.5), twinkle=True):
    """Stars as zero-length round-capped strokes, grouped by size."""
    if twinkle:
        card.style(".w{animation:w 4s ease-in-out infinite alternate}@keyframes w{from{opacity:.25}to{opacity:1}}")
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
    card.style(".r{animation:r 5s ease-in-out infinite alternate}@keyframes r{from{transform:translateX(-5px);opacity:.45}to{transform:translateX(6px);opacity:1}}")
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
    card.add('<g transform="translate(%s %s) scale(%s %s)">' % (n(x), n(y), round(f, 3), round(s, 3)),
             # tail, body, breast
             '<path d="M10-16C17-9 20 0 21 13L13 14C10 4 5-5 1-10Z" fill="#17539e"/>'
             '<path d="M-14-46C-24-38-23-14-6-3C6 3 17-6 17-20C17-36 6-50-6-52Z" fill="%s"/>' % C["ember"],
             '<path d="M-15-44C-22-33-20-17-10-7C-16-18-15-32-8-42Z" fill="#ffb182"/>'
             # wing and back
             '<path d="M0-54C16-49 25-32 20-9C18-4 14-2 11-3C2-12-5-26-4-41Z" fill="#1f78d8"/>'
             '<path d="M3-40C14-33 20-20 18-5C15-3 13-3 11-4C5-14 1-26 3-40Z" fill="#17539e"/>'
             '<path d="M1-52C11-45 18-32 18-17C12-27 5-37-3-43Z" fill="#59b8ff"/>'
             # head
             '<path d="M-28-55C-28-68-17-76-5-75C8-74 15-64 13-53C11-44 2-40-8-41C-19-42-28-46-28-55Z" fill="#1f78d8"/>'
             '<path d="M-28-56C-27-68-17-76-5-75C6-74 13-67 13-57C5-64-14-66-28-56Z" fill="#59b8ff"/>'
             '<path d="M-27-54C-19-60-10-60-3-56C-8-49-19-46-26-50Z" fill="%s"/>' % C["ember"],
             '<path d="M-2-56C6-58 11-54 12-49C7-45 0-47-4-50Z" fill="%s"/>' % C["mist"],
             '<path d="M-26-49C-20-45-12-44-6-46C-9-39-18-38-23-42Z" fill="%s"/>' % C["mist"],
             # bill, eye, feet
             '<path d="M-25-57L-62-50L-25-50Z" fill="#0b1830"/><path d="M-26-52.5L-62-50L-25-48.5Z" fill="#c65a34"/>'
             '<circle cx="-16" cy="-58" r="4" fill="#050b1c"/><circle cx="-17.4" cy="-59.4" r="1.3" fill="%s"/>' % C["mist"],
             '<path d="M-5-4L-7 2M1-3L0 3" stroke="#c65a34" stroke-width="2.6" stroke-linecap="round"/></g>')


def paper_boat(card, x, y, s, cls="boat"):
    """Folded paper boat carrying a lit lantern."""
    card.style(".%s{animation:%s 9s ease-in-out infinite alternate}@keyframes %s{from{transform:translate(-9px,0) }to{transform:translate(12px,1.5px)}}" % (cls, cls, cls))
    card.define('<radialGradient id="lamp"><stop offset="0" stop-color="%s" stop-opacity=".75"/><stop offset="1" stop-color="%s" stop-opacity="0"/></radialGradient>' % (C["ember"], C["ember"]))
    card.add('<g class="%s"><g transform="translate(%s %s) scale(%s)">' % (cls, n(x), n(y), s),
             '<circle cx="0" cy="-16" r="44" fill="url(#lamp)"/>'
             '<path d="M-7 9h14M-12 14h24M-5 19h11M-9 25h17" stroke="%s" stroke-width="2" stroke-linecap="round" opacity=".6"/>' % C["ember"],
             '<path d="M-7-10h14l-1.5-15h-11z" fill="#ffc79f"/><path d="M-3-10h6l-.8-12h-4.4z" fill="#fff0dc"/>'
             '<path d="M-30-12L-13-6L0-14L13-6L30-12L19 5H-19Z" fill="%s"/>' % C["sky"],
             '<path d="M-30-12L-13-6L-19 5Z" fill="%s"/><path d="M30-12L13-6L19 5Z" fill="#5c9fe0"/><path d="M0-14L13-6L19 5H0Z" fill="#74b4ee"/></g></g>' % C["mist"])
