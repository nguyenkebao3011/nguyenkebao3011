#!/usr/bin/env python3
"""Redraws every card in assets/. Usage: build.py [--data FILE] [--out DIR]"""
import argparse
import json
import os

import cards
import data
import scenes

USER = "nguyenkebao3011"
ROLE = "Full-stack developer, KayBi Studio"
SITES = [("studio", "KayBi Studio"), ("play-mylife", "Play MyLife"), ("play-nightcase", "Play NightCase"), ("mail", "Say hello")]
GAMES = [
    ("mylife", "MyLife", "Be born at real-world odds, live a whole life", "Browser game, live now", "#a5e06a"),
    ("nightcase", "NightCase", "Three liars, five clues, one night", "Browser game, live now", "#ff8f5c"),
]
REPOS = [
    ("QuanLyDiemRenLuyen", "Student conduct scores, from form to report", "#3f9bff"),
    ("MobileApp_UngDungOneUni", "OneUni, a university app in React Native", "#a5e06a"),
    ("Web_MyPham_Laravel-PHP", "Cosmetics shop with cart, checkout and admin", "#7fdcc8"),
    ("QuanLyDiemDanh_C-", "Class attendance on the desktop", "#8cc8ff"),
]
MAIN = {"QuanLyDiemRenLuyen": "TypeScript, C#", "Web_MyPham_Laravel-PHP": "PHP, Laravel"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data")
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets"))
    o = ap.parse_args()
    d = json.load(open(o.data)) if o.data else data.fetch(USER, skip=(USER,))
    info = {r["name"]: r for r in d["repos"]}
    both = {"rings": cards.rings(d), "branches": cards.branches(), "curtain": cards.curtain_card(d),
            "streams": cards.streams(d), "tags": cards.tags()}
    for k, *a in GAMES:
        both["project-" + k] = cards.project(*a)
    for name, line, colour in REPOS:
        r = info[name]
        foot = MAIN.get(name) or max(r["langs"], key=r["langs"].get)
        if r["commits"] > 1:
            foot += ", " + ("%d commits" % r["commits"] if r["mine"] == r["commits"]
                            else "%d of %d commits" % (r["mine"], r["commits"]))
        both["project-" + name] = cards.project(name, line, foot, colour)

    files = {"link-%s.svg" % k: cards.button(label, i).svg() for i, (k, label) in enumerate(SITES)}
    for mode, day in (("night", False), ("day", True)):  # GitHub's dark and light themes
        files[mode + "/hero.svg"] = scenes.hero(USER, ROLE, day).svg(day)
        files[mode + "/shore.svg"] = scenes.shore("Bends with the wind. Ships anyway.", "See you downstream.", day).svg(day)
        for k, c in both.items():
            files["%s/%s.svg" % (mode, k)] = c.svg(day)
    for k, s in files.items():
        p = os.path.join(o.out, k)
        os.makedirs(os.path.dirname(p), exist_ok=True)
        with open(p, "w", encoding="utf-8") as f:
            f.write(s)
    print("%d files, %d KB" % (len(files), sum(map(len, files.values())) // 1024))


if __name__ == "__main__":
    main()
