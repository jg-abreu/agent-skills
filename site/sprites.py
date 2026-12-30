"""Draws the site's pixel-art octopuses. site/build.py calls draw()."""
import math
import zlib
from PIL import Image

INK = (27, 18, 16)
O, W, K, G, R, B, Y, P, GR, BR = ("#F47A2A", "#F6F3EC", "#33363F", "#3FA65A", "#D8433B",
                                 "#3B82D6", "#F6BE3B", "#8655C9", "#A9AFBA", "#7A4B2B")


def rgb(c):
    return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5)) if isinstance(c, str) else c


class Layer:
    def __init__(self):
        self.p = {}

    def dot(self, x, y, c):
        self.p[(int(x), int(y))] = rgb(c)
        return self

    def rect(self, x, y, w, h, c, r=0):
        for j in range(h):
            for i in range(w):
                dx, dy = min(i, w - 1 - i), min(j, h - 1 - j)
                if dx + dy >= r:
                    self.dot(x + i, y + j, c)
        return self

    def ell(self, cx, cy, rx, ry, c):
        for y in range(math.floor(cy - ry), math.ceil(cy + ry) + 1):
            for x in range(math.floor(cx - rx), math.ceil(cx + rx) + 1):
                if ((x - cx) / (rx + .3)) ** 2 + ((y - cy) / (ry + .3)) ** 2 <= 1:
                    self.dot(x, y, c)
        return self

    def line(self, x0, y0, x1, y1, c, t=1):
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(n + 1):
            self.rect(round(x0 + (x1 - x0) * i / n), round(y0 + (y1 - y0) * i / n), t, t, c)
        return self

    def poly(self, pts, c):
        ys = [p[1] for p in pts]
        for y in range(min(ys), max(ys) + 1):
            xs = []
            for (x0, y0), (x1, y1) in zip(pts, pts[1:] + pts[:1]):
                if min(y0, y1) <= y + .01 < max(y0, y1):
                    xs.append(x0 + (y + .01 - y0) * (x1 - x0) / (y1 - y0))
            xs.sort()
            for a, b in zip(xs[::2], xs[1::2]):
                for x in range(round(a), round(b) + 1):
                    self.dot(x, y, c)
        return self

    def art(self, x, y, rows, colors):
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch in colors:
                    self.dot(x + i, y + j, colors[ch])
        return self


def tone(c, f):
    return tuple(max(0, min(255, round(v * f + (18 if f > 1 else 0)))) for v in c)


def paint(img, layer, flat=False, dx=0, dy=0, k=1):
    """Outline the layer, shade its right/bottom rim, light its left/top rim."""
    p = layer.p
    px, (w, h) = img.load(), img.size

    def put(x, y, c):
        if 0 <= x + dx < w and 0 <= y + dy < h:
            px[x + dx, y + dy] = c + (255,)
    for (x, y) in p:
        for a, b in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            if (x + a, y + b) not in p:
                put(x + a, y + b, INK)
    for (x, y), c in p.items():
        if not flat and c != INK:
            if any((x + i, y) not in p or (x, y + i) not in p for i in range(1, k + 1)):
                c = tone(c, .76)
            elif any((x - i, y) not in p or (x, y - i) not in p for i in range(1, k + 1)):
                c = tone(c, 1.1)
        put(x, y, c)


# ---------- hats: drawn over the head (x 5-27, top at y 11) ----------
def hat(name, c):
    l = Layer()
    if name == "beanie":
        l.rect(6, 6, 21, 6, c, 4).rect(5, 11, 23, 3, tone(rgb(c), .8), 1).ell(16, 4, 2, 2, W)
        for x in range(8, 26, 3): l.rect(x, 7, 1, 4, tone(rgb(c), .85))
    elif name == "cap":
        l.rect(6, 6, 20, 7, c, 4).rect(20, 11, 13, 2, tone(rgb(c), .8), 1).rect(15, 5, 3, 1, W)
    elif name == "beret":
        l.ell(15, 8, 13, 3, c).rect(8, 10, 17, 2, tone(rgb(c), .8)).rect(15, 3, 2, 2, c)
    elif name == "hard":
        l.rect(7, 5, 19, 7, c, 4).rect(4, 11, 25, 2, c).rect(14, 4, 5, 7, tone(rgb(c), 1.15))
    elif name == "phones":
        l.rect(6, 6, 21, 2, c, 1).rect(4, 7, 3, 5, c).rect(26, 7, 3, 5, c).rect(2, 12, 4, 7, c, 1).rect(27, 12, 4, 7, c, 1)
    elif name == "top":
        l.rect(9, 1, 15, 10, c).rect(9, 8, 15, 2, O).rect(5, 11, 23, 2, c)
    elif name == "fedora":
        l.rect(8, 4, 17, 7, c, 3).rect(8, 9, 17, 2, K).rect(3, 11, 27, 2, c, 1)
    elif name == "grad":
        l.rect(9, 8, 15, 5, c).poly([(16, 2), (31, 7), (16, 11), (2, 7)], c).rect(28, 7, 1, 6, Y).rect(27, 13, 3, 2, Y)
    elif name == "wizard":
        l.poly([(17, -4), (25, 11), (8, 11)], c).rect(4, 11, 25, 2, c, 1).dot(16, 5, Y).dot(13, 8, Y).dot(20, 8, Y).dot(17, 2, Y)
    elif name == "crown":
        l.art(8, 5, ["Y...Y...Y...Y...Y", "YY.YYY.YYY.YYY.YY", "YYYYYYYYYYYYYYYYY", "YYRYYYBYYYBYYYRYY", "YYYYYYYYYYYYYYYYY"], {"Y": Y, "R": R, "B": B})
    elif name == "band":
        l.rect(5, 11, 23, 3, c).rect(28, 12, 3, 2, c).rect(30, 14, 2, 3, c)
    elif name == "goggles":
        l.rect(5, 9, 23, 2, BR).ell(11, 9, 4, 3, c).ell(21, 9, 4, 3, c).ell(11, 9, 2, 1, "#BDE8F5").ell(21, 9, 2, 1, "#BDE8F5")
    elif name == "explorer":
        l.ell(16, 8, 9, 5, c).rect(2, 11, 29, 2, c, 1).rect(8, 9, 17, 1, BR)
    elif name == "propeller":
        l.rect(7, 5, 19, 7, c, 4).rect(13, 5, 7, 7, W).rect(6, 11, 21, 2, tone(rgb(c), .8), 1).rect(16, 2, 1, 3, K).rect(10, 1, 6, 2, R).rect(17, 1, 6, 2, G)
    elif name == "chef":
        l.ell(10, 6, 4, 3, W).ell(16, 4, 5, 4, W).ell(22, 6, 4, 3, W).rect(8, 8, 17, 4, W)
    elif name == "party":
        l.poly([(16, -2), (22, 11), (10, 11)], c).ell(16, -2, 1, 1, Y).rect(13, 6, 6, 1, W).rect(12, 9, 9, 1, W)
    return l


