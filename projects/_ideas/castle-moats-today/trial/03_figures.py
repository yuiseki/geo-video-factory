"""図を描く (再現の手順は 01_osm.py の冒頭)。

出力 (trial/out/): check-1.png から check-4.png (全部の城の確かめ用)、ranking.png (残った割合の順)、
  castle-<名前>.png (代表の 6 城で、明治の堀をいまの地図に重ねる)
背景: 地理院タイル (淡色地図)、明治の堀: 地理院「明治期の低湿地」を加工、いまの使われ方: OpenStreetMap contributors (ODbL)
"""
import csv
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from castles import C, EXTRA_ONLY
from tiles import CACHE, mosaic

HERE = Path(__file__).resolve().parent
OUT = HERE / 'out'
OUT.mkdir(exist_ok=True)
COL = [(26, 110, 200), (90, 190, 235), (220, 30, 40), (240, 140, 20), (150, 80, 180), (120, 90, 60), (60, 150, 70),
       (110, 110, 110)]
NAME = ['残る', '細い水路', '線路・駅', '道路', '学校', '役所・病院など', '公園・城跡', '住宅・店・ほか']
FP = '/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc'


def font(s):
    return ImageFont.truetype(FP, s)


def overlay(name, size, fill=True):
    c = C[name]
    z = np.load(CACHE / 'masks' / f'{name}.npz')
    b, _, _ = mosaic('pale', c['lat'], c['lon'], c['half'], 16)
    g = np.asarray(Image.blend(b.convert('L').convert('RGB'), Image.new('RGB', b.size, 'white'), .45)).astype(float)
    n = min(g.shape[0], g.shape[1])
    col = np.array(COL, float)[z['lab']]
    m = z['m'][..., None] > 0
    if fill:
        g = np.where(m, g * .35 + col * .65, g)
    else:
        k = cv2.dilate(z['k'].astype(np.uint8), np.ones((5, 5), np.uint8))[..., None] > 0
        g = np.where(k, col, g)
    return Image.fromarray(g[:n, :n].astype(np.uint8)).resize((size, size), Image.LANCZOS)


def check():
    names = list(C)
    for p in range(0, len(names), 9):
        im = Image.new('RGB', (2100, 2100), 'white')
        for i, n in enumerate(names[p:p + 9]):
            im.paste(overlay(n, 694), (i % 3 * 700, i // 3 * 700))
            ImageDraw.Draw(im).text((i % 3 * 700 + 8, i // 3 * 700 + 4), n, fill='black', font=font(34),
                                    stroke_width=4, stroke_fill='white')
        im.save(OUT / f'check-{p // 9 + 1}.png')


SRC = '明治の堀: 国土地理院「明治期の低湿地」を加工　いまの使われ方: OpenStreetMap contributors (ODbL)'
CASES = ['広島城', '福山城', '彦根城', '姫路城', '高松城', '久留米城']


def legend(d, x, y, s, gap):
    for i, n in enumerate(NAME):
        d.rectangle((x, y + 4, x + s, y + 4 + s), fill=COL[i])
        d.text((x + s + 8, y), n, fill='black', font=font(s))
        x += s + 8 + d.textlength(n, font=font(s)) + gap


def ranking():
    rows = [r for r in csv.DictReader(open(HERE.parent / 'research/moats.csv')) if r['城'] not in EXTRA_ONLY]
    W, H, top, x0, bw = 1920, 1490, 150, 330, 1330
    step = (H - top - 60) / len(rows)
    im = Image.new('RGB', (W, H), 'white')
    d = ImageDraw.Draw(im)
    d.text((30, 16), f'明治の地図にあった {len(rows)} の城の堀は、いま何になっているか (堀の中心線の長さの割合)', fill='black', font=font(40))
    legend(d, 30, 92, 28, 34)
    for i, r in enumerate(rows):
        y = top + i * step
        T = sum(int(r[f'{n}m']) for n in NAME)
        d.text((30, y + 2), r['城'], fill='black', font=font(29))
        d.text((190, y + 6), f"{int(r['堀の長さm']) / 1000:.1f} km", fill=(90, 90, 90), font=font(24))
        x = x0
        for n, c in zip(NAME, COL):
            w = bw * int(r[f'{n}m']) / T
            d.rectangle((x, y + 3, x + w, y + step - 5), fill=c)
            x += w
        d.text((x0 + bw + 14, y + 2), f"残る {float(r['残る%']):.0f}%", fill=COL[0], font=font(29))
    d.text((30, H - 42), SRC, fill=(70, 70, 70), font=font(22))
    im.save(OUT / 'ranking.png')


def cases():
    rows = {r['城']: r for r in csv.DictReader(open(HERE.parent / 'research/moats.csv'))}
    for n in CASES:
        im = Image.new('RGB', (1500, 1650), 'white')
        im.paste(overlay(n, 1500), (0, 70))
        d = ImageDraw.Draw(im)
        r = rows[n]
        d.text((16, 10), f"{n}  明治の堀 {int(r['堀の長さm']) / 1000:.1f} km のうち、残るのは {float(r['残る%']):.0f}%", fill='black', font=font(40))
        legend(d, 16, 1580, 24, 20)
        d.text((16, 1618), SRC + '　背景: 地理院タイル (淡色地図)', fill=(70, 70, 70), font=font(20))
        im.save(OUT / f'castle-{n}.png')


if __name__ == '__main__':
    check()
    ranking()
    cases()
