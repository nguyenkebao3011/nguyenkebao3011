#!/usr/bin/env python3
"""Redraws every panel in assets/. Usage: build.py [data.json]; without a file the numbers come from GitHub."""
import base64, datetime as dt, json, math, pathlib, random, sys
from html import escape

import data as source

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "assets"
USER = "nguyenkebao3011"
BG, PANEL, INK, MUTE = "#04100C", "#0A1D16", "#E8FFF4", "#93B8A8"
JADE, MINT, LIME, AMBER = "#12B886", "#5CF2BE", "#B6F05A", "#FFC45C"
LEAF = ["#12291F", "#17573F", "#12966B", "#2AD79B", "#A8FFDD"]
TINT = [MINT, LIME, JADE, AMBER, "#3E8F6F", "#DDFFF0"]

BRANCHES = [
    ("FRONTEND", ["TypeScript", "JavaScript", "React", "React Native", "HTML", "CSS"]),
    ("BACKEND", ["C#", "ASP.NET", "PHP", "Laravel", "Node.js", "Python", "Java"]),
    ("DATA + TOOLS", ["SQL Server", "MySQL", "Oracle", "OLAP / MDX", "C / C++", "Git"]),
]
GAMES = [("mylife", "MyLife", "Be born at real-world odds, live a whole life", LIME),
         ("nightcase", "NightCase", "Three liars, five clues, one night", AMBER)]
REPOS = [("QuanLyDiemRenLuyen", "Student conduct scores, from form to report", "TypeScript, C#", MINT),
         ("MobileApp_UngDungOneUni", "OneUni, a university app in React Native", "TypeScript", JADE),
         ("Web_MyPham_Laravel-PHP", "Cosmetics shop with cart, checkout and admin", "PHP, Laravel", LIME),
         ("QuanLyDiemDanh_C-", "Class attendance on the desktop", "C#", "#3E8F6F")]
TAGS = [("MERGED ON", "A FRIDAY"), ("IT WAS", "DNS AGAIN"), ("ASKED THE", "DUCK FIRST"), ("TODO:", "SINCE 2025"), ("ONE MORE", "BUILD"), ("ROOTED,", "NOT ROOT")]


def b64(path):
    return base64.b64encode((OUT / path).read_bytes()).decode()


def font(family, file, weight):
    return f"@font-face{{font-family:{family};font-weight:{weight};src:url(data:font/woff2;base64,{b64('fonts/' + file)}) format('woff2')}}"


STYLE = (font("Big", "BigShoulders-Bold.woff2", 700) + font("Mono", "JetBrainsMono-Regular.woff2", 400) + font("Mono", "JetBrainsMono-Bold.woff2", 700)
         + ".b{font-family:Big,Impact,sans-serif;font-weight:700}.m{font-family:Mono,Menlo,monospace}.s{font-weight:700}@media (prefers-reduced-motion:reduce){*{animation:none!important}}")


def image(name, x, y, w, h, extra=""):
    return f'<image href="data:image/webp;base64,{b64("art/" + name)}" x="{x}" y="{y}" width="{w}" height="{h}" {extra}/>'


def text(x, y, value, size, fill=INK, cls="m", extra=""):
    return f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" class="{cls}" {extra}>{escape(str(value))}</text>'


def save(name, w, h, title, body, css="", bg=BG):
    back = f'<rect width="{w}" height="{h}" rx="18" fill="{bg}"/>' if bg else ""
    (OUT / name).write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{escape(title)}">'
        f"<title>{escape(title)}</title><style>{STYLE}{css}</style>{back}{body}</svg>\n")


def heading(x, y, value, size=52):
    """Section title with a willow leaf growing under its first letters."""
    return text(x, y, value, size, INK, "b", 'letter-spacing="1"') + (
        f'<path d="M{x} {y + size * .3:.0f}Q{x + size * 1.6:.0f} {y + size * .08:.0f} {x + size * 3.6:.0f} {y + size * .26:.0f}Q{x + size * 1.7:.0f} {y + size * .44:.0f} {x} {y + size * .3:.0f}Z" fill="{JADE}"/>')


