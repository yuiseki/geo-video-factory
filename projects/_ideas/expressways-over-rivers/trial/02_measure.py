"""都市高速の線を 10 m おきに、地下、海の上、川の上、横切る橋、川の横、昔の水面の跡 (候補)、陸に分ける。

再現の手順は 01_osm.py の冒頭。数え方は research/findings.md の 1 で、計算の前に決めた。
出力: tmp/.cache/expressways-over-rivers/points.parquet、research/by-city.csv、research/by-route.csv、
research/runs.csv (続く区間の一覧)、research/sensitivity.csv (数え方を変えたとき)
"""
import json
import math
import re
import sys
import time
import urllib.request
from io import BytesIO
from pathlib import Path

import numpy as np
import pandas as pd
import pyproj
import rasterio.features
import shapely
from PIL import Image
from shapely.geometry import box, shape
from shapely.ops import polygonize, unary_union

HERE = Path(__file__).resolve().parent
CACHE = HERE.parents[3] / 'tmp/.cache/expressways-over-rivers'
OLD = HERE.parents[3] / 'tmp/.cache/castle-moats-today/gsi/swale/16'
RES = HERE.parent / 'research'
EPSG = {'東京圏': 6677, '大阪・神戸': 6674, '名古屋': 6675, '広島': 6671, '福岡': 6670, '北九州': 6670}
ONEWAY = ['阪神高速1号環状線', '名古屋高速都心環状線']
STEP, W = 10, 20037508.342789244
RIVER = {'river', 'canal', 'moat', 'stream', 'ditch', 'lock', 'riverbank', 'stream_pool', 'drain', 'rapids', 'fish_pass'}


def geoms(s):
    return shapely.from_wkb([bytes(b) for b in s])


def proj(city, inv=False):
    a, b = (EPSG[city], 3857) if inv else (3857, EPSG[city])
    t = pyproj.Transformer.from_crs(a, b, always_xy=True)
    return lambda g: shapely.transform(g, lambda c: np.stack(t.transform(c[:, 0], c[:, 1]), 1))


def route(n):
    n = n.replace('７', '7').replace('首都高速道路', '首都高速').replace('・東京港連絡橋', '')
    n = re.split(r'[;(]', n)[0]
    n = {'名古屋高速1号線': '名古屋高速1号楠線', '名古屋高速3号線': '名古屋高速3号大高線', '名古屋高速3号線大高線': '名古屋高速3号大高線',
         '名古屋高速環状線': '名古屋高速都心環状線', '福岡都市高速環状線内回り': '福岡都市高速環状線',
         '福岡都市高速環状線外回り': '福岡都市高速環状線', '福岡都市高速1号線': '福岡都市高速1号香椎線',
         '阪神高速7号北神戸線北延伸線': '阪神高速7号北神戸線'}.get(n, n)
    return re.sub(r'(広島高速\d号)線?$', r'\1線', n)


def sea_of(coast, bb):
    lines = [g for g in coast.intersection(bb).geoms] if coast.length else []
    lines = [q for g in lines for q in shapely.get_parts(g) if q.geom_type == 'LineString']
    if not lines:
        return shapely.Polygon()
    polys = list(polygonize(unary_union(lines + [bb.exterior])))
    tree, vote = shapely.STRtree(polys), np.zeros(len(polys))
    for ln in lines:                       # 海岸線は、進む向きの右が海
        c = np.asarray(ln.coords)
        for a, b in zip(c[:-1:3], c[1::3]):
            d = b - a
            n = np.hypot(*d)
            if n < 1:
                continue
            m, r = (a + b) / 2, np.array([d[1], -d[0]]) / n
            for s in (1, -1):
                for i in tree.query(shapely.Point(m + r * s * .5), 'within'):
                    vote[i] += s * n
    return unary_union([p for p, v in zip(polys, vote) if v > 0])