# ---------- props: drawn in a box from (25,20) to (43,42) ----------
def sheet(l, x=28, y=23, w=13, h=17, c=W):
    return l.rect(x, y, w, h, c)


def rows(l, x, y, n, w, c=GR, step=3):
    for i in range(n): l.rect(x, y + i * step, w - (i % 2) * 2, 1, c)
    return l


def prop(n):
    l = Layer()
    if n == "laptop": l.rect(28, 25, 15, 11, K, 1).rect(30, 27, 11, 7, "#7FC4EE").rect(31, 28, 5, 1, W).rect(31, 30, 7, 1, W).rect(26, 37, 18, 3, GR, 1)
    elif n == "wrench": l.line(29, 39, 37, 28, GR, 3).ell(38, 26, 4, 4, GR).rect(38, 21, 3, 5, INK); [l.p.pop((x, y), None) for x in range(38, 41) for y in range(20, 26)]
    elif n == "docs": l.rect(27, 26, 8, 13, W).rect(36, 26, 8, 13, W).rect(35, 27, 1, 13, BR); rows(l, 28, 28, 4, 6); rows(l, 37, 28, 4, 6)
    elif n == "spec": sheet(l); l.rect(30, 25, 7, 2, O); rows(l, 30, 29, 4, 9)
    elif n == "tickets": l.rect(26, 23, 13, 6, Y, 1).rect(29, 29, 13, 6, O, 1).rect(26, 35, 13, 6, B, 1).rect(35, 24, 1, 4, W).rect(38, 30, 1, 4, W).rect(35, 36, 1, 4, W)
    elif n == "map": l.poly([(26, 26), (32, 24), (32, 39), (26, 41)], "#E9D9A6").poly([(33, 24), (38, 26), (38, 41), (33, 39)], "#D8C48A").poly([(39, 26), (43, 24), (43, 39), (39, 41)], "#E9D9A6").line(28, 37, 34, 31, R).line(34, 31, 40, 34, R).rect(40, 28, 2, 2, R)
    elif n == "hammer": l.rect(33, 27, 3, 14, BR).rect(28, 22, 13, 6, GR, 1).rect(28, 22, 4, 6, "#6E7683")
    elif n == "blocks": l.rect(27, 33, 7, 7, R).rect(35, 33, 7, 7, B).rect(31, 25, 7, 7, Y).rect(29, 35, 2, 2, W).rect(37, 35, 2, 2, W).rect(33, 27, 2, 2, W)
    elif n == "tube": l.rect(32, 21, 7, 2, GR).rect(33, 23, 5, 16, "#DCEFF5", 1).rect(33, 30, 5, 8, G).dot(35, 32, W).dot(36, 35, W).dot(34, 28, G)
    elif n == "bug": l.ell(35, 32, 5, 6, R).ell(35, 25, 3, 2, K).rect(35, 27, 1, 11, K).rect(32, 30, 2, 2, K).rect(37, 33, 2, 2, K).line(28, 28, 30, 30, K).line(42, 28, 40, 30, K).line(28, 37, 30, 35, K).line(42, 37, 40, 35, K)
    elif n == "lens": l.line(38, 34, 42, 39, BR, 3).ell(34, 28, 6, 6, K).ell(34, 28, 4, 4, "#BDE8F5").rect(31, 26, 2, 2, W)
    elif n == "branch": l.rect(30, 25, 2, 14, O).line(32, 34, 39, 28, O, 2).ell(31, 24, 2, 2, O).ell(31, 40, 2, 2, O).ell(40, 27, 2, 2, O)
    elif n == "cube": l.poly([(35, 23), (42, 27), (35, 31), (28, 27)], "#A9D8F6").poly([(28, 28), (35, 32), (35, 41), (28, 36)], B).poly([(36, 32), (42, 28), (42, 36), (36, 41)], "#2C5FA3")
    elif n == "blueprint": l.rect(26, 24, 17, 15, B).rect(28, 27, 6, 5, W).rect(29, 28, 4, 3, B).rect(36, 27, 5, 9, W).rect(37, 28, 3, 7, B).rect(28, 35, 6, 1, W).rect(25, 23, 2, 17, "#7FB2EA")
    elif n == "arch": l.poly([(35, 21), (44, 27), (26, 27)], W).rect(27, 28, 3, 9, W).rect(34, 28, 3, 9, W).rect(40, 28, 3, 9, W).rect(26, 38, 18, 3, GR)
    elif n == "book": l.rect(28, 24, 13, 16, P, 1).rect(30, 26, 1, 12, tone(rgb(P), .7)).rect(33, 28, 6, 4, W).rect(29, 38, 12, 1, W)
    elif n == "books": l.rect(27, 36, 15, 5, R).rect(28, 31, 14, 5, G).rect(27, 26, 13, 5, B).rect(29, 28, 7, 1, W).rect(30, 33, 7, 1, W).rect(29, 38, 7, 1, W)
    elif n == "trays": [l.rect(27, y, 16, 5, c).rect(32, y + 2, 6, 1, W) for y, c in ((24, R), (30, Y), (36, G))]
    elif n == "clock": l.ell(35, 31, 8, 8, W).ell(35, 31, 6, 6, "#FDFBF5").line(35, 31, 35, 26, K).line(35, 31, 39, 33, O).rect(34, 21, 3, 2, R)
    elif n == "wand": l.line(29, 40, 38, 29, K, 2).rect(38, 27, 3, 3, W).art(36, 19, ["...Y...", "..YYY..", "YYYYYYY", ".YYYYY.", ".YY.YY."], {"Y": Y})
    elif n == "mic": l.rect(33, 31, 4, 10, K).ell(35, 26, 4, 5, GR).rect(31, 26, 9, 1, "#6E7683").rect(31, 24, 9, 1, "#6E7683").rect(32, 31, 6, 2, O)
    elif n == "flame": l.poly([(35, 21), (42, 33), (40, 40), (30, 40), (28, 33)], O).poly([(35, 29), (39, 36), (37, 40), (33, 40), (31, 36)], Y)
    elif n == "question": l.rect(26, 22, 17, 13, W, 2).rect(29, 35, 3, 3, W).art(32, 24, ["OOOO", "...O", "..OO", ".OO.", "....", ".OO."], {"O": O})
    elif n == "form": sheet(l); [l.rect(30, y, 3, 3, c).rect(34, y + 1, 5, 1, GR) for y, c in ((25, O), (30, GR), (35, O))]
    elif n == "board": l.rect(25, 23, 19, 14, BR).rect(27, 25, 15, 10, "#2F5D46").line(29, 32, 33, 28, W).line(33, 28, 36, 31, W).line(36, 31, 40, 27, W).rect(27, 38, 2, 4, BR).rect(40, 38, 2, 4, BR)
    elif n == "baton": l.line(29, 39, 40, 25, R, 4).line(33, 34, 34, 33, W, 4)
    elif n == "shield": l.rect(28, 23, 15, 9, B, 1).poly([(28, 32), (42, 32), (35, 42)], B).line(31, 30, 34, 33, W, 2).line(34, 33, 39, 27, W, 2)
    elif n == "hook": l.rect(35, 21, 2, 13, GR).ell(33, 36, 4, 4, GR).ell(33, 35, 2, 2, INK).rect(28, 30, 7, 5, INK); [l.p.pop(k) for k, v in list(l.p.items()) if v == INK]; l.ell(36, 21, 2, 1, GR).dot(29, 34, GR)
    elif n == "shoe": l.poly([(28, 26), (34, 26), (36, 32), (43, 34), (43, 38), (28, 38)], BR).rect(28, 39, 16, 2, K).rect(35, 31, 3, 1, W).rect(33, 28, 3, 1, W)
    elif n == "weights": l.rect(28, 30, 15, 3, GR).rect(27, 26, 4, 11, K, 1).rect(40, 26, 4, 11, K, 1)
    elif n == "megaphone": l.poly([(29, 29), (40, 22), (40, 39), (29, 34)], O).rect(26, 29, 4, 6, W).rect(31, 35, 3, 5, K).rect(41, 22, 2, 18, W)
    elif n == "plane": l.poly([(26, 31), (43, 23), (37, 39), (33, 34)], W).line(34, 33, 42, 24, GR).poly([(33, 34), (35, 36), (32, 40)], GR)
    elif n == "loop": l.ell(35, 31, 8, 8, G).ell(35, 31, 5, 5, INK); [l.p.pop(k) for k, v in list(l.p.items()) if v == INK or (k[0] > 38 and 30 < k[1] < 34)]; l.poly([(37, 34), (44, 34), (40, 29)], G)
    elif n == "box": l.rect(27, 28, 16, 12, "#C99757").rect(26, 25, 18, 4, "#DDB071").rect(33, 25, 4, 9, "#F0D8A8")
    elif n == "palette": l.ell(35, 33, 8, 6, "#DDB071").ell(30, 32, 1, 1, R).ell(34, 29, 1, 1, Y).ell(39, 31, 1, 1, B).ell(37, 36, 1, 1, G).line(38, 20, 34, 27, K, 2)
    elif n == "swatches": [l.rect(26 + i * 4, 23 + i * 2, 5, 15, c).rect(27 + i * 4, 35 + i * 2, 3, 2, W) for i, c in enumerate((R, Y, G, B))]
    elif n == "window": l.rect(26, 23, 18, 16, W, 1).rect(26, 23, 18, 4, K, 1).dot(28, 24, R).dot(30, 24, Y).dot(32, 24, G).rect(28, 29, 6, 7, O).rect(36, 29, 6, 2, GR).rect(36, 33, 6, 2, GR)
    elif n == "cursor": l.rect(25, 23, 15, 12, "#7FC4EE", 1).rect(25, 23, 15, 3, K).poly([(34, 28), (43, 36), (39, 37), (37, 42), (34, 38)], W)
    elif n == "ruler": l.poly([(28, 22), (43, 40), (28, 40)], Y).poly([(31, 31), (36, 37), (31, 37)], W).rect(28, 26, 2, 1, K).rect(28, 30, 2, 1, K).rect(28, 34, 2, 1, K)
    elif n == "bolt": l.poly([(37, 20), (29, 32), (35, 32), (32, 42), (42, 28), (36, 28), (40, 20)], Y)
    elif n == "eye": l.ell(35, 31, 9, 5, W).ell(35, 31, 4, 4, B).ell(35, 31, 1, 2, INK).dot(34, 29, W)
    elif n == "check": sheet(l, 27, 23, 15, 18, BR); l.rect(29, 25, 11, 14, W).rect(32, 21, 5, 3, GR); [l.line(30, y + 1, 31, y + 2, G).line(31, y + 2, 33, y, G).rect(35, y + 1, 4, 1, GR) for y in (27, 31, 35)]
    elif n == "gauge": l.ell(35, 34, 9, 9, W); [l.p.pop(k) for k in list(l.p) if k[1] > 37]; l.line(35, 35, 40, 29, R, 2).rect(28, 32, 2, 2, G).rect(31, 27, 2, 2, Y).rect(39, 27, 2, 1, O)
    elif n == "ball": l.ell(39, 27, 4, 4, O).ell(33, 33, 3, 3, "#F9B283").ell(29, 38, 2, 2, "#FBD3B8")
    elif n == "binoc": l.rect(27, 28, 7, 12, K, 1).rect(37, 28, 7, 12, K, 1).rect(29, 24, 4, 5, K).rect(38, 24, 4, 5, K).rect(34, 30, 3, 4, GR).rect(28, 36, 5, 3, "#7FC4EE").rect(38, 36, 5, 3, "#7FC4EE")
    elif n == "gavel": l.line(33, 38, 40, 30, BR, 2).line(29, 28, 36, 22, BR, 1).poly([(28, 28), (35, 21), (40, 27), (33, 34)], "#9A6238").rect(26, 39, 11, 2, BR)
    elif n == "robot": l.rect(28, 27, 15, 12, GR, 1).rect(31, 31, 3, 3, B).rect(37, 31, 3, 3, B).rect(32, 36, 7, 1, K).rect(35, 23, 1, 4, GR).ell(35, 22, 1, 1, R)
    elif n == "notes": l.rect(26, 23, 9, 9, Y).rect(35, 27, 9, 9, "#F6A5C0").rect(28, 33, 9, 9, "#9AD9A8").rect(28, 26, 5, 1, K).rect(37, 30, 5, 1, K).rect(30, 36, 5, 1, K)
    elif n == "beats": l.rect(29, 24, 3, 14, K).rect(39, 22, 3, 14, K).rect(29, 22, 13, 4, K).ell(28, 38, 3, 2, O).ell(38, 36, 3, 2, O)
    elif n == "pen": l.poly([(39, 20), (43, 24), (33, 36), (29, 32)], B).poly([(29, 33), (33, 37), (27, 40)], W).rect(26, 40, 2, 2, K)
    elif n == "eraser": l.poly([(36, 22), (43, 28), (34, 39), (27, 33)], "#F6A5C0").poly([(31, 28), (38, 34), (34, 39), (27, 33)], W).rect(35, 40, 8, 1, GR)
    elif n == "video": l.rect(26, 24, 18, 14, R, 2).poly([(33, 27), (39, 31), (33, 35)], W)
    elif n == "compass": l.ell(35, 31, 8, 8, Y).ell(35, 31, 6, 6, W).poly([(35, 25), (37, 31), (33, 31)], R).poly([(33, 31), (37, 31), (35, 37)], K)
    elif n == "agents": l.rect(26, 24, 8, 7, B, 1).rect(36, 24, 8, 7, G, 1).rect(31, 33, 8, 7, O, 1).dot(28, 27, W).dot(31, 27, W).dot(38, 27, W).dot(41, 27, W).dot(33, 36, W).dot(36, 36, W)
    elif n == "votes": l.rect(25, 24, 5, 7, G).rect(32, 22, 5, 7, G).rect(39, 24, 5, 7, R).rect(27, 32, 1, 8, BR).rect(34, 30, 1, 10, BR).rect(41, 32, 1, 8, BR)
    elif n == "chess": l.ell(35, 26, 3, 3, W).poly([(33, 29), (37, 29), (40, 38), (30, 38)], W).rect(28, 38, 15, 3, W).rect(31, 29, 9, 2, W)
    elif n == "cart": l.rect(29, 26, 14, 9, O, 1).rect(25, 24, 4, 2, K).rect(29, 36, 13, 1, K).ell(31, 39, 1, 1, K).ell(40, 39, 1, 1, K).rect(32, 28, 1, 5, W).rect(36, 28, 1, 5, W).rect(39, 28, 1, 5, W)
    elif n == "tag": l.poly([(35, 21), (43, 28), (43, 41), (28, 41), (28, 28)], G).ell(35, 27, 1, 1, W).art(33, 31, [".WW.", "W...", ".WW.", "...W", ".WW."], {"W": W})
    elif n == "gift": l.rect(27, 30, 16, 11, R).rect(26, 26, 18, 4, tone(rgb(R), 1.1)).rect(33, 26, 4, 15, Y).ell(31, 23, 3, 2, Y).ell(39, 23, 3, 2, Y)
    elif n == "calc": l.rect(28, 21, 14, 20, K, 1).rect(30, 23, 10, 4, "#BFE3B4"); [l.rect(30 + i * 4, 30 + j * 4, 2, 2, O if i == 2 else W) for i in range(3) for j in range(3)]
    elif n == "stamp": l.ell(35, 24, 3, 3, BR).rect(34, 27, 3, 6, BR).rect(29, 33, 13, 4, BR, 1).rect(28, 38, 15, 2, R)
    elif n == "gear": [l.line(35, 31, round(35 + 8 * math.cos(a * math.pi / 4)), round(31 + 8 * math.sin(a * math.pi / 4)), GR, 3) for a in range(8)]; l.ell(36, 32, 6, 6, GR).ell(36, 32, 2, 2, K)
    elif n == "rocket": l.poly([(35, 18), (39, 25), (39, 36), (31, 36), (31, 25)], W).poly([(35, 18), (38, 24), (32, 24)], R).ell(35, 28, 1, 1, B).poly([(30, 31), (30, 38), (27, 38)], R).poly([(40, 31), (43, 38), (40, 38)], R).poly([(32, 37), (38, 37), (35, 42)], Y)
    elif n == "case": l.rect(26, 27, 18, 13, BR, 1).rect(32, 23, 6, 2, K).rect(31, 24, 1, 3, K).rect(38, 24, 1, 3, K).rect(26, 32, 18, 1, K).rect(34, 31, 3, 3, Y)
    elif n == "coffee": l.rect(39, 30, 4, 2, W).rect(42, 31, 1, 5, W).rect(39, 35, 4, 2, W).rect(28, 28, 11, 12, W, 1).rect(29, 28, 9, 2, BR).rect(31, 22, 1, 4, GR).rect(35, 21, 1, 5, GR)
    elif n == "leaf": l.poly([(29, 38), (28, 29), (34, 23), (43, 22), (42, 31), (36, 38)], G).line(27, 41, 38, 27, W)
    elif n == "db": l.rect(28, 23, 14, 18, B, 2).rect(29, 24, 12, 2, "#A9D8F6", 1).rect(28, 29, 14, 1, W).rect(28, 35, 14, 1, W)
    elif n == "crates": [l.rect(x, y, 8, 7, c).rect(x + 2, y + 1, 1, 5, W).rect(x + 5, y + 1, 1, 5, W) for x, y, c in ((26, 34, B), (35, 34, O), (30, 26, TEAL))]
    elif n == "plug": l.rect(31, 21, 2, 5, GR).rect(37, 21, 2, 5, GR).rect(29, 26, 12, 8, G, 1).rect(34, 34, 2, 7, K)
    elif n == "hexagon": l.poly([(35, 21), (43, 26), (43, 36), (35, 41), (27, 36), (27, 26)], O).poly([(35, 26), (39, 28), (39, 34), (35, 36), (31, 34), (31, 28)], W)
    elif n == "atom": l.ell(35, 31, 9, 4, B).ell(35, 31, 7, 2, "#DCEFF5").ell(35, 31, 4, 9, B).ell(35, 31, 2, 7, "#DCEFF5").ell(35, 31, 1, 1, O)
    elif n == "typed": l.rect(27, 23, 16, 16, B, 1).art(29, 30, ["WWWWW.WWW", "..W..W...", "..W...WW.", "..W.....W", "..W..WWW."], {"W": W})
    elif n: raise SystemExit("unknown prop " + n)
    return l


