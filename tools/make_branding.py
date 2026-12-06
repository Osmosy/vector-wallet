#!/usr/bin/env python3
"""Брендинг Vector Wallet: шапка (title_bg.9.png) и иконки из логотипа репозиториев.

Шапка: 9-patch границы и маркеры сохраняются как в оригинале, интерьер перерисовывается
вертикальным градиентом, слева белая плашка с логотипом, справа «Vector Wallet».
Иконки: логотип на белой скруглённой плашке.
"""
import glob
import os
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = sys.argv[1] if len(sys.argv) > 1 else "build/base"
LOGO = sys.argv[2] if len(sys.argv) > 2 else os.path.expanduser("~/projects/vector-meat/assets/vector-logo.png")
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

GREEN_TEXT = (255, 255, 255, 255)
GREEN_ACCENT = (232, 247, 238, 255)
SS = 4  # суперсэмплинг


def trim_white(im):
    im = im.convert("RGB")
    w, h = im.size
    px = im.load()
    xs, ys = [], []
    for y in range(0, h, 2):
        for x in range(0, w, 2):
            r, g, b = px[x, y]
            if r < 245 or g < 245 or b < 245:
                xs.append(x)
                ys.append(y)
    if not xs:
        return im
    return im.crop((max(min(xs) - 4, 0), max(min(ys) - 4, 0), min(max(xs) + 4, w), min(max(ys) + 4, h)))


def logo_fit(box_w, box_h):
    im = trim_white(Image.open(LOGO))
    w, h = im.size
    k = min(box_w / w, box_h / h)
    return im.resize((max(1, int(w * k)), max(1, int(h * k))), Image.LANCZOS).convert("RGBA")


def make_title(src, dst):
    """Внутренняя область рисуется на полотне ×SS и уменьшается Ланчосом.

    Без суперсэмплинга тонкие штрихи ('l' в «Wallet») на ldpi/mdpi выпадают в просвет
    и слово читается как «Wa llet».
    """
    im = Image.open(src).convert("RGBA")
    w, h = im.size
    iw, ih = w - 2, h - 2
    px = im.load()
    sample_x = min(w - 8, w - 2)
    rows = [px[sample_x, y] for y in range(h)]

    big = Image.new("RGBA", (iw * SS, ih * SS), (0, 0, 0, 0))
    bd = ImageDraw.Draw(big)
    for y in range(ih):
        bd.rectangle([0, y * SS, iw * SS, (y + 1) * SS - 1], fill=rows[y + 1])

    pad = max(2, round(ih * 0.16)) * SS
    chip = ih * SS - 2 * pad
    bd.rounded_rectangle([pad, pad, pad + chip, pad + chip], radius=max(2, chip // 6),
                         fill=(255, 255, 255, 235))
    lg = logo_fit(chip - chip // 5, chip - chip // 5)
    big.alpha_composite(lg, (pad + (chip - lg.size[0]) // 2, pad + (chip - lg.size[1]) // 2))

    size = max(11, round(ih * 0.42)) * SS
    try:
        font = ImageFont.truetype(FONT_BOLD, size)
    except Exception:
        font = ImageFont.load_default()

    space = bd.textlength(" ", font=font)
    x = pad + chip + max(4, round(ih * 0.10)) * SS
    y = (ih * SS - size) // 2 - round(ih * 0.04) * SS
    bd.text((x, y), "Vector", font=font, fill=GREEN_TEXT)
    x2 = x + bd.textlength("Vector", font=font) + space
    bd.text((x2, y), "Wallet", font=font, fill=GREEN_ACCENT)

    out = im.copy()
    out.alpha_composite(big.resize((iw, ih), Image.LANCZOS), (1, 1))

    # Маркеры 9-patch: зона растяжения должна быть в пустой зелёной части, иначе при ширине
    # больше картинки растягивается столбец, попавший в надпись, и «Wallet» разрывает пробел.
    op = out.load()
    for x in range(w):
        op[x, 0] = (0, 0, 0, 0)
    for y in range(h):
        op[0, y] = (0, 0, 0, 0)
    for x in range(max(1, w - 5), w - 1):
        op[x, 0] = (0, 0, 0, 255)
    op[0, h - 6] = (0, 0, 0, 255)

    out.save(dst)
    return (w, h)


def make_icon(dst, size, radius_ratio=0.22):
    s = max(64, size * 4)
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, s - 1, s - 1], radius=max(2, int(s * radius_ratio)),
                        fill=(255, 255, 255, 255))
    pad = max(1, int(s * 0.10))
    lg = logo_fit(s - 2 * pad, s - 2 * pad)
    im.alpha_composite(lg, ((s - lg.size[0]) // 2, (s - lg.size[1]) // 2))
    im.resize((size, size), Image.LANCZOS).save(dst)


if __name__ == "__main__":
    made = []
    for p in glob.glob(os.path.join(ROOT, "res", "drawable*", "title_bg.9.png")):
        made.append((p, make_title(p, p)))
    for p in glob.glob(os.path.join(ROOT, "res", "drawable*", "icon.png")) + \
             glob.glob(os.path.join(ROOT, "res", "drawable*", "icon_about_content.png")) + \
             glob.glob(os.path.join(ROOT, "res", "drawable*", "icon_about.png")):
        size = Image.open(p).size[0]
        make_icon(p, size)
    for p, sz in made:
        print("шапка:", p.split("/res/")[-1], sz)
    print("логотип:", LOGO)