def leaves(w, h, count, seed):
    """Willow leaves on the wind; returns (css, shapes)."""
    rnd, css, body = random.Random(seed), "", ""
    for i in range(count):
        x, y, size, time = rnd.uniform(.2, 1.05) * w, rnd.uniform(-.2, .5) * h, rnd.uniform(.7, 1.4), rnd.uniform(9, 17)
        css += (f"@keyframes p{i}{{0%{{transform:translate({x:.0f}px,{y - h * .4:.0f}px) rotate(0) scale({size:.2f});opacity:0}}12%,80%{{opacity:.95}}"
                f"100%{{transform:translate({x - w * .42:.0f}px,{y + h * .95:.0f}px) rotate({rnd.choice((-1, 1)) * 400}deg) scale({size:.2f});opacity:0}}}}"
                f".p{i}{{animation:p{i} {time:.1f}s linear -{rnd.uniform(0, time):.1f}s infinite}}")
        body += f'<path class="p{i}" d="M0 -11Q5 0 0 11Q-5 0 0 -11Z" fill="{rnd.choice((MINT, LIME))}" opacity="0"/>'
    return css, body


def day(s):
    return dt.date.fromisoformat(s)


def streak(counts):
    best = run = 0
    for c in counts:
        run = run + 1 if c else 0
        best = max(best, run)
    return best


def season(d):
    """Last day of the year worth showing: this one, unless it has barely started and an earlier one grew more."""
    days = {day(k): v for k, v in d["days"].items() if v}
    today = day(d["today"])
    split = today - dt.timedelta(weeks=52)
    new, old = [k for k in days if k > split], [k for k in days if k <= split]
    if not old or len(new) >= 10:
        return today
    end = min(today, max(max(old), day(d["created"]) + dt.timedelta(weeks=52)))
    past = sum(v for k, v in days.items() if end - dt.timedelta(weeks=52) <= k <= end)
    return end if past > sum(days[k] for k in new) else today


def months(d):
    out, (y, m), end = [], (int(d["created"][:4]), int(d["created"][5:7])), (int(d["today"][:4]), int(d["today"][5:7]))
    while (y, m) <= end:
        out.append((dt.date(y, m, 1), sum(v for k, v in d["days"].items() if k.startswith(f"{y}-{m:02d}"))))
        y, m = (y, m + 1) if m < 12 else (y + 1, 1)
    return out


def shares(d):
    """Average share per project, so one vendored bundle cannot flood the rest."""
    repos = [r["langs"] for r in d["repos"] if r["langs"]]
    share = {}
    for langs in repos:
        for name, size in langs.items():
            share[name] = share.get(name, 0) + size / sum(langs.values()) / len(repos)
    top = sorted(share.items(), key=lambda kv: -kv[1])[:5]
    return top + [("Other", max(0, 1 - sum(v for _, v in top)))]