class Bank:
    """水面の岸の線。点ごとに、水面の中か、岸までの距離、近くの岸の向きを返す。"""
    def __init__(self, water):
        self.water = [p for p in shapely.get_parts(water) if p.area > 1]
        self.tree = shapely.STRtree(self.water)
        seg = []
        for p in self.water:
            for r in [p.exterior, *p.interiors]:
                c = np.asarray(shapely.segmentize(r.simplify(1), 15).coords)
                seg.append(np.stack([c[:-1], c[1:]], 1))
        self.seg = np.concatenate(seg) if seg else np.zeros((0, 2, 2))
        self.st = shapely.STRtree(shapely.linestrings(self.seg))
        d = self.seg[:, 1] - self.seg[:, 0]
        self.len, self.ang = np.hypot(d[:, 0], d[:, 1]), np.arctan2(d[:, 1], d[:, 0])

    def look(self, pts, ang, far=400):
        n = len(pts)
        inside = np.zeros(n, bool)
        inside[self.tree.query(pts, 'within')[0]] = True
        dist, diff = np.full(n, 9999.), np.full(n, 90.)
        if len(self.seg):
            (i, _), d = self.st.query_nearest(pts, max_distance=far, return_distance=True, all_matches=False)
            dist[i] = d
        for k in np.where((inside & (dist < far)) | (dist <= 55))[0]:
            s = self.st.query(pts[k], 'dwithin', dist[k] + 20)
            v = (self.len[s] * np.exp(2j * self.ang[s])).sum()   # 向きは 180 度で同じなので 2 倍角で平均する
            a = abs((np.degrees(np.angle(v) / 2 - ang[k]) + 90) % 180 - 90)
            diff[k] = a
        return inside, dist, diff


def runs(m):
    d = np.diff(np.r_[0, m.astype(int), 0])
    return list(zip(np.where(d == 1)[0], np.where(d == -1)[0]))


def fill(m, stop, gap=5):
    m = m.copy()
    r = runs(m)
    for (a, b), (c, d) in zip(r[:-1], r[1:]):
        if c - b <= gap and not stop[b:c].any():
            m[b:c] = True
    return m


def keep(m, n):
    o = np.zeros(len(m), bool)
    for a, b in runs(m):
        if b - a >= n:
            o[a:b] = True
    return o


