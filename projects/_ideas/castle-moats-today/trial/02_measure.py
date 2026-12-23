"""明治の地図の堀が、いま何になっているかを測る (再現の手順は 01_osm.py の冒頭)。

1. 地理院「明治期の低湿地」の水の面を、castles.py の範囲で抜き出す (1 画素は約 2 m)。
2. いま残る堀との重なりが最も大きくなるずれを、上下左右 40 m まで探して合わせる。重なりが少ない城は動かさない。
3. 堀の中心線を引き、線の上の点ごとに、いまの OSM で何があるかを読む。
   中心線から 12 m 以内に水の面があれば「残る」、暗渠でない水路の線だけがあれば「細い水路」、
   それ以外は、線路と駅、道路、学校、役所や病院、公園や城跡、そのほか (住宅、店、ビル、駐車場など) の順に決める。
4. 面積でも同じ区分を出す。地図全体を 8 方向に 10 m ずらして測り直し、残った割合の幅を出す。
出力: research/moats.csv、tmp/.cache/castle-moats-today/masks/<城>.npz
"""
import csv
import math
from pathlib import Path

import cv2
import numpy as np
import pandas as pd
import shapely
from skimage.morphology import skeletonize

from castles import C, EXTRA_ONLY, WATER
from tiles import CACHE, mosaic, to_px

HERE = Path(__file__).resolve().parent
KINDS = ['残る', '細い水路', '線路・駅', '道路', '学校', '役所・病院など', '公園・城跡', '住宅・店・ほか']
ROAD = dict(motorway=9, trunk=11, primary=10, secondary=8, tertiary=6.5, unclassified=4, residential=3.5,
            living_street=3.5, service=2.5, pedestrian=4, motorway_link=4, trunk_link=5, primary_link=5,
            secondary_link=4, tertiary_link=4)
OPEN = dict(line=pd.read_parquet(CACHE / 'osm_line.parquet'), polygon=pd.read_parquet(CACHE / 'osm_polygon.parquet'))
R = 6378137
Z = 16


def layers(name, c, x0, y0, shape, mpp):
    """いまの地物を、堀の画像と同じ画素の面にする。"""
    def pix(g):
        a = shapely.get_coordinates(g)
        n = 256 * 2 ** Z
        w = 2 * math.pi * R
        return np.stack([a[:, 0] / w * n + n / 2 - x0, n / 2 - a[:, 1] / w * n - y0], 1)

    def fill(df):
        m = np.zeros(shape, np.uint8)
        for g in shapely.from_wkb(df.way.values):
            for p in shapely.get_parts(g):
                t = np.zeros(shape, np.uint8)
                cv2.fillPoly(t, [np.round(pix(p.exterior)).astype(np.int32)], 1)
                for h in p.interiors:
                    cv2.fillPoly(t, [np.round(pix(h)).astype(np.int32)], 0)
                m |= t
        return m

    def stroke(df, half):
        m = np.zeros(shape, np.uint8)
        for g, h in zip(shapely.from_wkb(df.way.values), half):
            for p in shapely.get_parts(g):
                cv2.polylines(m, [np.round(pix(p)).astype(np.int32)], False, 1, max(1, round(2 * h / mpp)))
        return m

    L = OPEN['line'][OPEN['line'].castle == name]
    P = OPEN['polygon'][OPEN['polygon'].castle == name]
    up_l = ~L.tunnel.isin(['yes', 'culvert', 'building_passage', 'covered'])
    water = fill(P[(P.natural == 'water') | P.waterway.isin(['riverbank', 'dock'])])
    ditch = L[L.waterway.notna() & up_l]
    thin = stroke(ditch, [1.0] * len(ditch))
    rl = L[L.railway.isin(['rail', 'light_rail', 'tram', 'narrow_gauge', 'monorail', 'subway']) & up_l]
    track = stroke(rl, [1.0] * len(rl))
    rail = stroke(rl, [3.0] * len(rl)) | fill(P[(P.landuse == 'railway') | P.building.isin(['train_station'])
                                              | P.railway.isin(['station', 'platform'])])
    rd = L[L.highway.isin(list(ROAD)) & ~L.tunnel.isin(['yes'])]
    road = stroke(rd, rd.highway.map(ROAD))
    school = fill(P[P.amenity.isin(['school', 'university', 'college', 'kindergarten'])])
    office = fill(P[P.amenity.isin(['townhall', 'hospital', 'courthouse', 'police', 'fire_station', 'public_building',
                                    'library', 'community_centre', 'theatre', 'arts_centre', 'prison', 'post_office'])
                    | P.office.isin(['government']) | P.building.isin(['government', 'public'])
                    | P.landuse.isin(['institutional', 'military']) | P.tourism.isin(['museum'])])
    park = fill(P[P.leisure.isin(['park', 'garden', 'pitch', 'stadium', 'sports_centre', 'track', 'playground'])
                  | P.historic.notna() | P.landuse.isin(['recreation_ground', 'grass', 'forest'])
                  | P.natural.isin(['wood', 'grassland', 'scrub'])])
    return dict(water=water, thin=thin, rail=rail, track=track, road=road, school=school, office=office, park=park)