def hero(small):
    w, h, tx, ty = (640, 700, 40, 26) if small else (1200, 400, 34, 82)
    css, fall = leaves(w, h, 14, 4)
    css += ("@keyframes shine{0%,55%{transform:translateX(-420px)}85%,100%{transform:translateX(760px)}}.shine{animation:shine 7s ease-in-out infinite}"
            "@keyframes sway{50%{transform:skewX(1.6deg)}}.sway{animation:sway 8s ease-in-out infinite}"
            "@keyframes pulse{50%{opacity:.5}}.pulse{opacity:.16;animation:pulse 4.5s ease-in-out infinite}")
    art = (image("figure.webp", -250, 190, 1066, 600) + '<rect y="188" width="640" height="150" fill="url(#d)"/><rect y="560" width="640" height="140" fill="url(#u)"/>'
           + '<ellipse class="pulse" cx="300" cy="390" rx="260" ry="190" fill="url(#f)" style="mix-blend-mode:screen"/>' + image("wolf-sit.webp", 410, 384, 228, 228)
           + f'<g class="sway">{image("willow.webp", -20, -14, 680, 227, 'opacity=".55"')}</g>') if small else (
        image("figure.webp", 170, -8, 1160, 653) + f'<rect x="168" width="360" height="400" fill="url(#l)"/>'
        + '<ellipse class="pulse" cx="775" cy="190" rx="300" ry="210" fill="url(#f)" style="mix-blend-mode:screen"/>'
        + f'<g class="sway">{image("willow.webp", -10, -150, 1220, 407)}</g>' + image("wolf-sit.webp", 926, 116, 280, 280))
    body = (
        f'<defs><clipPath id="r"><rect width="{w}" height="{h}" rx="18"/></clipPath>'
        f'<linearGradient id="d" x2="0" y2="1"><stop stop-color="{BG}"/><stop offset="1" stop-color="{BG}" stop-opacity="0"/></linearGradient>'
        f'<linearGradient id="u" y1="1" x2="0" y2="0"><stop offset=".35" stop-color="{BG}"/><stop offset="1" stop-color="{BG}" stop-opacity="0"/></linearGradient>'
        f'<linearGradient id="l"><stop stop-color="{BG}"/><stop offset="1" stop-color="{BG}" stop-opacity="0"/></linearGradient>'
        f'<linearGradient id="n" x2="0" y2="1"><stop stop-color="#fff"/><stop offset=".5" stop-color="#D6FFEE"/><stop offset="1" stop-color="{MINT}"/></linearGradient>'
        '<linearGradient id="g"><stop stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>'
        f'<radialGradient id="f"><stop stop-color="{MINT}" stop-opacity=".7"/><stop offset="1" stop-color="{JADE}" stop-opacity="0"/></radialGradient>'
        f'<mask id="t">{image("title.webp", tx, ty, 560, 187)}</mask></defs><g clip-path="url(#r)">{art}'
        f'<g mask="url(#t)"><rect x="{tx}" y="{ty}" width="560" height="187" fill="url(#n)"/><g transform="skewX(-20)"><rect class="shine" x="60" y="{ty - 8}" width="130" height="210" fill="url(#g)"/></g></g>'
        + text(*((36, 642) if small else (62, 312)), "FULL-STACK DEVELOPER, KAYBI STUDIO", 30 if small else 27, INK, "b", 'letter-spacing="1"')
        + text(*((36, 676) if small else (62, 344)), f"@{USER}", 21 if small else 17, "#B9E8D3") + fall + "</g>")
    save("hero-small.svg" if small else "hero.svg", w, h, "KayBi, full-stack developer, KayBi Studio. A warrior in green light under willow strands, with a moss-green wolfdog", body, css)


def growth(d, small):
    counts, total = [d["days"][k] for k in sorted(d["days"])], sum(d["days"].values())
    since = day(d["created"]).strftime("%b %Y")
    stats = [(total, "contributions"), (sum(1 for c in counts if c), "active days"), (streak(counts), "days, longest streak"),
             (max(counts), "most in one day"), (len(d["repos"]), "public projects"), (len(months(d)), "months on GitHub")]
    peak = max(d["hours"]) or 1
    top = d["hours"].index(peak)

    def frame(x, y, s):
        return (f'<defs><clipPath id="c"><rect x="{x}" y="{y}" width="{s}" height="{s}" rx="14"/></clipPath></defs><g clip-path="url(#c)">{image("face.webp", x, y, s, s)}</g>'
                f'<rect x="{x}" y="{y}" width="{s}" height="{s}" rx="14" fill="none" stroke="{JADE}" stroke-width="4"/><rect x="{x - 9}" y="{y - 9}" width="{s + 18}" height="{s + 18}" rx="20" fill="none" stroke="{JADE}" stroke-opacity=".35" stroke-width="2"/>')

    def hours(x, y, w, h, size):
        step, bars = w / 24, ""
        for i, value in enumerate(d["hours"]):
            height = max(3, value / peak * h)
            bars += f'<rect x="{x + i * step:.1f}" y="{y + h - height:.1f}" width="{step * .62:.1f}" height="{height:.1f}" rx="2" fill="{AMBER if i == top else JADE}"/>'
        return bars + "".join(text(f"{x + i * step + step * .31:.1f}", y + h + size * 1.5, f"{i}h", size, MUTE, "m", 'text-anchor="middle"') for i in (0, 6, 12, 18, 23))

    note, clock = f"Growing since {since}, one quiet ring at a time.", f"Public commits by hour in Vietnam. Strongest at {top}h."
    if small:
        body = heading(34, 74, "STILL GROWING", 58) + frame(120, 128, 400) + text(320, 584, note, 19, MUTE, "m", 'text-anchor="middle"')
        for i, (value, label) in enumerate(stats):
            x, y = 44 + i % 2 * 290, 672 + i // 2 * 118
            body += text(x, y, value, 70, MINT if i == 0 else INK, "b") + text(x, y + 32, label, 20, MUTE)
        body += hours(44, 1010, 552, 110, 20) + text(44, 1198, clock.replace("Public c", "C"), 18, MUTE)
        return save("growth-small.svg", 640, 1230, "Still growing: GitHub numbers", body)
    body = frame(50, 50, 430) + heading(540, 82, "STILL GROWING") + text(540, 130, note, 17, MUTE)
    for i, (value, label) in enumerate(stats):
        x, y = 540 + i % 3 * 216, 210 + i // 3 * 100
        body += text(x, y, value, 62, MINT if i == 0 else INK, "b") + text(x, y + 26, label, 15.5, MUTE)
    body += hours(540, 372, 620, 72, 14) + text(540, 500, clock, 15.5, MUTE)
    save("growth.svg", 1200, 532, "Still growing: GitHub numbers", body)