def classify(p, ang=30, side=30, minrun=100, edge=0):
    """線ごと (line) に並んだ点の表に、区分を付ける。"""
    out = np.empty(len(p), object)
    for _, ix in p.groupby('line', sort=False).indices.items():
        q = p.iloc[ix]
        t, sea = q.tunnel.values, q.sea.values & ~q.tunnel.values
        par, wet = q['diff'].values <= ang, (q.river.values | (q.dist.values <= edge)) & ~sea & ~t
        stop = t | sea
        over = keep(fill(wet & par, stop), minrun // STEP)
        near = keep(fill(over | (wet | (q.dist.values <= side)) & par & ~stop, stop), minrun // STEP)
        old = keep(fill((q.oin.values | (q.odist.values <= 15)) & (q.odiff.values <= ang) & ~sea, sea), 20)
        r = np.full(len(q), '陸', object)
        r[old] = '昔の水面の跡 (候補)'
        r[near] = '川の横'
        r[wet & ~near] = '横切る橋'
        r[over] = '川の上'
        r[sea] = '海の上'
        r[t & ~old] = '地下'
        r[t & old] = '昔の水面の跡の地下 (候補)'
        out[ix] = r
    return out


def swale(city, pts):
    """国土地理院「明治期の低湿地」の水の面。道路のまわりの札だけ取る。幅 200 m を超える海や大きな水面は除く。"""
    n = 2 ** 16
    m = proj(city, True)(shapely.points(pts))
    c = shapely.get_coordinates(m)
    u, v = (c[:, 0] + W) / 2 / W * n, (W - c[:, 1]) / 2 / W * n
    need = set()
    for d in (-.3, .3):
        for e in (-.3, .3):
            need |= set(zip(np.floor(u + d).astype(int), np.floor(v + e).astype(int)))
    arr, x0, y0 = {}, min(x for x, _ in need), min(y for _, y in need)
    for x, y in sorted(need):
        f = CACHE / f'swale/{x}/{y}.png'
        g = OLD / f'{x}/{y}.png'
        if not f.exists():
            f.parent.mkdir(parents=True, exist_ok=True)
            if g.exists():
                f.write_bytes(g.read_bytes())
            else:
                try:
                    b = urllib.request.urlopen(f'https://cyberjapandata.gsi.go.jp/xyz/swale/16/{x}/{y}.png', timeout=30).read()
                except urllib.error.HTTPError as e:
                    if e.code != 404:
                        raise
                    b = b''
                f.write_bytes(b)
                time.sleep(.06)
        b = f.read_bytes()
        if b:
            a = np.asarray(Image.open(BytesIO(b)).convert('RGB')).astype(int)
            arr[x, y] = (np.abs(a - (147, 200, 254)).max(2) <= 12)
    print(city, '明治の札', len(need), '絵のある札', len(arr), flush=True)
    res, P = 2 * W / n / 256, []
    for (x, y), a in arr.items():
        if a.any():
            tr = rasterio.transform.from_origin(x * 2 * W / n - W, W - y * 2 * W / n, res, res)
            P += [shape(g) for g, _ in rasterio.features.shapes(a.astype(np.uint8), a, transform=tr)]
    if not P:
        return shapely.Polygon()
    U = proj(city)(unary_union(P)).buffer(1.5).buffer(-1.5).simplify(1.5)
    return U.difference(U.buffer(-100).buffer(130))


def main():
    road, water, stream = (pd.read_parquet(CACHE / f'{t}.parquet') for t in ('road', 'water', 'stream'))
    bb = pd.read_csv(CACHE / 'bbox.csv').set_index('city')
    coast = shapely.from_geojson((CACHE / 'coast.geojsonseq').read_text().splitlines())
    P = []
    for city in EPSG:
        f, b = proj(city), bb.loc[city]
        t = pyproj.Transformer.from_crs(4326, EPSG[city], always_xy=True)
        cb = f(box(b.x0, b.y0, b.x1, b.y1)).envelope
        cc = coast[shapely.intersects(coast, shapely.transform(cb.buffer(3000), lambda c: np.stack(
            t.transform(c[:, 0], c[:, 1], direction='INVERSE'), 1)))]
        cc = shapely.transform(cc, lambda c: np.stack(t.transform(c[:, 0], c[:, 1]), 1))
        sea = sea_of(shapely.multilinestrings([shapely.linestrings(shapely.get_coordinates(g)) for g in cc])
                     if len(cc) else shapely.LineString(), cb)
        w, s = water[water.city == city], stream[stream.city == city]
        wg, sg = shapely.make_valid(f(geoms(w.way))), f(geoms(s.way))
        rl = s.waterway.isin(['river', 'canal']).values
        under = s.tunnel.notna().values & (s.tunnel != 'no').values
        kind = w.water.fillna(w.waterway).fillna('').values
        tr = shapely.STRtree(sg[rl & ~under])
        hit = np.zeros(len(w), bool)
        hit[tr.query(wg, 'intersects')[0]] = True
        dock = np.isin(kind, ['dock', 'harbour'])
        ok = np.isin(kind, list(RIVER)) | (np.isin(kind, ['', 'yes']) & hit)
        sea = unary_union([sea, *wg[dock]])
        river = unary_union([*wg[ok], *shapely.buffer(sg[rl & ~under], 2.5)])
        rd = road[road.city == city].copy()
        rd['route'], rd['g'] = rd.name.map(route), f(geoms(rd.way))
        q = []
        for (rt, two), d in rd.groupby(['route', rd.oneway == 'no']):
            m = shapely.line_merge(shapely.multilinestrings(d.g.values), directed=True)
            for k, ln in enumerate(shapely.get_parts(m)):
                n = max(1, round(ln.length / STEP))
                at = (np.arange(n) + .5) * ln.length / n
                p = shapely.line_interpolate_point(ln, at)
                a = shapely.get_coordinates(shapely.line_interpolate_point(ln, np.clip(at + 15, 0, ln.length))) \
                    - shapely.get_coordinates(shapely.line_interpolate_point(ln, np.clip(at - 15, 0, ln.length)))
                xy = shapely.get_coordinates(p)
                q.append(pd.DataFrame(dict(city=city, route=rt, line=f'{rt}/{int(two)}/{k}', at=at, x=xy[:, 0], y=xy[:, 1],
                                           ang=np.arctan2(a[:, 1], a[:, 0]), w=ln.length / n * (1 if two else .5))))
        q = pd.concat(q, ignore_index=True)
        pts = shapely.points(q.x, q.y)
        tun = rd[rd.tunnel.notna() & (rd.tunnel != 'no')]
        q['tunnel'] = False
        q.loc[np.unique(shapely.STRtree(tun.g.values).query(pts, 'dwithin', .5)[0]), 'tunnel'] = True
        q['sea'] = False
        sp = [x for x in shapely.get_parts(sea) if x.geom_type == 'Polygon']
        q.loc[np.unique(shapely.STRtree(sp).query(pts, 'within')[0]), 'sea'] = True
        q['river'], q['dist'], q['diff'] = Bank(river).look(pts, q.ang.values)
        q['oin'], q['odist'], q['odiff'] = Bank(swale(city, np.stack([q.x, q.y], 1))).look(pts, q.ang.values, 60)
        # 近い川の名前 (400 m 以内の線)
        nm = s.name.notna().values & rl & ~under
        i, j = shapely.STRtree(sg[nm]).query_nearest(pts, max_distance=400, all_matches=False)
        q['rname'] = ''
        q.loc[i, 'rname'] = s.name.values[nm][j]
        P.append(q)
        print(city, len(q), round(q.w.sum() / 1000, 1), 'km', flush=True)
        # 川の多さ: 高速から 500 m 以内の、面で描かれた川と運河の線の長さ
        zone = shapely.buffer(shapely.multilinestrings(rd.g.values).simplify(10), 500)
        wide = unary_union([*wg[ok]])
        shapely.prepare(wide)
        L = shapely.intersection(shapely.intersection(sg[rl & ~under], zone), wide)
        print('  500 m 以内の川', round(shapely.length(L).sum() / 1000, 1), 'km、面積', round(zone.area / 1e6, 1), 'km2、密度',
              round(shapely.length(L).sum() / 1000 / (zone.area / 1e6), 3), flush=True)
    P = pd.concat(P, ignore_index=True)
    P['line'] = P.city + P.line
    P.loc[P.route.isin(ONEWAY), 'w'] *= 2   # 一方通行の輪。上りと下りに分かれていないので 2 で割らない
    P['kind'] = classify(P)
    P['kind5'] = classify(P, edge=5)
    P.to_parquet(CACHE / 'points.parquet')
    report(P)


def report(P):
    for key, fn in ((['city'], 'by-city.csv'), (['city', 'route'], 'by-route.csv')):
        t = P.pivot_table(index=key, columns='kind', values='w', aggfunc='sum', fill_value=0, sort=False) / 1000
        t.insert(0, '全長', t.sum(axis=1))
        t['川の上 (床がかかる所も)'] = P[P.kind5 == '川の上'].groupby(key).w.sum() / 1000
        t = t.fillna(0)
        t['川の上の割合%'] = t['川の上'] / t['全長'] * 100
        t['床がかかる所も%'] = t['川の上 (床がかかる所も)'] / t['全長'] * 100
        t.round(2).to_csv(RES / fn)
        print(t.round(1).to_string())
    R = []
    for (c, rt, ln), q in P.groupby(['city', 'route', 'line'], sort=False):
        for kd in ('川の上', '川の上 (床がかかる所も)', '川の横', '昔の水面の跡 (候補)', '昔の水面の跡の地下 (候補)'):
            for a, b in runs((q.kind == kd).values if '床' not in kd else (q.kind5 == '川の上').values):
                s = q.iloc[a:b]
                m = pyproj.Transformer.from_crs(EPSG[c], 4326, always_xy=True)
                (lo0, la0), (lo1, la1) = m.transform(s.x.iloc[0], s.y.iloc[0]), m.transform(s.x.iloc[-1], s.y.iloc[-1])
                R.append(dict(city=c, route=rt, kind=kd, river=s.rname.mode().iloc[0], m=round(len(s) * STEP),
                              lat0=round(la0, 5), lon0=round(lo0, 5), lat1=round(la1, 5), lon1=round(lo1, 5)))
    pd.DataFrame(R).sort_values(['kind', 'm'], ascending=[True, False]).to_csv(RES / 'runs.csv', index=False)
    S = []
    for a, s, m, e in ((30, 30, 100, 0), (30, 30, 100, 3), (30, 30, 100, 5), (30, 30, 100, 8), (20, 30, 100, 0), (45, 30, 100, 0),
                       (30, 20, 100, 0), (30, 50, 100, 0), (30, 30, 50, 0), (30, 30, 200, 0)):
        P['k'] = classify(P, a, s, m, e)
        for c, q in P.groupby('city', sort=False):
            o, n = (q.w[q.k == k].sum() / 1000 for k in ('川の上', '川の横'))
            S.append(dict(角度=a, 横の幅=s, 続く長さ=m, 縁=e, city=c, 川の上=round(o, 1), 割合=round(o / q.w.sum() * 1e5, 1), 川の横=round(n, 1)))
    S = pd.DataFrame(S)
    S.to_csv(RES / 'sensitivity.csv', index=False)
    print(S.pivot_table(index=['角度', '横の幅', '続く長さ', '縁'], columns='city', values='割合', sort=False).to_string())


if __name__ == '__main__':
    report(pd.read_parquet(CACHE / 'points.parquet')) if 'report' in sys.argv else main()
