"""The data cards. Every number on them comes from data.fetch()."""
import datetime as dt
import math
import random

from art import (C, LEVELS, Card, bez, brush, gust, kingfisher, leaf, n, smooth)

MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
W = 840


def day(s): return dt.date.fromisoformat(s)
def nice(d): return "%d %s %d" % (d.day, MONTHS[d.month - 1], d.year)
def plural(v, one, many=None): return "%s %s" % (format(v, ","), one if v == 1 else many or one + "s")


def season(d):
    """Last day of the year worth showing: this one, unless it has barely
    started and an earlier one grew more. The card always prints its dates."""
    days = {day(k): v for k, v in d["days"].items() if v}
    today = day(d["today"])
    split = today - dt.timedelta(weeks=52)
    new, old = [k for k in days if k > split], [k for k in days if k <= split]
    if not old or len(new) >= 10:
        return today
    end = min(today, max(max(old), day(d["created"]) + dt.timedelta(weeks=52)))
    past = sum(v for k, v in days.items() if end - dt.timedelta(weeks=52) <= k <= end)
    return end if past > sum(days[k] for k in new) else today


def button(label, order=0):
    probe = Card(1, 1, "", "", False)
    w = round(probe.width(label, 15, "b") + 48)
    c = Card(w, 42, label, label, False)
    c.define('<linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2a6fd6"/><stop offset="1" stop-color="#174a9c"/></linearGradient>')
    c.add('<path d="M20 1H%dV21A20 20 0 0 1 %d 41H1V21A20 20 0 0 1 20 1Z" fill="url(#g)"/>' % (w - 1, w - 20))
    c.define('<clipPath id="k"><path d="M20 1H%dV21A20 20 0 0 1 %d 41H1V21A20 20 0 0 1 20 1Z"/></clipPath>' % (w - 1, w - 20))
    c.style(".x{transform:translateX(-60px);animation:x 5s ease-in-out infinite}@keyframes x{0%%{transform:translateX(-60px)}24%%,to{transform:translateX(%dpx)}}" % (w + 60))
    c.add('<g clip-path="url(#k)"><path class="x" style="animation-delay:%ss" d="M0 42L18 0H42L24 42Z" fill="#cfe6ff" opacity=".38"/></g>' % n(order * .28 - 5))
    c.text(w / 2, 26.5, label, 15, "b", "#eaf4ff", "m")
    return c


