"""12月24日 (サンタ) と 12月25日 (地球の日付) の v5.1 サムネイル。素材と部品は v5 の生成コードから借りる。"""

import sys
from unittest.mock import patch

import thumbnail_v51 as v51
import v5_christmas as xmas
from PIL import Image, ImageDraw, ImageFont
from thumbnail_v5 import SANS, module

SANTA = "2026-12-24-santa-delivers-japan"
DATES = "2026-12-25-christmas-timezone"
cards = module(v51.ROOT / "projects/2026/12/18/christmas-timezone/packaging/thumbs.py")
DAY = {**cards.DAY, 25: v51.RED}  # 札の大きな数字も純色の赤にする


def page(day, w, month=False):
    """日めくりの札。数字だけを大きく中央に置く。"""
    h = int(w * 1.2)
    im = Image.new("RGBA", (w, h))
    d = ImageDraw.Draw(im)
    band = int(h * 0.27)
    d.rounded_rectangle((0, 0, w - 1, h - 1), w // 11, fill="white", outline=v51.INK, width=6)
    d.rounded_rectangle((0, 0, w - 1, band), w // 11, fill=DAY[day], outline=v51.INK, width=6,
                        corners=(True, True, False, False))
    if month:
        d.text((w / 2, band / 2), "12月", "white", ImageFont.truetype(SANS, int(band * 0.76)), anchor="mm")
    d.text((w / 2, (h + band) / 2), str(day), DAY[day], ImageFont.truetype(SANS, int(w * 0.72)), anchor="mm")
    return im


def quiet(target, *names):
    """v5 の部品から、小さい字や印などを外す。"""
    stack = [patch.object(target, n) for n in names]
    for p in stack:
        p.start()
    return stack


def without(target, names, draw, *args):
    stack = quiet(target, *names)
    try:
        return draw(*args)
    finally:
        for p in stack:
            p.stop()


# ---- 12月24日 サンタは一晩で日本の子ども全員に届けられるか ----------------


def santa_archive():
    frame, mask, _ = xmas.land(800, 668, 124.6, 23.6, 46.3)
    card = Image.new("RGB", mask.size, "#cfe3dc")
    card.paste("#fbf6e4", (0, 0), mask)
    xmas.route(card, frame, v51.RED)
    xmas.sleigh(card, 205, 165, 360)
    return v51.paper("全員に", "届く？", card, seal=(1150, 545))


def santa_observation():
    sky = without(xmas, ("text", "stamp", "flake", "sleigh"), xmas.night, True)
    moved = sky.copy()
    moved.paste(sky, (90, 0))
    xmas.sleigh(moved, 1075, 230, 400)
    return v51.observe(moved, "サンタは", "間に合う？")


def santa_mystery():
    frame, mask, edge = xmas.land(*v51.SIZE, 128.9, 13.0, 38.26)
    im = Image.new("RGB", v51.SIZE, "#c4e6e2")
    im.paste("#488670", (0, 0), mask)
    im.paste("#8cb7a0", (0, 0), edge)
    im = v51.ask(im, ("何時", v51.RED), ("に来る？", v51.INK), seal=(850, 630))
    xmas.sleigh(im, 330, 440, 560)
    d = ImageDraw.Draw(im)
    x, y = frame.xy(35.69, 139.69)
    d.line((x, y, 1090, 490), fill=xmas.PINE, width=11)
    d.rounded_rectangle((955, 422, 1225, 558), 18, fill=xmas.PINE, outline="white", width=6)
    d.text((1090, 487), "東京", "white", ImageFont.truetype(SANS, 104), anchor="mm")
    d.ellipse((x - 25, y - 25, x + 25, y + 25), fill=v51.RED, outline="white", width=7)
    return im


# ---- 12月25日 夜7時、地球に日付はいくつ？ ---------------------------------


def pacific():
    im, _ = without(cards, ("text", "stamp"), cards.pacific, "")
    return im


def dates_archive():
    # 地図は背景。24、25、26 日の札だけを見せる。
    card = pacific().crop((120, 290, 635, 720)).resize((800, 668), v51.LANCZOS)
    for day, x, y, angle in ((24, 138, 390, 0), (25, 400, 390, 0), (26, 662, 390, 0)):
        cards.put(card, page(day, 246), x, y, angle)
    return v51.paper("地球は今", "何日？", card)


def dates_observation():
    sky, _ = cards.night_sky(moon=(1090, 290, 215))
    cards.put(sky, page(25, 330, month=True), 1090, 320)
    return v51.observe(sky, "クリスマス", "何時間？")


def dates_mystery():
    im = v51.ask(pacific(), ("いま", v51.INK), ("何日？", v51.RED), seal=(885, 648))
    d = ImageDraw.Draw(im)
    for place, day, x, y in ((cards.TOKYO, 25, 170, 500), (cards.PAGO, 24, 540, 500), (cards.KIRITIMATI, 26, 1080, 470)):
        a, b = cards.xy(place)
        d.line((a, b, x, y), fill=v51.INK, width=11)
        d.ellipse((a - 25, b - 25, a + 25, b + 25), fill=DAY[day], outline="white", width=7)
        cards.put(im, page(day, 250), x, y)
    return im


EPISODES = {
    SANTA: (santa_archive, santa_observation, santa_mystery),
    DATES: (dates_archive, dates_observation, dates_mystery),
}


def render(root, slugs=tuple(EPISODES)):
    for slug in slugs:
        v51.save_set(root / slug / "thumbnails/v5.1", tuple(draw() for draw in EPISODES[slug]))


if __name__ == "__main__":
    render(v51.ROOT / "projects/_release/2026-12", sys.argv[1:] or tuple(EPISODES))
