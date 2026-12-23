"""数え落としの見積もり。国道のトンネル (100 m 以上) の線から 2.5 km 以内にある「峠」の名前の点のうち、機械が数えなかった物を母集団にし、
無作為に 48 点を選んで、地形図の画像 (国土地理院の標準地図、ズーム 15) に並べる。人が見て、数えるべきだった物の割合を出す。
使い方: 07_miss.py miss (数え落とし)   07_miss.py hit (数えた A の無作為 30)   07_miss.py all (A の全部)
出力: tmp/.cache/bypassed-passes/sheet_*.png と sheet_*.txt"""
import importlib
import json
import math
import pickle
import random
import sys
import time
import urllib.request
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
T = importlib.import_module('05_tally')
C = T.C
REPO = C.parents[2]
FONT = ImageFont.truetype('/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc', 20)
Z = 15


def tile(z, x, y, layer='std'):
    p = REPO / f'tmp/.cache/gsi/{layer}/{z}/{x}/{y}.png'
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(urllib.request.urlopen(f'https://cyberjapandata.gsi.go.jp/xyz/{layer}/{z}/{x}/{y}.png', timeout=60).read())
        time.sleep(0.05)
    return Image.open(p).convert('RGB')


def px(lon, lat, z=Z):
    n = 2 ** z * 256
    return (lon + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n


def panel(lon, lat, size=620, lines=(), z=Z):
    X, Y = px(lon, lat, z)
    x0, y0 = X - size / 2, Y - size / 2
    im = Image.new('RGB', (size, size), 'white')
    for i in range(int(x0 // 256), int((x0 + size) // 256) + 1):
        for j in range(int(y0 // 256), int((y0 + size) // 256) + 1):
            try:
                im.paste(tile(z, i, j), (int(i * 256 - x0), int(j * 256 - y0)))
            except OSError:
                pass
    d = ImageDraw.Draw(im)
    for xy, col, w in lines:
        d.line([(px(*p, z)[0] - x0, px(*p, z)[1] - y0) for p in xy], fill=col, width=w)
    d.ellipse([size / 2 - 9, size / 2 - 9, size / 2 + 9, size / 2 + 9], outline='red', width=3)
    return im


def main():
    what = sys.argv[1]
    tun = [t for t in pickle.load(open(C / 'nat_tunnels.pkl', 'rb')) if t[3] >= 0.1]
    if what == 'miss':
        ends = np.array([(p[0], p[1]) for t in tun for p in t[4:7]])
        got = {(r['name'], round(r['pts'][0][0], 3), round(r['pts'][0][1], 3)) for r in T.S}
        N = importlib.import_module('03_count').NAMES
        pool = []
        for n, pts in N:
            x, y = pts[0][:2]
            if '峠' not in n or any(n == g[0] and abs(x - g[1]) < .012 and abs(y - g[2]) < .012 for g in got):
                continue
            if np.hypot((ends[:, 0] - x) * 111.3 * math.cos(math.radians(y)), (ends[:, 1] - y) * 111).min() <= 2.5:
                pool.append((n, x, y))
        print('トンネルから 2.5 km 以内の峠の名前で、数えなかった物', len(pool))
        random.seed(20261224)
        pick = [(n, x, y, '') for n, x, y in random.sample(sorted(pool), min(48, len(pool)))]
    else:
        random.seed(20261224)
        A = sorted([r for r in T.S if r['grade'] == 'A'], key=lambda r: (r['name'], r['no']))
        pick = [(r['name'], *r['pts'][0][:2], f"{r['no']} {r['tname']} {r['tyear']}", r) for r in random.sample(A, min(30, len(A)))]
    nat = [t for t in tun]
    if what == 'all':       # A の全部。目で見て、別の道の峠を落とすための一覧
        pick = [(r['name'], *r['pts'][0][:2], f"{r['no']} {r['tname'][:9]} {r['tyear']}", r) for r in sorted([r for r in T.S if r['grade'] == 'A'], key=lambda r: (r['pref'], r['name'], r['no']))]
    log = open(C / f'sheet_{what}.txt', 'w')
    for s in range(0, len(pick), 12):
        im = Image.new('RGB', (4 * 624, 3 * 652), 'white')
        for k, r in enumerate(pick[s:s + 12]):
            L = [((t[4], t[6], t[5]), (255, 0, 200), 5) for t in nat if abs(t[6][0] - r[1]) < .05 and abs(t[6][1] - r[2]) < .04]
            if len(r) > 4:
                L += [(r[4]['old'], (230, 80, 0), 4), (r[4]['new'], (0, 90, 230), 4)]
            q = panel(r[1], r[2], lines=L) if what != 'all' else panel(r[1], r[2], lines=L, z=14)
            x, y = k % 4 * 624, k // 4 * 652
            im.paste(q, (x, y + 28))
            ImageDraw.Draw(im).text((x + 4, y + 1), f'{s + k + 1} {r[0]} {r[3]}', font=FONT, fill='black')
            print(s + k + 1, r[0], r[1], r[2], r[3], file=log)
        im.save(C / f'sheet_{what}_{s // 12}.png')
    print('枚', math.ceil(len(pick) / 12))


if __name__ == '__main__':
    main()