def rings(d):
    """Growth rings: one ring per month since the account was opened."""
    h = 336
    days = {day(k): v for k, v in d["days"].items()}
    start, today = day(d["created"]), day(d["today"])
    months, y, m = [], start.year, start.month
    while (y, m) <= (today.year, today.month):
        months.append(((y, m), sum(v for k, v in days.items() if (k.year, k.month) == (y, m))))
        y, m = (y, m + 1) if m < 12 else (y + 1, 1)
    total = sum(days.values())
    active = sum(1 for v in days.values() if v)
    top_day = max(days, key=lambda k: (days[k], k))
    best = run = 0
    for k in sorted(days):
        run = run + 1 if days[k] else 0
        best = max(best, run)
    c = Card(W, h, "Growth rings", "%s since %s, drawn as the cross-section of a willow trunk with one ring per month." % (plural(total, "contribution"), nice(start)))

    rng = random.Random(3011)
    cx, cy, R = 172, 170, 134
    ph = [(k, rng.uniform(0, 6.3), a) for k, a in ((2, .03), (3, .022), (5, .010), (9, .004))]
    weight = [1.5 + math.sqrt(v) for _, v in months]
    core, unit = 9, (R - 9 - 9) / sum(weight)
    edges, r = [], core
    for q in weight:
        r += q * unit
        edges.append(r)

    def loop(rad, rough=0.0):
        pts = []
        for i in range(48):
            a = i / 48 * 2 * math.pi
            k = 1 + sum(amp * math.sin(f * a + p) for f, p, amp in ph) * (.35 + .65 * rad / R)
            k += rough * (rng.random() - .5)
            pts.append((cx + rad * k * math.cos(a) * 1.02, cy + rad * k * math.sin(a) * .98))
        return smooth(pts, True)

    c.style(".g{transform-origin:%dpx %dpx;opacity:0;animation:g 6s ease-out infinite}@keyframes g{0%%{opacity:0;transform:scale(.08)}18%%{opacity:.8}80%%,to{opacity:0;transform:scale(1)}}" % (cx, cy))
    c.define('<radialGradient id="glow"><stop offset=".6" stop-color="#2b6fd6" stop-opacity=".38"/><stop offset="1" stop-color="#2b6fd6" stop-opacity="0"/></radialGradient>')
    c.add('<circle cx="%d" cy="%d" r="166" fill="url(#glow)"/>' % (cx, cy))
    c.add('<path d="%s" fill="#0d2a5e"/><path d="%s" fill="#24599f"/>' % (loop(R, .035), loop(R - 5, .012)))
    peak = max(range(len(months)), key=lambda i: months[i][1])
    hi = max(1, months[peak][1])
    tones = ["#dbe9f0", "#bfe0dc", "#a4dcae", "#a5e06a"]
    for i in range(len(months) - 1, -1, -1):
        v = months[i][1]
        t = tones[0 if not v else 1 + min(2, int(2.99 * math.sqrt(v / hi)))]
        c.add('<path d="%s" fill="%s" stroke="#4d8fb0" stroke-width=".9"/>' % (loop(edges[i]), t))
    c.add('<path d="%s" fill="#4d8fb0"/>' % loop(core * .45))
    for k in range(3):
        c.add('<path class="g" style="animation-delay:-%ds" d="%s" fill="none" stroke="#3f9bff" stroke-width="3"/>' % (k * 2, loop(edges[-1] - 1)))
    for a, ln in ((.5, .8), (2.75, .62), (4.35, .5)):  # drying cracks
        p = lambda q, o=0: (cx + R * q * math.cos(a + o), cy + R * q * math.sin(a + o))
        c.add('<path d="%s" fill="#24599f" opacity=".75"/>' % brush((p(.96), p(.96 - ln * .15, .03), p(.96 - ln * .3, -.03), p(.96 - ln * .5)), lambda t: 3.6 * (1 - t) + .3))
    # label the widest ring
    mid = (edges[peak] + (edges[peak - 1] if peak else core)) / 2
    a = -.9
    px, py = cx + mid * math.cos(a), cy + mid * math.sin(a)
    (yy, mm), v = months[peak]
    if total:
        c.add('<path d="M%s %sL330 52H344" fill="none" stroke="%s" stroke-width="1.5"/><circle cx="%s" cy="%s" r="4.5" fill="%s"/>' % (n(px), n(py), C["ember"], n(px), n(py), C["ember"]))
        c.style(".p{transform-origin:%spx %spx;opacity:0;animation:p 2.4s ease-out infinite}@keyframes p{0%%{opacity:.9;transform:scale(1)}80%%,to{opacity:0;transform:scale(4)}}" % (n(px), n(py)))
        c.add('<circle class="p" cx="%s" cy="%s" r="4.5" fill="none" stroke="%s" stroke-width="1.2"/>' % (n(px), n(py), C["ember"]))
        c.text(350, 57, "%s %d, widest ring: %d" % (MONTHS[mm - 1], yy, v), 13.5, "t", "#ffb48f")

    x0 = 372
    c.text(x0, 104, "Growth rings", 27, "h")
    c.text(x0, 128, "One ring a month since %s %d. Busy months grow wider." % (MONTHS[start.month - 1], start.year), 13.5, "t", C["mute"])
    year = sum(v for k, v in days.items() if (today - k).days < 365)
    cells = [(total, "contributions", 1), (active, "active days", 0), (best, "days, longest streak", 0),
             (len(months), "rings so far", 0), (days[top_day], "most in one day", 0),
             (year, "in the last 12 months", 0) if season(d) == today else (len(d["repos"]), "public projects", 0)]
    for i, (v, lab, on) in enumerate(cells):
        x, y = x0 + (i % 3) * 152, 192 + (i // 3) * 82
        c.text(x, y, format(v, ","), 38, "b", C["willow"] if on else C["mist"])
        c.text(x, y + 21, lab, 13, "t", C["mute"])
    return c


SKILLS = [
    ("Frontend", "web and mobile", C["willow"], "#5fae4f", ["TypeScript", "JavaScript", "React", "React Native", "HTML", "CSS"]),
    ("Backend", "services and APIs", "#7cc0ff", "#2f7fd6", ["C#", "ASP.NET", "PHP", "Laravel", "Node.js", "Python", "Java"]),
    ("Data + tools", "stores and cubes", "#7fdcc8", "#25908c", ["SQL Server", "MySQL", "Oracle", "OLAP / MDX", "C / C++", "Git"]),
]


def branches():
    row, h = 104, 92 + 104 * 3
    c = Card(W, h, "Three branches", ". ".join("%s: %s" % (a, ", ".join(e)) for a, _, _, _, e in SKILLS))
    c.heading(32, 48, "Three branches")
    c.style(".l{animation:l 8s ease-in-out infinite}@keyframes l{0%,to{transform:rotate(-2deg)}18%{transform:rotate(2.5deg)}30%{transform:rotate(0)}46%{transform:rotate(6deg)}56%{transform:rotate(2deg)}66%{transform:rotate(5deg)}86%{transform:rotate(-4deg)}}")
    rng = random.Random(88)
    for i, (name, sub, light, dark, items) in enumerate(SKILLS):
        y = 70 + row * i + row / 2
        c.text(32, y + 1, name, 21, "h", light)
        c.text(32, y + 22, sub, 13, "t", C["mute"])
        p = ((172, y + 7), (330, y - 7), (560, y + 12), (816, y - 5))
        c.add('<path d="%s" fill="%s"/>' % (brush(p, lambda t: 6.5 * (1 - t) + 1.4, 14), dark))
        widths = [c.width(s, 14.5, "b") + 46 for s in items]
        # leaves alternate above and below; spread the stems so neighbours on a side never touch
        side = [k % 2 for k in range(len(items))]
        x, stem, last = 186, [], {0: 0, 1: 0}
        step = (806 - widths[-1] - 186) / (len(items) - 1)
        for k, wd in enumerate(widths):
            at = max(186 + step * k, last[side[k]])
            stem.append(at)
            last[side[k]] = at + wd + 8
        for k, (s, wd) in enumerate(zip(items, widths)):
            t = (stem[k] - 172) / 644
            bx, by = bez(p, t)
            up = -1 if side[k] == 0 else 1
            ang = up * 5 + rng.uniform(-1, 1)
            ln, hh = wd, 34
            d = "M0 0C%s %s %s %s %s 0C%s %s %s %s 0 0Z" % (n(ln * .2), n(-hh * .74), n(ln * .74), n(-hh * .7), n(ln), n(ln * .76), n(hh * .66), n(ln * .24), n(hh * .7))
            c.add('<path d="M%s %sq4 %s 10 %s" stroke="%s" stroke-width="2.2" fill="none"/>' % (n(bx), n(by), n(up * 13), n(up * 23), dark))
            c.add('<g transform="translate(%s %s) rotate(%s)"><g class="l" style="animation-delay:%ss"><path d="%s" fill="%s"/>'
                  '<path d="M3 0H%s" stroke="%s" stroke-width="1" opacity=".35"/>' % (n(bx + 9), n(by + up * 23), n(ang), n(gust(bx) - i * .5 - side[k] * .4), d, light, n(ln - 6), dark))
            c.text(ln / 2, 5, s, 14.5, "b", "#06122b", "m")
            c.add("</g></g>")
    return c


def curtain_card(d):
    """Contribution calendar as a willow curtain: a strand per week, a leaf per day."""
    h = 304
    days = {day(k): v for k, v in d["days"].items()}
    end = season(d)
    sunday = end - dt.timedelta(days=(end.weekday() + 1) % 7)
    first = sunday - dt.timedelta(weeks=52)
    grid = {first + dt.timedelta(days=i): 0 for i in range((end - first).days + 1)}
    for k in grid:
        grid[k] = days.get(k, 0)
    total = sum(grid.values())
    stars5 = set(sorted((k for k in grid if grid[k]), key=lambda k: (-grid[k], k))[:5])
    q = sorted(v for k, v in grid.items() if v and k not in stars5)
    cut = [q[int((len(q) - 1) * f)] for f in (.25, .55, .85)] if q else [1, 2, 3]
    level = lambda v: 0 if not v else 1 + sum(v > k for k in cut)
    c = Card(W, h, "The curtain", "%s between %s and %s. One strand is a week, one leaf is a day." % (plural(total, "contribution"), nice(first), nice(end)))
    c.heading(32, 48, "The curtain", "%s, %s %d to %s %d. One strand is a week, one leaf a day." % (
        plural(total, "contribution"), MONTHS[first.month - 1], first.year, MONTHS[end.month - 1], end.year))
    c.style(".s{transform-box:fill-box;transform-origin:50% 0;animation:s 6s ease-in-out infinite}@keyframes s{0%,to{transform:rotate(-2.2deg)}50%{transform:rotate(3.4deg)}}"
            ".b{transform-box:fill-box;transform-origin:50% 20%;animation:b 1.8s ease-in-out infinite alternate}@keyframes b{from{transform:scale(1)}to{transform:scale(1.4)}}")
    rng = random.Random(53)
    beam = ((-10, 112), (220, 84), (560, 118), (850, 88))
    x0, gap, dy = 40, 14.62, 17.6
    for w in range(53):
        x = x0 + w * gap
        y0 = bez(beam, (x + 10) / 860)[1] + 4
        ln = 7 * dy
        c.add('<g class="s" style="animation-delay:%ss"><path d="M%s %sq%s %s 0 %s" fill="none" stroke="#24508f" stroke-width="1"/>' % (
            n(-6 - w * .085), n(x), n(y0), n(rng.uniform(-2, 2)), n(ln / 2), n(ln + 2)))
        by = {}
        bloom = ""
        for i in range(7):
            k = first + dt.timedelta(days=w * 7 + i)
            if k not in grid:
                continue
            side = 1 if i % 2 else -1
            yy = y0 + 5 + i * dy
            shape = leaf(x, yy, math.pi / 2 - side * .3, 16.5, 7.4)
            if k in stars5:
                bloom += '<path class="b" style="animation-delay:-%ss" d="%s" fill="%s"/>' % (n(w * .37 % 1.8), shape, C["ember"])
            else:
                lv = level(grid[k])
                by[lv] = by.get(lv, "") + shape
        for lv, p in sorted(by.items()):
            c.add('<path d="%s" fill="%s"/>' % (p, LEVELS[lv]))
        c.add(bloom)
        c.add("</g>")
    c.add('<path d="%s" fill="#1a3f7d"/>' % brush(beam, lambda t: 10 - 5 * t, 14))
    c.add('<path d="%s" fill="#4a97e8" opacity=".6"/>' % brush(tuple((x, y - 3) for x, y in beam), lambda t: 2.2, 14))
    bx, by = bez(beam, .885)
    kingfisher(c, bx, by - 3, .7)
    seen = None
    for w in range(53):
        k = first + dt.timedelta(days=w * 7 + 6)
        if k.month != seen and k.day <= 7 and w < 51:
            c.text(x0 + w * gap - 4, 258, MONTHS[k.month - 1], 13, "t", C["mute"])
            seen = k.month
    lx = 598
    c.text(lx - 8, 287, "less", 13, "t", C["mute"], "r")
    for i, col in enumerate(LEVELS):
        c.add('<path d="%s" fill="%s"/>' % (leaf(lx + 4 + i * 15, 274, math.pi / 2 - .3, 16.5, 7.6), col))
    c.text(lx + 84, 287, "more", 13, "t", C["mute"])
    c.add('<path d="%s" fill="%s"/>' % (leaf(lx + 136, 274, math.pi / 2 - .3, 16.5, 7.6), C["ember"]))
    c.text(lx + 146, 287, "5 busiest", 13, "t", C["mute"])
    return c


def streams(d):
    """Languages as tributaries, commit hours as a tide."""
    h = 330
    share = {}
    for r in d["repos"]:  # each project counts once, so one vendored bundle cannot flood the rest
        t = sum(r["langs"].values())
        for k, v in r["langs"].items():
            share[k] = share.get(k, 0) + v / t / len([q for q in d["repos"] if q["langs"]])
    top = sorted(share.items(), key=lambda kv: -kv[1])[:5]
    rest = 1 - sum(v for _, v in top)
    if rest > .005:
        top.append(("Other", rest))
    c = Card(W, h, "Tributaries and tide", "Languages by average share of each public project: %s. Commits by hour in Vietnam." % ", ".join("%s %d%%" % (k, round(v * 100)) for k, v in top))
    c.heading(32, 48, "Tributaries", "Average language share across public projects.")
    cols = [C["willow"], "#3f9bff", "#2fb0a5", "#8cc8ff", "#4fae72", "#4b6aa3"]
    H, yo = 116, 142
    c.define('<linearGradient id="out"><stop offset=".55" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient><mask id="m"><rect x="170" y="80" width="240" height="240" fill="url(#out)"/></mask>')
    c.style(".q{stroke-dasharray:26 70;animation:q 3.4s linear infinite}@keyframes q{to{stroke-dashoffset:-192}}")
    flows, lines = "", ""
    slots = [max(24, H * v) for _, v in top]
    pad, y = (222 - sum(slots)) / len(top), 90
    for i, (k, v) in enumerate(top):
        t = max(3, H * v)
        ym = y + (slots[i] + pad) / 2
        y += slots[i] + pad
        c.text(32, ym + 5, k, 14.5, "b")
        c.text(170, ym + 5, "%d%%" % round(v * 100), 14.5, "t", C["mute"], "r")
        x1, x2 = 184, 330
        a0, b0, a1, b1 = ym - t / 2, ym + t / 2, yo, yo + t
        flows += '<path d="M%d %sC%d %s %d %s %d %sH410V%sH%dC%d %s %d %s %d %sZ" fill="%s"/>' % (
            x1, n(a0), x1 + 80, n(a0), x2 - 70, n(a1), x2, n(a1), n(b1), x2, x2 - 70, n(b1), x1 + 80, n(b0), x1, n(b0), cols[i])
        for j, f in enumerate((.28, .7) if t > 12 else (.5,)):
            m0, m1 = a0 + t * f, a1 + t * f
            lines += '<path class="q" style="animation-delay:-%ss" d="M%d %sC%d %s %d %s %d %sH410" fill="none" stroke="#eaf4ff" stroke-width="1.8" stroke-linecap="round" opacity=".75"/>' % (
                n(i * .9 + j * 2.1), x1, n(m0), x1 + 80, n(m0), x2 - 70, n(m1), x2, n(m1))
        yo += t
    c.add('<g mask="url(#m)">%s%s</g>' % (flows, lines))

    hrs = d["hours"]
    tot, hi = sum(hrs), max(max(hrs), 1)
    X, Wd, base, amp = 462, 342, 286, 142
    c.heading(X, 48, "Tide", "%s by hour, Vietnam time." % plural(tot, "public commit"))
    px = lambda i: X + Wd * i / 23
    pts = [(px(i), base - amp * hrs[i] / hi) for i in range(24)]
    c.define('<linearGradient id="tide" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#3f9bff" stop-opacity=".75"/><stop offset="1" stop-color="#3f9bff" stop-opacity=".08"/></linearGradient>')

    def mono(ps):  # monotone cubic: never overshoots below zero
        s = [(ps[i + 1][1] - ps[i][1]) / (ps[i + 1][0] - ps[i][0]) for i in range(len(ps) - 1)]
        m = [s[0]] + [0 if s[i - 1] * s[i] <= 0 else 2 * s[i - 1] * s[i] / (s[i - 1] + s[i]) for i in range(1, len(s))] + [s[-1]]
        out = "M%s %s" % (n(ps[0][0]), n(ps[0][1]))
        for i in range(len(s)):
            dx = (ps[i + 1][0] - ps[i][0]) / 3
            out += "C%s %s %s %s %s %s" % tuple(n(v) for v in (ps[i][0] + dx, ps[i][1] + m[i] * dx, ps[i + 1][0] - dx, ps[i + 1][1] - m[i + 1] * dx, *ps[i + 1]))
        return out
    c.add('<path d="M%s %sH%s" stroke="%s" stroke-width="1"/>' % (X, base, X + Wd, C["line"]))
    c.add('<path d="%sV%sH%sZ" fill="url(#tide)"/><path d="%s" fill="none" stroke="#8dc8ff" stroke-width="2.4" stroke-linejoin="round"/>' % (mono(pts), base, X, mono(pts)))
    c.style("@media (prefers-reduced-motion:reduce){.m{display:none}}")
    c.add('<g class="m" opacity="0"><animateMotion dur="16s" repeatCount="indefinite" path="%s"/>'
          '<animate attributeName="opacity" dur="16s" repeatCount="indefinite" values="0;1;1;0" keyTimes="0;.05;.94;1"/>'
          '<g transform="translate(0 -1) scale(.52)"><path d="M-6-9h12l-1.500-13h-9z" fill="#FFC79F"/><path d="M-30-12L-13-6L0-14L13-6L30-12L19 5H-19Z" fill="#8CC8FF"/>'
          '<path d="M-30-12L-13-6L-19 5Z" fill="#D6E8FB"/><path d="M30-12L13-6L19 5Z" fill="#2F6FB8"/><path d="M0-14L13-6L19 5H0Z" fill="#5C9FE0"/></g></g>' % mono(pts))
    for i in (0, 6, 12, 18, 23):
        c.text(px(i), base + 21, "%dh" % i, 13, "t", C["mute"], "l" if i == 0 else "r" if i == 23 else "m")
    if tot:
        pk = hrs.index(max(hrs))
        c.add('<circle cx="%s" cy="%s" r="5" fill="%s"/>' % (n(pts[pk][0]), n(pts[pk][1]), C["ember"]))
        right = pk > 16
        c.text(pts[pk][0] + (-12 if right else 12), pts[pk][1] + 5, "high water, %dh" % pk, 13.5, "t", "#ffb48f", "r" if right else "l")
    return c


def project(name, line, foot, colour):
    w, h = 412, 104
    c = Card(w, h, name, "%s. %s" % (line, foot), False)
    c.panel("#0a1736", "#0a1737", 12)
    c.style(".n{transform-origin:31px 16px;animation:n 3.6s ease-in-out infinite alternate}@keyframes n{from{transform:rotate(-7deg)}to{transform:rotate(9deg)}}")
    lag = sum(map(ord, name)) % 36 / 10  # neighbours do not move in step
    c.add('<path class="n" style="animation-delay:-%ss" d="%s" fill="%s"/><path class="n" style="animation-delay:-%ss" d="%s" fill="%s" opacity=".5"/>' % (
        n(lag), leaf(30, 14, math.pi / 2 + .1, 78, 21), colour, n(lag + .7), leaf(33, 22, math.pi / 2 - .32, 46, 12), colour))
    size = 20
    while c.width(name, size, "b") > w - 76:
        size -= .5
    c.text(56, 38, name, size, "b", "#e9f4ff")
    c.text(56, 62, line, 14, "t", C["mist"])
    c.text(56, 85, foot, 13, "t", C["mute"])
    return c


TAGS = [(("MERGED ON", "A FRIDAY"), "#a5e06a", "#0b2a1c"), (("IT WAS", "DNS AGAIN"), "#2a6fd6", "#eaf4ff"), (("ASKED THE", "DUCK FIRST"), "#7fdcc8", "#06252b"),
        (("TODO:", "SINCE 2025"), "#ff8f5c", "#3a1206"), (("ONE MORE", "BUILD"), "#142f66", "#8cc8ff"), (("ROOTED,", "NOT ROOT"), "#4fae72", "#04200f")]


def tags():
    h = 238
    c = Card(W, h, "Hung for luck", "Wooden wish tags: %s." % ", ".join(" ".join(t[0]).lower() for t in TAGS))
    c.heading(32, 48, "Hung for luck")
    c.style(".t{animation:t 5s ease-in-out infinite}@keyframes t{0%,to{transform:rotate(-6deg)}28%{transform:rotate(7deg)}50%{transform:rotate(-4deg)}72%{transform:rotate(4deg)}}")
    rope = ((-10, 82), (240, 116), (600, 62), (850, 96))
    for i, (words, bg, fg) in enumerate(TAGS):
        x = 88 + i * 132.8
        y = bez(rope, (x + 10) / 860)[1]
        ln = (26, 36, 24, 34, 26, 36)[i]
        c.add('<g transform="translate(%s %s)"><g class="t" style="animation-delay:-%ss">' % (n(x), n(y), n(5 + i * .45)),
              '<path d="M0 0V%d" stroke="%s" stroke-width="2"/>' % (ln + 8, C["ember"]),
              '<path d="M-38 %dL-26 %dH26L38 %dV%dQ38 %d 32 %dH-32Q-38 %d -38 %dZ" fill="%s"/>' % (ln + 14, ln, ln + 14, ln + 72, ln + 78, ln + 78, ln + 78, ln + 72, bg),
              '<path d="M-31 %dq31 5 62 0M-31 %dq31-4 62 0" fill="none" stroke="%s" stroke-width="1" opacity=".22"/>' % (ln + 22, ln + 70, fg),
              '<circle cy="%d" r="3.6" fill="%s"/>' % (ln + 9, C["card"]))
        size = min(13, 13 * 67 / max(c.width(s, 13, "b") for s in words))
        for j, s in enumerate(words):
            c.text(0, ln + 40 + j * 18, s, size, "b", fg, "m")
        c.add("</g></g>")
    c.add('<path d="%s" fill="#1a3f7d"/><path d="%s" fill="#4a97e8" opacity=".55"/>' % (
        brush(rope, lambda t: 8 - 3 * t, 14), brush(tuple((x, y - 2.5) for x, y in rope), lambda t: 1.8, 14)))
    sprout = "".join(leaf(*bez(rope, t), a, 19, 5.5) for t, a in ((.05, .5), (.22, -.6), (.37, .7), (.53, -.5), (.68, .6), (.84, -.7), (.96, .5)))
    c.add('<path d="%s" fill="%s"/>' % (sprout, C["leaf"]))
    return c