def moat_mask(c):
    im, (x0, y0), mpp = mosaic('swale', c['lat'], c['lon'], c['half'], Z)
    a = np.asarray(im.convert('RGB')).astype(int)
    cx, cy = to_px(c['lat'], c['lon'], Z)

    def poly(pts):
        m = np.zeros(a.shape[:2], np.uint8)
        q = np.array([[cx - x0 + e / mpp, cy - y0 + s / mpp] for e, s in pts])
        cv2.fillPoly(m, [np.round(q).astype(np.int32)], 1)
        return m > 0

    def color(rgb):
        return np.abs(a - np.array(rgb)).max(2) <= 12
    m = np.zeros(a.shape[:2], bool)
    for p in c['polys']:
        m |= poly(p) & color(WATER)
    for h in c['holes']:
        m &= ~poly(h)
    for p, col in c['extra']:
        m |= poly(p) & color(col)
    m = cv2.morphologyEx(m.astype(np.uint8), cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, connectivity=8)
    for i in range(1, n):
        if st[i, cv2.CC_STAT_AREA] * mpp ** 2 < 250:
            m[lab == i] = 0
    return m, (x0, y0), mpp


def centre(m, mpp):
    """中心線。縁のでこぼこから出る短いひげを減らすため、先に面を滑らかにする。"""
    s = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 2.5) > 0.45
    k = skeletonize(s | (m > 0) & (cv2.distanceTransform(m, cv2.DIST_L2, 3) <= 2)).astype(np.uint8)
    for _ in range(6):   # 端を 6 画素けずって、また伸ばす代わりに、分かれ目から出る短い枝だけ消す
        nb = cv2.filter2D(k, -1, np.ones((3, 3)), borderType=cv2.BORDER_CONSTANT) - k
        junction = cv2.dilate(((k > 0) & (nb >= 3)).astype(np.uint8), np.ones((3, 3), np.uint8))
        segs = k & ~junction
        n, lab, st, _ = cv2.connectedComponentsWithStats(segs, connectivity=8)
        ends = (k > 0) & (nb == 1)
        gone = 0
        for i in range(1, n):
            q = lab == i
            if st[i, cv2.CC_STAT_AREA] * mpp < 25 and (ends & q).any() and (cv2.dilate(q.astype(np.uint8), np.ones((3, 3), np.uint8)) & junction).any():
                k[q] = 0
                gone += 1
        k = skeletonize(k > 0).astype(np.uint8)
        if not gone:
            break
    # 画素ごとの長さ: 隣との距離の半分ずつ
    f = k.astype(np.float32)
    ker = np.array([[1.414, 1, 1.414], [1, 0, 1], [1.414, 1, 1.414]], np.float32) / 2
    orth = cv2.filter2D(f, -1, np.array([[0, 1, 0], [1, 0, 1], [0, 1, 0]], np.float32) / 2, borderType=cv2.BORDER_CONSTANT)
    full = cv2.filter2D(f, -1, ker, borderType=cv2.BORDER_CONSTANT)
    w = np.where(orth >= 1, orth, np.minimum(full, 1.414))
    return k > 0, np.where(k > 0, w * mpp, 0)