PINK, TEAL = "#F2637E", "#2FA9A0"
SKINS = (P, PINK, TEAL, O, B)  # octopuses change colour, so each card can have its own


def tentacle(pts, r0, r1, c, suckers=True):
    """Tapered Bezier curve through four control points."""
    l, mid = Layer(), []
    (x0, y0), (x1, y1), (x2, y2), (x3, y3) = pts
    for i in range(121):
        t = i / 120; u = 1 - t
        x = u**3 * x0 + 3 * u * u * t * x1 + 3 * u * t * t * x2 + t**3 * x3
        y = u**3 * y0 + 3 * u * u * t * y1 + 3 * u * t * t * y2 + t**3 * y3
        r = r0 + (r1 - r0) * t
        l.ell(x, y, r, r, c)
        if i % 14 == 7: mid.append((round(x), round(y)))
    if suckers:
        for x, y in mid: l.dot(x, y, tone(rgb(c), 1.35))
    return l


def octopus(img, hatname, hatc, skin, item="", dx=0, dy=0, up=False):
    def go(l, flat=False): paint(img, l, flat, dx, dy)
    dark = tone(rgb(skin), .86)
    if up:
        go(tentacle([(8, 30), (0, 32), (-5, 26), (-1, 19)], 2, 1, skin))
        go(tentacle([(24, 30), (32, 32), (37, 26), (33, 19)], 2, 1, skin))
    go(tentacle([(8, 30), (6, 38), (3, 42), (0, 37)], 2, 1, dark))
    go(tentacle([(24, 30), (26, 38), (29, 42), (32, 37)], 2, 1, dark))
    go(tentacle([(13, 31), (12, 38), (10, 42), (7, 41)], 2, 1, skin))
    go(tentacle([(19, 31), (20, 38), (22, 42), (25, 41)], 2, 1, skin))
    go(Layer().rect(5, 9, 23, 24, skin, 6).rect(7, 24, 19, 9, skin, 2))
    f = Layer()
    for x in (8, 19): f.rect(x, 15, 6, 7, W, 1).rect(x + 2, 17, 3, 4, INK).dot(x + 2, 17, W)
    f.rect(14, 25, 1, 1, INK).rect(18, 25, 1, 1, INK).rect(15, 26, 3, 1, INK)
    f.rect(7, 23, 3, 1, tone(rgb(skin), 1.3)).rect(23, 23, 3, 1, tone(rgb(skin), 1.3))
    for (x, y), c in f.p.items(): img.putpixel((x + dx, y + dy), c + (255,))
    go(hat(hatname, hatc))
    if item:
        go(prop(item))
        go(tentacle([(22, 29), (25, 31), (26, 35), (29, 33)], 2, 1, skin))


