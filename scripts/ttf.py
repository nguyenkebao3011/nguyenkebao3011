"""Minimal TrueType reader: turns text into SVG glyph outlines.

GitHub shows README images in a sandbox that cannot load web fonts, so every
word on the cards is drawn as shapes. Standard library only.
"""
import struct


class Font:
    def __init__(self, path, key):
        self.key = key
        self.b = open(path, "rb").read()
        n = struct.unpack(">H", self.b[4:6])[0]
        self.t = {}
        for i in range(n):
            tag, _, off, ln = struct.unpack(">4sIII", self.b[12 + i * 16:28 + i * 16])
            self.t[tag.decode()] = (off, ln)
        h = self.t["head"][0]
        self.upm = self.u16(h + 18)
        self.long_loca = self.i16(h + 50) == 1
        self.nhm = self.u16(self.t["hhea"][0] + 34)
        self.cmap = self._cmap()
        self.kern = self._kern()

    def u16(self, o): return struct.unpack_from(">H", self.b, o)[0]
    def i16(self, o): return struct.unpack_from(">h", self.b, o)[0]
    def u32(self, o): return struct.unpack_from(">I", self.b, o)[0]

    def _cmap(self):
        base = self.t["cmap"][0]
        best = {}
        for i in range(self.u16(base + 2)):
            o = base + self.u32(base + 8 + i * 8)
            fmt = self.u16(o)
            m = {}
            if fmt == 12:
                for g in range(self.u32(o + 12)):
                    s, e, gid = struct.unpack_from(">III", self.b, o + 16 + g * 12)
                    for c in range(s, e + 1):
                        m[c] = gid + c - s
            elif fmt == 4:
                sc = self.u16(o + 6) // 2
                for s in range(sc):
                    end = self.u16(o + 14 + s * 2)
                    start = self.u16(o + 16 + sc * 2 + s * 2)
                    delta = self.u16(o + 16 + sc * 4 + s * 2)
                    ro = o + 16 + sc * 6 + s * 2
                    r = self.u16(ro)
                    for c in range(start, end + 1):
                        if c == 0xFFFF:
                            continue
                        g = (c + delta) & 0xFFFF if r == 0 else self.u16(ro + r + (c - start) * 2)
                        if r and g:
                            g = (g + delta) & 0xFFFF
                        if g:
                            m[c] = g
            if len(m) > len(best):
                best = m
        return best

    # --- GPOS pair kerning -------------------------------------------------
    def _coverage(self, o):
        out = []
        if self.u16(o) == 1:
            out = [self.u16(o + 4 + i * 2) for i in range(self.u16(o + 2))]
        else:
            for i in range(self.u16(o + 2)):
                s, e, _ = struct.unpack_from(">HHH", self.b, o + 4 + i * 6)
                out += range(s, e + 1)
        return out

    def _classes(self, o):
        m = {}
        if self.u16(o) == 1:
            s = self.u16(o + 2)
            for i in range(self.u16(o + 4)):
                m[s + i] = self.u16(o + 6 + i * 2)
        else:
            for i in range(self.u16(o + 2)):
                s, e, c = struct.unpack_from(">HHH", self.b, o + 4 + i * 6)
                for g in range(s, e + 1):
                    m[g] = c
        return m

    def _kern(self):
        if "GPOS" not in self.t:
            return []
        g = self.t["GPOS"][0]
        feats, looks = g + self.u16(g + 6), g + self.u16(g + 8)
        idx = set()
        for i in range(self.u16(feats)):
            if self.b[feats + 2 + i * 6:feats + 6 + i * 6] == b"kern":
                f = feats + self.u16(feats + 6 + i * 6)
                idx |= {self.u16(f + 4 + k * 2) for k in range(self.u16(f + 2))}
        subs = []
        for i in sorted(idx):
            l = looks + self.u16(looks + 2 + i * 2)
            kind = self.u16(l)
            for k in range(self.u16(l + 4)):
                s = l + self.u16(l + 6 + k * 2)
                kd = kind
                if kind == 9:
                    kd = self.u16(s + 2)
                    s += self.u32(s + 4)
                if kd == 2 and self.u16(s + 4) & 4:
                    cov = {gid: n for n, gid in enumerate(self._coverage(s + self.u16(s + 2)))}
                    v1, v2 = bin(self.u16(s + 4)).count("1"), bin(self.u16(s + 6)).count("1")
                    skip = bin(self.u16(s + 4) & 3).count("1") * 2
                    cls = None
                    if self.u16(s) == 2:
                        cls = (self._classes(s + self.u16(s + 8)), self._classes(s + self.u16(s + 10)))
                    subs.append((s, self.u16(s), cov, v1, v2, skip, cls))
        return subs

    def pair(self, a, b):
        for s, fmt, cov, v1, v2, skip, cls in self.kern:
            if a not in cov:
                continue
            if fmt == 1:
                p = s + self.u16(s + 10 + cov[a] * 2)
                sz = 2 + (v1 + v2) * 2
                for i in range(self.u16(p)):
                    if self.u16(p + 2 + i * sz) == b:
                        return self.i16(p + 4 + i * sz + skip)
            else:
                c1, c2 = cls[0].get(a, 0), cls[1].get(b, 0)
                n2 = self.u16(s + 14)
                return self.i16(s + 16 + (c1 * n2 + c2) * (v1 + v2) * 2 + skip)
        return 0

    # --- outlines ----------------------------------------------------------
    def adv(self, g):
        return self.u16(self.t["hmtx"][0] + min(g, self.nhm - 1) * 4)

    def contours(self, g, depth=0):
        lo = self.t["loca"][0]
        a, b = ((self.u32(lo + g * 4), self.u32(lo + g * 4 + 4)) if self.long_loca
                else (self.u16(lo + g * 2) * 2, self.u16(lo + g * 2 + 2) * 2))
        if a == b:
            return []
        o = self.t["glyf"][0] + a
        nc = self.i16(o)
        p = o + 10
        if nc < 0:
            out = []
            while True:
                fl, gi = self.u16(p), self.u16(p + 2)
                p += 4
                if fl & 1:
                    dx, dy = self.i16(p), self.i16(p + 2)
                    p += 4
                else:
                    dx, dy = struct.unpack_from(">bb", self.b, p)
                    p += 2
                m = [1, 0, 0, 1]
                if fl & 8:
                    m[0] = m[3] = self.i16(p) / 16384
                    p += 2
                elif fl & 0x40:
                    m[0], m[3] = self.i16(p) / 16384, self.i16(p + 2) / 16384
                    p += 4
                elif fl & 0x80:
                    m = [self.i16(p + i * 2) / 16384 for i in range(4)]
                    p += 8
                for c in self.contours(gi, depth + 1):
                    out.append([(x * m[0] + y * m[2] + dx, x * m[1] + y * m[3] + dy, on) for x, y, on in c])
                if not fl & 0x20:
                    return out
        ends = [self.u16(p + i * 2) for i in range(nc)]
        p += nc * 2
        p += 2 + self.u16(p)
        n = ends[-1] + 1
        flags = []
        while len(flags) < n:
            f = self.b[p]
            p += 1
            flags.append(f)
            if f & 8:
                flags += [f] * self.b[p]
                p += 1
        axes = []
        for short, same in ((2, 16), (4, 32)):
            v, vals = 0, []
            for f in flags:
                if f & short:
                    v += self.b[p] if f & same else -self.b[p]
                    p += 1
                elif not f & same:
                    v += self.i16(p)
                    p += 2
                vals.append(v)
            axes.append(vals)
        out, s = [], 0
        for e in ends:
            out.append([(axes[0][i], axes[1][i], flags[i] & 1) for i in range(s, e + 1)])
            s = e + 1
        return out

    def path(self, g):
        d = []
        for c in self.contours(g):
            pts = []
            for i, (x, y, on) in enumerate(c):
                px, py, pon = c[i - 1]
                if not on and not pon:
                    pts.append(((x + px) / 2, (y + py) / 2, 1))
                pts.append((x, y, on))
            k = next((i for i, q in enumerate(pts) if q[2]), 0)
            pts = pts[k:] + pts[:k]
            d.append("M%d %d" % (round(pts[0][0]), round(pts[0][1])))
            i = 1
            while i < len(pts):
                x, y, on = pts[i]
                if on:
                    d.append("L%d %d" % (round(x), round(y)))
                    i += 1
                else:
                    ex, ey, _ = pts[(i + 1) % len(pts)]
                    d.append("Q%d %d %d %d" % (round(x), round(y), round(ex), round(ey)))
                    i += 2
            d.append("Z")
        return "".join(d)

    def layout(self, s, track=0):
        """[(glyph, x)], total width; both in font units."""
        x, out, prev = 0, [], None
        for ch in s:
            g = self.cmap.get(ord(ch))
            if g is None:
                raise ValueError("%s has no glyph for %r" % (self.key, ch))
            if prev is not None:
                x += self.pair(prev, g) + track
            out.append((g, x))
            x += self.adv(g)
            prev = g
        return out, x
