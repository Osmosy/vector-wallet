#!/usr/bin/env python3
"""Поиск растрового логотипа в шапке: широкие PNG/JPG в res/drawable*."""
import glob, os
from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
roots = glob.glob(os.path.join(ROOT, "build", "base", "res", "drawable*"))
seen = {}
for r in roots:
    for p in glob.glob(os.path.join(r, "*.png")) + glob.glob(os.path.join(r, "*.jpg")):
        try:
            im = Image.open(p)
        except Exception:
            continue
        w, h = im.size
        seen.setdefault((os.path.basename(p), r.split('/')[-1]), (w, h, os.path.getsize(p)))

wide = [(k[0], k[1], v) for k, v in seen.items() if v[0] >= 100]
wide.sort(key=lambda x: -x[2][0])
print("широкие картинки (>=100px по ширине):")
for name, dpi, (w, h, size) in wide[:25]:
    print(f"  {name:<32} {dpi:<18} {w}x{h}  {size} Б")