def skin_for(i, hatc):
    """Next colour in the cycle that differs from the hat."""
    c = SKINS[i % len(SKINS)]
    return c if c != hatc else SKINS[(i + 1) % len(SKINS)]


def save(img, path, k):
    img.resize((img.width * k, img.height * k), Image.NEAREST).save(path, lossless=True)


# skill: hat, hat colour, prop
CAST = {
    "grill-with-docs": ("beret", R, "docs"), "grill-me": ("chef", W, "flame"), "grilling": ("phones", K, "mic"),
    "to-spec": ("cap", B, "spec"), "to-tickets": ("band", O, "tickets"), "wayfinder": ("explorer", "#D9C08A", "map"),
    "to-questionnaire": ("fedora", BR, "form"), "research": ("propeller", B, "books"), "domain-modeling": ("grad", K, "book"),
    "prototype": ("goggles", Y, "cube"),
    "implement": ("hard", Y, "hammer"), "implement-spec": ("hard", W, "blueprint"), "tdd": ("goggles", G, "tube"),
    "diagnosing-bugs": ("fedora", K, "bug"), "codebase-design": ("beanie", B, "blocks"),
    "improve-codebase-architecture": ("hard", R, "arch"), "migrate-to-shoehorn": ("cap", G, "shoe"),
    "setup-ts-deep-modules": ("beanie", P, "gear"),
    "code-review": ("fedora", BR, "lens"), "pr": ("cap", O, "branch"), "triage": ("phones", R, "trays"),
    "retro": ("band", P, "clock"), "git-guardrails-claude-code": ("hard", B, "shield"),
    "setup-matt-pocock-skills": ("cap", R, "wrench"), "ea": ("top", K, "agents"), "handoff": ("band", R, "baton"),
    "claude-handoff": ("goggles", O, "plane"), "loop-me": ("beanie", G, "loop"), "wizard": ("wizard", P, "wand"),
    "ask-matt": ("propeller", R, "question"), "find-skills": ("explorer", BR, "compass"),
    "frontend-design": ("beanie", P, "laptop"), "theme-factory": ("beret", G, "swatches"), "web-artifacts-builder": ("hard", O, "window"),
    "webapp-testing": ("goggles", B, "cursor"), "web-design-guidelines": ("beret", K, "ruler"), "vercel-react-best-practices": ("cap", K, "bolt"),
    "accessibility": ("propeller", G, "eye"), "web-quality-audit": ("phones", B, "check"), "performance": ("goggles", R, "gauge"),
    "emil-design-eng": ("beret", O, "ball"), "improve-animations": ("top", BR, "gavel"),
    "writing-for-agents": ("beanie", R, "robot"), "writing-fragments": ("cap", Y, "notes"), "writing-beats": ("phones", O, "beats"),
    "writing-shape": ("fedora", GR, "pen"), "humanizer": ("propeller", P, "eraser"), "baoyu-youtube-transcript": ("phones", W, "video"),
    "teach": ("grad", B, "board"), "wait-what": ("party", P, "megaphone"), "scaffold-exercises": ("band", B, "weights"),
    "founder-board": ("top", P, "votes"), "founder-competitors": ("crown", Y, "chess"), "founder-consumer": ("cap", P, "cart"),
    "founder-pricing": ("fedora", G, "tag"), "founder-offer": ("party", R, "gift"), "founder-cfo": ("top", G, "calc"),
    "founder-marketing": ("cap", O, "megaphone"), "founder-brand": ("beret", P, "stamp"), "founder-ops": ("hard", G, "box"),
    "founder-launch": ("goggles", P, "rocket"), "founder-plan": ("fedora", K, "case"),
    "e2e-testing": ("goggles", B, "robot"), "springboot-patterns": ("beanie", G, "leaf"), "springboot-tdd": ("goggles", O, "tube"),
    "springboot-security": ("hard", R, "shield"), "springboot-verification": ("hard", W, "check"), "jpa-patterns": ("cap", G, "db"),
    "java-coding-standards": ("beret", BR, "coffee"), "api-design": ("phones", G, "plug"), "backend-patterns": ("cap", K, "laptop"),
    "hexagonal-architecture": ("hard", Y, "hexagon"), "error-handling": ("explorer", BR, "bug"), "postgres-patterns": ("top", B, "db"),
    "database-migrations": ("band", O, "trays"), "redis-patterns": ("cap", R, "bolt"), "git-workflow": ("beanie", O, "branch"),
    "docker-patterns": ("hard", B, "crates"), "deployment-patterns": ("goggles", R, "rocket"), "software-factory": ("hard", O, "gear"),
    "react-patterns": ("propeller", B, "atom"), "typescript-patterns": ("grad", K, "typed"), "nextjs-turbopack": ("goggles", G, "gauge"),
    "perfect-docs": ("fedora", B, "docs"),
    "planning-with-files": ("cap", G, "notes"), "last30days": ("explorer", "#D9C08A", "clock"), "systematic-debugging": ("fedora", GR, "lens"),
    "playwright-cli": ("goggles", O, "check"), "find-docs": ("grad", R, "books"), "supabase": ("beanie", R, "db"), "deploy-to-vercel": ("top", K, "plane"),
    "mcp-builder": ("hard", G, "plug"), "agent-browser": ("beanie", B, "compass"), "n8n-workflow-patterns": ("cap", R, "branch"),
    "n8n-agents": ("phones", P, "agents"), "prompt-master": ("wizard", B, "wand"), "canvas-design": ("beret", R, "palette"),
    "impeccable": ("crown", Y, "ruler"), "ui-ux-pro-max": ("goggles", G, "swatches"), "design-critique": ("top", BR, "eye"),
    "frontend-slides": ("party", B, "board"), "copywriting": ("fedora", R, "pen"), "cro": ("band", G, "gauge"), "offers": ("party", G, "gift"),
    "devkit": ("hard", O, "case"), "ingles": ("grad", B, "mic"), "playwright": ("goggles", G, "cursor"),
    "ads": ("cap", B, "megaphone"), "seo-audit": ("explorer", BR, "binoc"), "content-strategy": ("propeller", O, "tickets"),
    "social": ("beanie", O, "video"), "marketing-psychology": ("grad", P, "question"), "call-prep": ("phones", K, "case"),
}


