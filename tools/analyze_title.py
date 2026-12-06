#!/usr/bin/env python3
"""Анализ шапки: маркеры 9-patch, горизонтальная однородность фона, где логотип."""
from PIL import Image
import sys

p = sys.argv[1] if len(sys.argv) > 1 else "build/base/res/drawable-hdpi-v4/title_bg.9.png"
im = Image.open(p).convert("RGBA")
w, h = im.size
px = im.load()


def blackish(c):
    return c[0] < 40 and c[1] < 40 and c[2] < 40 and c[3] > 200


def runs(seq):
    out, start = [], None
    for i, v in enumerate(seq):
        if v and start is None:
            start = i
        elif not v and start is not None:
            out.append((start, i - 1))
            start = None
    if start is not None:
        out.append((start, len(seq) - 1))
    return out


top = [blackish(px[x, 0]) for x in range(w)]
left = [blackish(px[0, y]) for y in range(h)]
right = [blackish(px[w - 1, y]) for y in range(h)]
bottom = [blackish(px[x, h - 1]) for x in range(w)]
print("size", (w, h))
print("top   (stretch X):", runs(top))
print("left  (stretch Y):", runs(left))
print("right (padding Y):", runs(right))
print("bottom(padding X):", runs(bottom))

print("\nгоризонтальный профиль y=36 (x=260..470):")
vals = [px[x, 36] for x in range(260, 470, 30)]
print(vals)
print("вертикальный профиль x=400:")
print([(y, px[400, y]) for y in range(0, h, 10)])

print("\nуглы (alpha):", [px[x, y][3] for x, y in [(0, 0), (1, 1), (2, 2), (w - 1, 0), (0, h - 1)]])
print("непрозрачных в строке 1:", sum(1 for x in range(w) if px[x, 1][3] > 0))