def shift(a, dx, dy):
    return cv2.warpAffine(a, np.float32([[1, 0, dx], [0, 1, dy]]), (a.shape[1], a.shape[0]), flags=cv2.INTER_NEAREST)


def near(a, r):
    k = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1, 2 * r + 1))
    return cv2.dilate(a, k)


def label(cur, mpp, tol):
    r = max(1, round(tol / mpp))
    k = np.full(cur['water'].shape, 7, np.uint8)
    for i, n in ((6, 'park'), (5, 'office'), (4, 'school'), (3, 'road'), (2, 'rail')):
        k[cur[n] > 0] = i
    k[near(cur['thin'], r) > 0] = 1
    k[near(cur['water'], r) > 0] = 0
    return k


def main():
    (CACHE / 'masks').mkdir(exist_ok=True)
    rows = []
    for name, c in C.items():
        m, (x0, y0), mpp = moat_mask(c)
        cur = layers(name, c, x0, y0, m.shape, mpp)
        lim = int(40 / mpp)
        base = (m & cur['water']).sum()
        best = max(((shift(m, dx, dy) & cur['water']).sum() - 0.02 * m.sum() * math.hypot(dx, dy) * mpp / 40, dx, dy)
                   for dx in range(-lim, lim + 1, 2) for dy in range(-lim, lim + 1, 2))
        share = (shift(m, best[1], best[2]) & cur['water']).sum() / m.sum()
        dx, dy = (best[1], best[2]) if share > 0.15 else (0, 0)
        m = shift(m, dx, dy)
        k, w = centre(m, mpp)
        lab = label(cur, mpp, 12)
        L = [float(w[lab == i].sum()) for i in range(8)]
        alab = label(cur, mpp, 0.1)
        A = [int((m[alab == i] > 0).sum()) for i in range(8)]
        # 地図のずれで隣にはみ出た分も拾う、ゆるい数え方 (水の面から 25 m 以内)
        loose = float(w[near(cur['water'], round(25 / mpp)) > 0].sum() / w.sum())
        # 地上の線路から 25 m 以内を通る堀の長さ (道路の上の路面電車も入る)
        by_rail = float(w[near(cur['track'], round(25 / mpp)) > 0].sum())
        kept = []
        s = round(10 / mpp)
        for a in range(8):
            q = shift(w.astype(np.float32), round(s * math.cos(a * math.pi / 4)), round(s * math.sin(a * math.pi / 4)))
            kept.append(float(q[lab == 0].sum() / max(q.sum(), 1)))
        T = sum(L)
        rows.append([name, c['city'], int(c['cap']), round(T), *[round(x) for x in L],
                     round(100 * L[0] / T, 1), round(100 * min(kept), 1), round(100 * max(max(kept), loose), 1), round(by_rail),
                     round(m.sum() * mpp ** 2 / 1e4, 2), *[round(100 * x / sum(A), 1) for x in A],
                     round(math.hypot(dx, dy) * mpp), round(dx * mpp), round(dy * mpp)])
        np.savez_compressed(CACHE / 'masks' / f'{name}.npz', m=m, k=k, w=w, lab=lab, x0=x0, y0=y0, mpp=mpp)
        print(rows[-1], round(100 * base / m.sum()), round(100 * share), flush=True)
    rows.sort(key=lambda r: -r[12])
    head = ['城', '市', '県庁所在地', '堀の長さm', *[f'{k}m' for k in KINDS], '残る%', '残る%の下', '残る%の上', '線路から25m以内m', '面積ha',
            *[f'面積%{k}' for k in KINDS], '合わせたずれm', '東へm', '南へm']
    with open(HERE.parent / 'research/moats.csv', 'w', newline='') as f:
        csv.writer(f).writerows([head, *rows])
    r = [x for x in rows if x[0] not in EXTRA_ONLY]
    T = sum(x[3] for x in r)
    print(len(r), '城', T, 'm', {k: (round(sum(x[4 + i] for x in r)), round(100 * sum(x[4 + i] for x in r) / T, 1)) for i, k in enumerate(KINDS)})


if __name__ == '__main__':
    main()