def outfit(name):
    """A skill with no entry above still gets a hat and a prop, always the same ones."""
    looks = list(CAST.values()); n = zlib.crc32(name.encode())
    h, hc, _ = looks[n % len(looks)]
    return CAST.get(name) or (h, hc, looks[n // 97 % len(looks)][2])


def tile(l, x, y, c, art):
    l.rect(x, y + 2, 19, 19, tone(rgb(c), .7), 2).rect(x, y, 19, 19, c, 2)
    return l.art(x + 4, y + 4, art, {"#": W})


ICONS = {
    "code": ["..#.....#..", ".##.....##.", "##...#...##", "#....#....#", "#...##....#", "##..#....##", ".##.#...##.", "..#.....#.."],
    "pic": ["###########", "#.........#", "#......##.#", "#..#...##.#", "#.###.....#", "#######.#.#", "###########", "###########"],
    "chart": [".........##", ".......##.#", "......#....", "...##......", "..#....##..", ".....#.##..", "..##.#.##..", "..##.#.##..", "..##...##.."],
    "list": ["##.########", "##.########", "...........", "##.######..", "##.######..", "...........", "##.########", "##.########"],
    "bot": [".....#.....", ".....#.....", ".#########.", ".#..#.#..#.", "##..#.#..##", "##..#.#..##", ".#########.", ".##.....##.", ".#########."],
    "lens": ["..####.....", ".#....#....", "#......#...", "#......#...", "#......#...", ".#....#....", "..#####....", "......###..", ".......###.", "........##."],
    "pen": ["........##.", ".......####", "......####.", ".....####..", "....####...", "...####....", "..####.....", ".####......", ".##........", "#.........."],
    "rocket": [".....#.....", "....###....", "...#####...", "...##.##...", "...#####...", "..#######..", ".#########.", ".#..###..#.", "....#.#...."],
    "bolt": ["......##...", ".....##....", "....##.....", "...######..", "...######..", ".....##....", "....##.....", "...##......", "...#......."],
}


def scene(pupils):
    """The mascot at its desk. Without pupils, the page draws them and makes them follow the pointer."""
    img = Image.new("RGBA", (176, 116), (0, 0, 0, 0))
    go = lambda l, flat=False, k=2: paint(img, l, flat, k=k)
    skin = P
    # arms that reach the tiles from behind
    go(tentacle([(64, 82), (46, 56), (48, 40), (30, 42)], 5, 2, skin), k=1)
    go(tentacle([(108, 86), (140, 100), (140, 64), (157, 60)], 5, 2, skin), k=1)
    for x, y, c, i in ((12, 30, TEAL, "pic"), (3, 57, R, "pen"), (33, 7, "#27446F", "code"), (32, 61, G, "chart"), (121, 2, O, "bolt"),
                       (146, 16, B, "lens"), (155, 44, K, "list"), (154, 73, PINK, "bot")):
        go(tile(Layer(), x, y, c, ICONS[i]), k=1)
    go(tentacle([(106, 82), (134, 86), (139, 52), (130, 26)], 6, 3, skin))
    go(tentacle([(62, 88), (44, 102), (32, 94), (42, 85)], 5, 2, skin), k=1)
    # headphones, head, face
    go(Layer().ell(86, 45, 37, 38, K))
    go(Layer().rect(62, 70, 48, 42, skin, 4))
    go(Layer().ell(86, 45, 33, 33, skin).rect(60, 62, 52, 18, skin, 5))
    go(Layer().rect(48, 38, 8, 20, O, 2).rect(116, 38, 8, 20, O, 2))
    f = Layer()
    for x in (72, 100):
        f.ell(x, 46, 9, 10, INK).ell(x, 46, 8, 9, W)
        if pupils: f.ell(x + 1, 48, 4, 5, INK).rect(x - 1, 44, 3, 3, W)
    f.rect(80, 63, 12, 2, INK).rect(78, 61, 2, 2, INK).rect(92, 61, 2, 2, INK)
    f.rect(60, 59, 7, 3, "#E58FC4", 1).rect(105, 59, 7, 3, "#E58FC4", 1)
    f.ell(74, 22, 3, 2, "#A67BE3").ell(82, 18, 1, 1, "#A67BE3").ell(98, 21, 2, 1, "#A67BE3")
    for (x, y), c in f.p.items(): img.putpixel((x, y), c + (255,))
    # desk, plant, mug, laptop
    go(Layer().rect(4, 108, 168, 7, "#DDB071"))
    lp = Layer()
    for x0, y0, x1, y1 in ((40, 95, 32, 86), (41, 95, 41, 82), (42, 95, 50, 86), (40, 95, 29, 94), (43, 95, 53, 94)): lp.line(x0, y0, x1, y1, G, 2)
    img2 = Image.new("RGBA", img.size, (0, 0, 0, 0))
    paint(img2, lp, dx=-25, dy=3); img.alpha_composite(img2)
    go(Layer().rect(11, 98, 13, 10, W, 1))
    go(Layer().rect(36, 98, 10, 10, R, 1).rect(46, 100, 3, 1, R).rect(48, 101, 1, 4, R).rect(46, 105, 3, 1, R))
    go(Layer().poly([(112, 82), (150, 82), (144, 106), (106, 106)], "#6E7683"))
    go(Layer().rect(92, 105, 53, 3, GR, 1))
    e = Layer().line(120, 100, 124, 88, W, 2).rect(129, 91, 6, 2, W).rect(134, 92, 2, 8, W).rect(129, 94, 6, 2, W).rect(128, 95, 2, 4, W).rect(129, 98, 6, 2, W)
    for (x, y), c in e.p.items(): img.putpixel((x, y), c + (255,))
    # arms on the desk: one at the mug, one at the keyboard
    go(tentacle([(74, 94), (70, 112), (56, 106), (49, 99)], 5, 2, skin), k=1)
    go(tentacle([(92, 94), (90, 110), (102, 108), (110, 103)], 5, 2, skin), k=1)
    return img


def hero(out):
    save(scene(True), out / "hero.webp", 10)  # whole, for link previews
    save(scene(False), out / "hero-open.webp", 10)
    pupil = Image.new("RGBA", (9, 11), (0, 0, 0, 0))
    for (x, y), c in Layer().ell(4, 5, 4, 5, INK).rect(2, 1, 3, 3, W).p.items(): pupil.putpixel((x, y), c + (255,))
    save(pupil, out / "pupil.webp", 10)


def crew(out):
    names = ["wizard", "implement", "founder-competitors", "research", "frontend-design", "teach", "wait-what"]
    img = Image.new("RGBA", (7 * 42 + 4, 60), (0, 0, 0, 0))
    for i in range(70):
        x, y = (i * 53) % img.width, (i * 29) % 34
        c = rgb((O, B, G, Y, R, P)[i % 6]) + (255,)
        img.putpixel((x, y), c)
        if x + 1 < img.width: img.putpixel((x + 1, y), c)
    for i, n in enumerate(names):
        h, hc, _ = CAST[n]
        octopus(img, h, hc, skin_for(i, hc), dx=5 + i * 42, dy=16 - (5 if i % 2 else 0), up=True)
    save(img, out / "crew.webp", 5)


def draw(names, out):
    for i, (file, name) in enumerate(names + [("empty", "ask-matt"), ("icon", "domain-modeling")]):
        h, hc, it = outfit(name)
        im = Image.new("RGBA", (46, 50), (0, 0, 0, 0))
        octopus(im, h, hc, P if file == "icon" else skin_for(i, hc), it, dx=0, dy=6)
        save(im, out / f"{file}.webp", 5)
    hero(out); crew(out)