def branches(small):
    if small:
        body = heading(34, 74, "THREE BRANCHES", 58)
        for i, (name, skills) in enumerate(BRANCHES):
            y = 118 + i * 220
            body += image(f"branch-{i + 1}.webp", 24, y - 12, 592, 104) + text(34, y + 118, name, 42, MINT, "b", 'letter-spacing="1"')
            body += text(34, y + 152, ", ".join(skills[:3]) + ",", 23) + text(34, y + 182, ", ".join(skills[3:]), 23)
        return save("branches-small.svg", 640, 784, "Skills: frontend, backend, data and tools", body)
    body = heading(46, 78, "THREE BRANCHES")
    for i, (name, skills) in enumerate(BRANCHES):
        y = 118 + i * 138
        body += image(f"branch-{i + 1}.webp", 40, y - 16, 760, 134)
        body += text(836, y + 38, name, 38, MINT, "b", 'letter-spacing="1"') + text(836, y + 66, ", ".join(skills[:3]) + ",", 15.5) + text(836, y + 89, ", ".join(skills[3:]), 15.5)
    save("branches.svg", 1200, 540, "Skills: frontend, backend, data and tools", body)


def curtain(d, small):
    end = season(d)
    span = 26 if small else 53
    first = end - dt.timedelta(days=(end.weekday() + 1) % 7 + 7 * 52)  # Sunday, 52 full weeks back
    year = {first + dt.timedelta(days=i): d["days"].get((first + dt.timedelta(days=i)).isoformat(), 0) for i in range((end - first).days + 1)}
    weeks = [[k for k in year if (k - first).days // 7 == i] for i in range(53)]
    if small:  # the busiest half
        start = max(range(53 - span + 1), key=lambda s: sum(year[k] for w in weeks[s:s + span] for k in w))
        weeks = weeks[start:start + span]
    total = sum(year.values())
    active = sorted(v for v in year.values() if v)
    cuts = [active[int(len(active) * q)] for q in (.25, .5, .75)] if active else [1, 2, 3]
    busiest = set(sorted((k for k in year if year[k]), key=lambda k: -year[k])[:5])
    w, h, pitch, row, top, left = (640, 620, 21.8, 30, 300, 38) if small else (1200, 500, 20.9, 28, 212, 48)
    css = "".join(f".c{i}{{animation:s 6s ease-in-out {-i * .22:.2f}s infinite}}" for i in range(span)) + "@keyframes s{50%{transform:translateX(4px)}}@keyframes nap{50%{transform:translateY(-3px)}}.wolf{animation:nap 4s ease-in-out infinite}"
    body, label = "", None
    for i, week in enumerate(weeks):
        x = left + (i + .5) * pitch
        strand = f'<path d="M{x:.1f} {top - 22}V{top + row * 7 - 14}" stroke="#1B4030" stroke-width="1.4"/>'
        for k in week:
            v, y = year[k], top + (k.weekday() + 1) % 7 * row
            level = 0 if not v else 1 + sum(v >= c for c in cuts)
            fill, a = (AMBER if k in busiest else LEAF[level]), 6.2 if level else 4.2
            side = 1 if (k.toordinal() % 2) else -1
            strand += f'<path d="M0 -12Q{a} 0 0 12Q-{a} 0 0 -12Z" transform="translate({x + side * 2.5:.1f} {y}) rotate({-side * 16})" fill="{fill}"/>'
        body += f'<g class="c{i}">{strand}</g>'
        if week and week[0].month != label and week[0].day <= 7 and i < span - 1:
            label = week[0].month
            body += text(f"{x - 8:.0f}", top + row * 7 + 12, week[0].strftime("%b"), 19 if small else 15, MUTE)
    limb = f'<path d="M0 {top - 34}Q{w * .5:.0f} {top - 46} {w} {top - 38}V{top - 22}Q{w * .5:.0f} {top - 26} 0 {top - 16}Z" fill="#2A4A35"/><path d="M0 {top - 32}Q{w * .5:.0f} {top - 44} {w} {top - 36}" stroke="{JADE}" stroke-width="2.5" fill="none"/>'
    dates = f"{first.strftime('%b %Y')} to {end.strftime('%b %Y')}"
    if small:
        body = heading(34, 74, "THE CURTAIN", 58) + text(34, 128, f"{total} contributions, {dates}.", 20, MUTE) + text(34, 156, "The busiest 26 weeks, one leaf a day.", 20, MUTE) + body + limb
        body += f'<g class="wolf">{image("wolf-lie.webp", 344, top - 109, 280, 107)}</g>'
        ly, lx, s = 590, 34, 20
    else:
        body = heading(46, 78, "THE CURTAIN") + text(46, 126, f"{total} contributions, {dates}. One strand is a week, one leaf is a day.", 16, MUTE) + body + limb
        body += f'<g class="wolf">{image("wolf-lie.webp", 822, top - 120, 320, 122)}</g>'
        ly, lx, s = 470, 830, 15
    body += text(lx, ly, "less", s, MUTE) + "".join(f'<path d="M0 -10Q5 0 0 10Q-5 0 0 -10Z" transform="translate({lx + s * 3.4 + i * s * 1.05:.0f} {ly - 5})" fill="{c}"/>' for i, c in enumerate(LEAF))
    body += text(f"{lx + s * 8.6:.0f}", ly, "more", s, MUTE) + f'<path d="M0 -10Q5 0 0 10Q-5 0 0 -10Z" transform="translate({lx + s * 13:.0f} {ly - 5})" fill="{AMBER}"/>' + text(f"{lx + s * 13.8:.0f}", ly, "5 busiest", s, MUTE)
    save("curtain-small.svg" if small else "curtain.svg", w, h, f"{total} contributions, {dates}, drawn as willow leaves", body, css)


def rings(cx, cy, r, parts):
    """One ring of a trunk per language, longest arc for the largest share."""
    out, big = "", parts[0][1] or 1
    for i, (name, share) in enumerate(parts):
        q, width = r - i * r * .15, r * .1
        length = math.tau * q
        out += (f'<circle cx="{cx}" cy="{cy}" r="{q:.1f}" fill="none" stroke="#12291F" stroke-width="{width:.1f}"/>'
                f'<circle cx="{cx}" cy="{cy}" r="{q:.1f}" fill="none" stroke="{TINT[i]}" stroke-width="{width:.1f}" stroke-linecap="round" stroke-dasharray="{max(1, share / big * .8 * length):.1f} {length:.1f}" transform="rotate(-90 {cx} {cy})"/>')
    return out


def charts(d, small):
    parts, grown = shares(d), months(d)
    peak = max(v for _, v in grown) or 1

    def legend(x, y, gap, size, edge):
        return "".join(f'<rect x="{x}" y="{y + i * gap - size * .82:.0f}" width="{size}" height="{size}" rx="{size / 2}" fill="{TINT[i]}"/>' + text(x + size * 1.6, y + i * gap, name, size)
                       + text(edge, y + i * gap, f"{share * 100:.0f}%", size, INK, "m s", 'text-anchor="end"') for i, (name, share) in enumerate(parts))

    def bars(x, y, w, h, size):
        step, out = w / len(grown), f'<path d="M{x} {y + h}H{x + w}" stroke="#1B4030" stroke-width="2"/>'
        best = max(range(len(grown)), key=lambda i: grown[i][1])
        for i, (month, v) in enumerate(grown):
            bh, bx = v / peak * h, x + i * step
            if v:
                out += f'<path d="M{bx + step * .15:.1f} {y + h}V{y + h - bh + step * .3:.1f}Q{bx + step * .5:.1f} {y + h - bh - step * .2:.1f} {bx + step * .85:.1f} {y + h - bh + step * .3:.1f}V{y + h}Z" fill="{AMBER if i == best else JADE}"/>'
        out += text(f"{x + (best + 1.3) * step:.0f}", y + size, f"{grown[best][1]} in {grown[best][0].strftime('%b %Y')}", size, AMBER, "m s")
        return out + text(x, y + h + size * 1.7, grown[0][0].strftime("%b %Y"), size, MUTE) + text(x + w, y + h + size * 1.7, grown[-1][0].strftime("%b %Y"), size, MUTE, "m", 'text-anchor="end"')

    title = "Average language share across public projects, and contributions month by month"
    if small:
        body = heading(34, 74, "WOOD RINGS", 58) + text(34, 126, "Average language share per project.", 20, MUTE) + rings(166, 286, 118, parts) + legend(328, 190, 41, 23, 606)
        body += heading(34, 510, "MONTH BY MONTH", 58) + bars(34, 570, 572, 170, 21)
        return save("charts-small.svg", 640, 810, title, body)
    body = heading(46, 78, "WOOD RINGS") + text(46, 126, "Average language share across public projects.", 16, MUTE) + rings(172, 276, 112, parts) + legend(330, 188, 36, 18, 566)
    body += heading(650, 78, "MONTH BY MONTH") + text(650, 126, "Contributions since the first seed.", 16, MUTE) + bars(650, 166, 504, 186, 16)
    save("charts.svg", 1200, 432, title, body)


def projects(d):
    info, cards = {r["name"]: r for r in d["repos"]}, [(k, n, a, "Browser game, live now", c) for k, n, a, c in GAMES]
    for name, about, main, color in REPOS:
        r = info.get(name, {"commits": 0, "mine": 0})
        facts = main if r["commits"] < 2 else f"{main}, {r['commits']} commits" if r["mine"] == r["commits"] else f"{main}, {r['mine']} of {r['commits']} commits"
        cards.append((name, name, about, facts, color))
    for key, name, about, facts, color in cards:
        size = min(42, 1010 / len(name))
        leaf = lambda x, y, s: f'<path d="M0 -50Q22 0 0 50Q-22 0 0 -50Z" transform="translate({x} {y}) rotate(14) scale({s})" fill="{color}"/><path d="M0 -46V56" transform="translate({x} {y}) rotate(14) scale({s})" stroke="{PANEL}" stroke-width="2.5"/>'
        save(f"project-{key}.svg", 590, 160, f"{name}. {about}. {facts}", leaf(40, 80, 1.1) + text(80, 58, name, f"{size:.1f}", INK, "b", 'letter-spacing=".5"')
             + text(80, 95, about, 17.5, "#C2E6D5") + text(80, 131, facts, 18.5, MUTE), bg=PANEL)
        lines = facts.rsplit(", ", 1) if "commit" in facts else [facts]
        save(f"project-{key}-small.svg", 300, 130, f"{name}. {about}. {facts}", leaf(24, 65, .8) + text(50, 48, name, f"{min(33, 460 / len(name)):.1f}", INK, "b")
             + "".join(text(50, 80 + 26 * j, line, 17.5, MUTE if j else "#C2E6D5") for j, line in enumerate(lines)), bg=PANEL)


def tags(small):
    tone = [(LIME, "#16300A"), (JADE, "#02241A"), ("#DDFFF0", "#0A3527"), (AMBER, "#3B2503"), ("#1E5B45", "#DDFFF0"), (MINT, "#04301F")]
    css = "@keyframes w{0%,100%{transform:rotate(-2.5deg)}50%{transform:rotate(2.5deg)}}" + "".join(f".t{i}{{animation:w {5 + i * .4:.1f}s ease-in-out infinite;transform-origin:{0}px 0px}}" for i in range(6))

    def tag(i, x, y, w, h, drop, size):
        fill, ink = tone[i]
        return (f'<g transform="translate({x} {y})"><g class="t{i}"><path d="M0 0V{drop + 16}" stroke="{AMBER}" stroke-width="2.5"/>'
                f'<path d="M{-w / 2 + 22} {drop}H{w / 2 - 22}L{w / 2} {drop + 22}V{drop + h - 10}Q{w / 2} {drop + h} {w / 2 - 10} {drop + h}H{-w / 2 + 10}Q{-w / 2} {drop + h} {-w / 2} {drop + h - 10}V{drop + 22}Z" fill="{fill}"/>'
                f'<circle cy="{drop + 17}" r="6" fill="{BG}"/>' + "".join(text(0, f"{drop + h * .5 + j * size * 1.05 + size * .1:.0f}", line, size, ink, "b", 'text-anchor="middle" letter-spacing=".5"') for j, line in enumerate(TAGS[i])) + "</g></g>")

    limb = lambda y, w: f'<path d="M0 {y - 8}Q{w / 2} {y + 6} {w} {y - 6}V{y + 4}Q{w / 2} {y + 18} 0 {y + 6}Z" fill="#2A4A35"/>'
    if small:
        body = heading(34, 74, "HUNG FOR LUCK", 58)
        for r in range(2):
            y = 140 + r * 250
            body += limb(y, 640) + "".join(tag(r * 3 + i, 118 + i * 202, y + 8, 178, 140, 34 + i % 2 * 22, 33) for i in range(3))
        return save("tags-small.svg", 640, 640, "Wooden wish tags with developer jokes", body, css)
    body = heading(46, 78, "HUNG FOR LUCK") + limb(128, 1200) + "".join(tag(i, 130 + i * 188, 136, 164, 122, 26 + i % 2 * 20, 28) for i in range(6))
    save("tags.svg", 1200, 334, "Wooden wish tags with developer jokes", body, css)


def links():
    for key, label in (("studio", "KayBi Studio"), ("mylife", "Play MyLife"), ("nightcase", "Play NightCase"), ("mail", "Say hello")):
        save(f"link-{key}.svg", 240, 70, label, f'<path d="M30 0H240V36A34 34 0 0 1 206 70H0V30A30 30 0 0 1 30 0Z" fill="#08412F"/><path d="M34 5H234V34A28 28 0 0 1 206 60H6V33A28 28 0 0 1 34 5Z" fill="#0E7A59"/>'
             + text(120, 43, label, 30, "#FFFFFF", "b", 'text-anchor="middle" letter-spacing=".5"'), bg=None)


def ending(small):
    w, h = (640, 610) if small else (1200, 400)
    css, fall = leaves(w, h, 9, 9)
    size, sub, x, y = (40, 21, 320, 548) if small else (38, 18, 880, 250)
    save("ending-small.svg" if small else "ending.svg", w, h, "A moss-green wolfdog asleep under a willow by a jade river. Bends with the wind. Ships anyway.",
         f'<defs><clipPath id="r"><rect width="{w}" height="{h}" rx="18"/></clipPath></defs><g clip-path="url(#r)">' + (image("rest.webp", 0, 0, 1440, 480) if small else image("rest.webp", 0, 0, 1200, 400))
         + text(x, y, "BENDS WITH THE WIND. SHIPS ANYWAY.", size, INK, "b", 'text-anchor="middle" letter-spacing="1"') + text(x, y + 36, "See you downstream.", sub, "#C2E6D5", "m", 'text-anchor="middle"') + fall + "</g>", css)


def main():
    d = json.loads(pathlib.Path(sys.argv[1]).read_text()) if len(sys.argv) > 1 else source.fetch(USER, skip=(USER,))
    assert streak([1, 1, 0, 1, 1, 1, 0]) == 3 and abs(sum(s for _, s in shares(d)) - 1) < 1e-6
    projects(d), links()
    for small in (False, True):
        hero(small), growth(d, small), branches(small), curtain(d, small), charts(d, small), tags(small), ending(small)


if __name__ == "__main__":
    main()
