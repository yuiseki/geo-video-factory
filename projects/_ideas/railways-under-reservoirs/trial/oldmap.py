"""スタンフォード大学が公開する 5 万分の 1 地形図 (陸地測量部、パブリックドメイン) を、いまの緯度経度に合わせて切り出す。

ほかのスクリプトから読み込んで使う。地図は https://purl.stanford.edu/<番号> の IIIF から横 6000 px で取り、
tmp/.cache/railways-under-reservoirs/stanford/<番号>.jpg に置く。
外枠の太い線の 4 辺を見つけ、88.5 px 内側の図郭の 4 隅を、図郭の緯度経度 (日本測地系、経度に 10.4 秒を足す) に合わせる。
"""
import math
from functools import lru_cache
from pathlib import Path
import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[4]
C = ROOT / "tmp/.cache/railways-under-reservoirs"
Image.MAX_IMAGE_PIXELS = None
# 番号: (西の経度, 南の緯度)。どれも経度 15 分、緯度 10 分
SHEETS = {"my682qf7398": (143.0, 43 + 1 / 3), "bx561dj9658": (142.25, 43 + 1 / 3), "gq081mq0241": (142.0, 43.0), "sp940mt8807": (142.25, 43.0),
          "rv108zz9254": (141.75, 43 + 5 / 6), "qh269yy5828": (140.75, 39 + 1 / 6), "ts682bh2068": (138.5, 36.5), "pb902tq9560": (138.0, 36 + 2 / 3),
          "xt277cd7769": (139.25, 36.5), "mz328ws1177": (139.75, 37 + 1 / 6), "kx984wc1797": (137.5, 36 + 2 / 3), "vr693ms0104": (138.0, 35.0),
          "cb749dc6792": (137.75, 35.0), "qh891cs2419": (137.75, 35 + 1 / 6), "nw775hk5356": (133.0, 34.5),
          "hn424kr6627": (142.5, 43.0), "dq152bx3663": (139.75, 37 + 1 / 3), "ng836hs1293": (138.0, 36.5)}

# 外枠からの自動の推定がずれた版は、図郭の 4 隅 (北西、北東、南東、南西) を目で読んだ
HAND = {"bx561dj9658": [(969, 539), (5354.5, 558), (5351, 4602), (957.5, 4582)], "sp940mt8807": [(993.5, 495.5), (5377, 509), (5388, 4543), (963, 4523.5)],
        "gq081mq0241": [(1092, 509), (5420, 516), (5435, 4548), (1077, 4537)], "mz328ws1177": [(904, 480), (5338, 448), (5373, 4158), (920, 4194)],
        "ts682bh2068": [(953, 604.5), (5417, 600.5), (5436, 4298), (949.5, 4311.5)], "vr693ms0104": [(875, 570.5), (5432, 576), (5418.5, 4289.5), (861.5, 4287)],
        "qh269yy5828": [(1030.5, 533.5), (5305.5, 521), (5345, 4211.5), (1048, 4218.5)], "my682qf7398": [(1164.5, 605.5), (5260, 611), (5259, 4346.5), (1152.5, 4344)]}
# 図郭の経度に 10.4 秒が付かない側 (西、東)
OFF = {"my682qf7398": (0, 0), "bx561dj9658": (0, 0), "sp940mt8807": (0, 0), "gq081mq0241": (10.4, 0)}


def to_tokyo(lon, lat):
    return lon + 0.000046038 * lat + 0.000083043 * lon - 0.010040, \
        lat + 0.00010696 * lat - 0.000017467 * lon - 0.0046020


@lru_cache(4)
def load(sid):
    im = np.asarray(Image.open(C / "stanford" / f"{sid}.jpg").convert("L"))
    if sid in HAND:
        return im, HAND[sid], "hand"
    h, w = im.shape
    # 薄い版は明るさのしきい値を上げる
    dark = im < (130 if sid in {"pb902tq9560", "ts682bh2068", "qh891cs2419", "gq081mq0241"} else 105)

    def edge(axis, rev):
        pts = []
        n = h if axis == 0 else w
        for t in range(int(n * .25), int(n * .75), 12):
            line = dark[t] if axis == 0 else dark[:, t]
            line = line[::-1] if rev else line
            m = len(line)
            run = np.convolve(line, np.ones(9), "valid") >= 8.5
            # 台紙の端の濃い所を避け、続く長さが 9 から 26 px の線だけを取る
            i = int(m * .04)
            while i < m * .24:
                if run[i]:
                    j = i
                    while j < len(run) and run[j]:
                        j += 1
                    if j - i <= 24:
                        pts.append((t, m - 1 - i if rev else i)); break
                    i = j
                i += 1
        p = np.array(pts, float)
        for _ in range(6):
            k = np.polyfit(p[:, 0], p[:, 1], 1); r = np.abs(np.polyval(k, p[:, 0]) - p[:, 1])
            if r.max() < 3: break
            p = p[r <= max(3, np.percentile(r, 85))]
        return k, len(p)
    L, R, T, B = edge(0, 0), edge(0, 1), edge(1, 0), edge(1, 1)
    o = 88.5

    def cross(v, u):  # v: x=f(y), u: y=f(x)
        x = 0
        for _ in range(20):
            y = np.polyval(u, x); x = np.polyval(v, y)
        return x, y
    sh = lambda e, d: (e[0][0], e[0][1] + d)
    l, r, t, b = sh(L, o), sh(R, -o), sh(T, o), sh(B, -o)
    c = [cross(l, t), cross(r, t), cross(r, b), cross(l, b)]  # 北西、北東、南東、南西
    return im, c, [L[1], R[1], T[1], B[1]]


def to_px(sid, lon, lat):
    im, c, _ = load(sid)
    a, b = to_tokyo(np.asarray(lon, float), np.asarray(lat, float))
    w, s = SHEETS[sid]
    o, e = OFF.get(sid, (10.4, 10.4))
    u, v = (a - w - o / 3600) / (.25 + (e - o) / 3600), (s + 1 / 6 - b) * 6
    return tuple((1 - u) * (1 - v) * c[0][k] + u * (1 - v) * c[1][k] + u * v * c[2][k] + (1 - u) * v * c[3][k] for k in (0, 1))


def crop(sid, lon0, lat0, wm, hm, res=5.0):
    """中心 (lon0, lat0)、幅 wm、高さ hm (m) を res (m/px) で切る。戻り値は画像と、経緯度から画素への関数。"""
    im, *_ = load(sid)
    kx, ky = 111320 * math.cos(math.radians(lat0)), 111050
    W, H = int(wm / res), int(hm / res)
    X, Y = np.meshgrid(np.arange(W), np.arange(H))
    lon, lat = lon0 + (X - W / 2) * res / kx, lat0 - (Y - H / 2) * res / ky
    px, py = to_px(sid, lon, lat)
    ix, iy = np.clip(np.rint(px).astype(int), 0, im.shape[1] - 1), np.clip(np.rint(py).astype(int), 0, im.shape[0] - 1)
    return Image.fromarray(im[iy, ix]).convert("RGB"), lambda lo, la: ((np.asarray(lo) - lon0) * kx / res + W / 2, H / 2 - (np.asarray(la) - lat0) * ky / res)
