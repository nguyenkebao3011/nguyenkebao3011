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
    out = {"hero": scenes.hero(USER, ROLE), "rings": cards.rings(d), "branches": cards.branches(),
           "curtain": cards.curtain_card(d), "streams": cards.streams(d), "tags": cards.tags(),
           "shore": scenes.shore("Bends with the wind. Ships anyway.", "See you downstream.")}
    for k, label in SITES:
        out["link-" + k] = cards.button(label)
    for k, *a in GAMES:
        out["project-" + k] = cards.project(*a)
    info = {r["name"]: r for r in d["repos"]}
    for name, line, colour in REPOS:
        r = info[name]
        lang = MAIN.get(name) or max(r["langs"], key=r["langs"].get)
        foot = lang
        if r["commits"] > 1:
            foot += ", " + ("%d commits" % r["commits"] if r["mine"] == r["commits"] else "%d of %d commits" % (r["mine"], r["commits"]))
        out["project-" + name] = cards.project(name, line, foot, colour)
    os.makedirs(o.out, exist_ok=True)
    size = 0
    for k, c in out.items():
        s = c.svg()
        size += len(s)
        with open(os.path.join(o.out, k + ".svg"), "w", encoding="utf-8") as f:
            f.write(s)
    print("%d cards, %d KB" % (len(out), size // 1024))


if __name__ == "__main__":
    main()
