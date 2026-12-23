"""12月23日 ホワイトクリスマスの回の v5.1 サムネイル 3 案。クリスマスの部品は v5_christmas.py から借りる。"""

import csv
import json
import math
from collections import defaultdict
from unittest.mock import patch

import thumbnail_v51 as v51
import v5_christmas as xmas
from PIL import Image, ImageDraw, ImageFont
from thumbnail_v5 import SANS

SLUG = "2026-12-23-white-christmas-odds"


def snow_cover():
    """1991〜2020 年の 12 月 25 日に、雪が積もっていた年の割合。(緯度, 経度, 割合) を返す。"""
    years = defaultdict(list)
    with (xmas.weather.CACHE / "station_year.csv").open() as f:
        for row in csv.DictReader(f):
            if 1991 <= int(row["year"]) <= 2020 and int(row["has_depth"]):
                years[row["block"]].append(int(row["B"]))
    stations = json.loads((xmas.weather.CACHE / "stations.json").read_text())
    return [(s["lat"], s["lon"], sum(v) / len(v)) for s in stations if (v := years[s["block"]])]


def archive():
    frame, mask, _ = xmas.land(800, 668, 124.6, 23.6, 46.3)
    card = Image.new("RGB", mask.size, "#cfe3dc")
    card.paste("#1f6a55", (0, 0), mask)
    d = ImageDraw.Draw(card)
    for lat, lon, p in snow_cover():
        if p == 0:
            continue
        x, y = frame.xy(lat, lon)
        r = 5 + 17 * math.sqrt(p)
        d.ellipse((x - r, y - r, x + r, y + r), fill="white", outline=xmas.PINE, width=2)
    tree = Image.new("RGBA", (420, 620))
    xmas.tree(ImageDraw.Draw(tree), 210, 610, 507, True)
    tree = tree.resize((231, 341), v51.LANCZOS)
    card.paste(tree, (548, 285), tree)
    return v51.paper("積もる街", "はどこ？", card, seal=(533, 104))


def observation():
    # 夜景から v5 の字と印、字に重なる結晶を外し、ツリーと月を右へ寄せる。
    with patch.object(xmas, "text"), patch.object(xmas, "stamp"), patch.object(xmas, "flake"):
        sky = xmas.night(False)
    moved = sky.copy()
    moved.paste(sky, (125, 0))
    return v51.observe(moved, "クリスマス", "東京に雪？")


def mystery():
    frame, mask, edge = xmas.land(*v51.SIZE, 128.9, 13.0, 38.26)
    im = Image.new("RGB", v51.SIZE, "#c4e6e2")
    im.paste("#488670", (0, 0), mask)
    im.paste("#8cb7a0", (0, 0), edge)
    d = ImageDraw.Draw(im)
    for x, y, r in ((905, 610, 60), (765, 640, 36)):
        xmas.flake(d, x, y, r, "white", 9)
    im = v51.ask(im, ("雪が", v51.INK), ("降る", v51.RED), ("のは？", v51.INK), seal=(600, 632))
    d = ImageDraw.Draw(im)
    f = ImageFont.truetype(SANS, 104)
    for name, lat, lon, a, b in (("福岡", 33.59, 130.402, 235, 372), ("東京", 35.69, 139.69, 1105, 480)):
        x, y = frame.xy(lat, lon)
        d.line((x, y, a, b), fill=xmas.PINE, width=11)
        d.rounded_rectangle((a - 135, b - 68, a + 135, b + 68), 18, fill=xmas.PINE, outline="white", width=6)
        d.text((a, b - 3), name, "white", f, anchor="mm")
        d.ellipse((x - 25, y - 25, x + 25, y + 25), fill=v51.RED, outline="white", width=7)
    return im


def render(root):
    v51.save_set(root / SLUG / "thumbnails/v5.1", (archive(), observation(), mystery()))


if __name__ == "__main__":
    render(v51.ROOT / "projects/_release/2026-12")
