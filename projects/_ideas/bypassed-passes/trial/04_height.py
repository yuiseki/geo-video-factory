"""候補の旧道と新しい道の標高の断面、カーブの数、トンネルの完成の年度を付ける。手順は rules.py の冒頭。
標高: 国土地理院の標高タイル DEM10B (ズーム 14)。--fine を付けると DEM5A (ズーム 15) を先に使う。
トンネルと橋の中は、両端の高さを直線で結ぶ。最高地点は前後 40 m の中央値。
カーブの数: 道を 20 m おきに区切り、同じ向きに 45 度以上曲がる所を 1 つと数える。
出力: passes.pkl、画面へ集計"""
import math
import pickle
import re
import sys
import time
import unicodedata
import urllib.error
import urllib.request
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image

sys.path.insert(0, str(Path(__file__).parent))
import rules as U

REPO = Path(__file__).resolve().parents[4]
C = REPO / 'tmp/.cache/bypassed-passes'
GSI = REPO / 'tmp/.cache/gsi'
mem = {}


def tile(layer, z, x, y):
    k = (layer, x, y)
    if k in mem:
        return mem[k]
    p = GSI / layer / str(z) / str(x) / f'{y}.png'
    if not p.exists():
        data = None
        for a in range(5):
            try:
                q = urllib.request.Request(f'https://cyberjapandata.gsi.go.jp/xyz/{layer}/{z}/{x}/{y}.png', headers={'User-Agent': 'geo-video-factory/1.0'})
                data = urllib.request.urlopen(q, timeout=60).read()
                break
            except urllib.error.HTTPError as e:
                if e.code == 404:
                    data = b''
                    break
                time.sleep(2 * a + 2)
            except OSError:
                time.sleep(2 * a + 2)
        if data is None:
            raise RuntimeError((layer, z, x, y))
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
        time.sleep(0.03)
    g = None
    if p.stat().st_size:
        a = np.asarray(Image.open(p).convert('RGB')).astype('int32')
        v = a[..., 0] * 65536 + a[..., 1] * 256 + a[..., 2]
        g = np.where(v == 2 ** 23, np.nan, np.where(v < 2 ** 23, v, v - 2 ** 24) * 0.01).astype('float32')
    if len(mem) > 3000:
        mem.clear()
    mem[k] = g
    return g


def height(lon, lat, fine):
    for layer, z in ((('dem5a_png', 15),) if fine else ()) + (('dem_png', 14),):
        n = 2 ** z * 256
        px = (lon / 360 + 0.5) * n
        py = (0.5 - math.log(math.tan(math.pi / 4 + math.radians(lat) / 2)) / (2 * math.pi)) * n
        g = tile(layer, z, int(px // 256), int(py // 256))
        if g is not None and not np.isnan(g[int(py % 256), int(px % 256)]):
            return float(g[int(py % 256), int(px % 256)])
    return np.nan


def profile(xy, gap, fine=False, step=20):
    """xy: 線の頂点、gap: 区間ごとにトンネルか橋か。返り値: 距離、標高、トンネルや橋か、経度、緯度"""
    a = np.array(xy)
    seg = np.hypot(np.diff(a[:, 0]) * 111320 * np.cos(np.radians(a[0, 1])), np.diff(a[:, 1]) * 110950) + 1e-6
    s = np.r_[0, np.cumsum(seg)]
    d = np.linspace(0, s[-1], max(3, int(s[-1] / step) + 1))
    x, y = np.interp(d, s, a[:, 0]), np.interp(d, s, a[:, 1])
    k = np.array(gap)[np.clip(np.searchsorted(s, d, side='right') - 1, 0, len(seg) - 1)]
    h = np.array([height(u, v, fine) for u, v in zip(x, y)])
    edge = np.convolve(k, [1, 1, 1], 'same') > 0        # 口から 20 m は斜面を読むことがあるので使わない
    use = ~edge & ~np.isnan(h)
    if use.sum() < 2:       # 全部がトンネルなら、両端の口の高さだけを使う
        use = np.zeros(len(d), bool)
        use[[0, -1]] = True
        use &= ~np.isnan(h)
    if use.sum() < 2:
        return d, np.full(len(d), np.nan), k, x, y
    h = np.interp(d, d[use], h[use])
    h = np.median(np.lib.stride_tricks.sliding_window_view(np.pad(h, 2, mode='edge'), 5), axis=1)
    return d, h, k, x, y


def curves(d, x, y):
    ux, uy = np.diff(x) * math.cos(math.radians(y[0])), np.diff(y)
    t = np.degrees(np.diff(np.unwrap(np.arctan2(uy, ux))))
    n = big = 0
    acc = 0
    for v in np.r_[t, 0]:
        if abs(v) > 4 and (acc == 0 or v * acc > 0):
            acc += v
        else:
            n += abs(acc) >= 45
            big += abs(acc) >= 120
            acc = v if abs(v) > 4 else 0
    return int(n), int(big)


def key(s):
    s = unicodedata.normalize('NFKC', str(s or ''))
    return re.sub(r'トンネル|隧道|ずい道|ずいどう|[\s()【】「」・]|(上り|下り)線?', '', s)


BOX = {}


def near_pref(name, q):
    """峠の点が、その県の範囲 (約 10 km 広げる) に入るか"""
    if not BOX:
        if not (C / 'pref.pkl').exists():       # 都道府県の範囲。PREF_PARQUET に jp-admin-2026-09 の prefectures.parquet の場所を渡す
            import os
            import geopandas as gpd
            g = gpd.read_parquet(os.environ['PREF_PARQUET'])
            pickle.dump(dict(zip(g.pref, g.geometry.simplify(0.002))), open(C / 'pref.pkl', 'wb'))
        for n, g in pickle.load(open(C / 'pref.pkl', 'rb')).items():
            BOX[n] = g
    import shapely
    return name in BOX and shapely.dwithin(BOX[name], shapely.Point(q[0], q[1]), 0.05)


def main():
    fine = '--fine' in sys.argv
    NW = pickle.load(open(C / 'nat_ways.pkl', 'rb'))
    T = pd.read_csv(REPO / 'tmp/.cache/longest-road-tunnels/tunnels.csv')
    T['no'] = [[int(v) for v in re.findall(r'国道\s*(\d+)', unicodedata.normalize('NFKC', str(s)))] for s in T.road]
    T = T[T.no.str.len() > 0].explode('no')
    T['k'] = T.name.map(key)
    by = {n: g for n, g in T.groupby('no')}
    cand = [r for f in sorted(C.glob('cand_*.pkl')) for r in pickle.load(open(f, 'rb')) if 'L' in r]
    allr = {}
    out = []
    for i, r in enumerate(cand):
        ob = [bool(t) or 'bridge' in NW.get(w, ((), {}))[1] for t, w in zip(r['old_tun'], r['old_w'])]
        ob = [a or w in OTUN for a, w in zip(ob, r['old_w'])]
        nb = [NW.get(w, ((), {}))[1].get('tunnel') is not None or 'bridge' in NW.get(w, ((), {}))[1] for w in r['new_w']]
        o, n = profile(r['old'], ob, fine), profile(r['new'], nb, fine)
        if np.isnan(o[1]).all() or np.isnan(n[1]).all():
            continue
        top = int(np.argmax(o[1]))
        q = r['pts'][0]
        r['top'] = float(o[1][top])
        r['top_km'] = min(float(np.hypot((o[3][top] - p[0]) * 111.32 * math.cos(math.radians(p[1])), (o[4][top] - p[1]) * 110.95)) for p in r['pts'])
        # 峠の点にいちばん近い所の、旧道の高さ
        dd = np.hypot((o[3] - q[0]) * 91, (o[4] - q[1]) * 111)
        r['h_at'] = float(o[1][int(np.argmin(dd))])
        r['newtop'] = float(n[1].max())
        r['drop'] = r['top'] - r['newtop']
        r['curves'], r['hairpins'] = curves(o[0], o[3], o[4])
        r['ncurves'], r['nhairpins'] = curves(n[0], n[3], n[4])
        r['up_old'], r['up_new'] = (float(np.clip(np.diff(np.interp(np.arange(0, p[0][-1], 100), p[0], p[1])), 0, None).sum()) for p in (o, n))
        r['po'], r['pn'] = (o[0], o[1], o[2]), (n[0], n[1], n[2])
        # 峠の点にいちばん近い、いちばん長いトンネル
        tb = {}
        for w, L in r['tun']:
            tb[w] = L
        best = max(tb, key=tb.get)
        seg = np.array([w in tb for w in r['new_w']])
        if len(set(round(v) for v in tb.values())) > 1:     # 何本もあるときは、峠に近い物
            mid = np.array([[(a[0] + b[0]) / 2, (a[1] + b[1]) / 2] for a, b in zip(r['new'], r['new'][1:])])
            dm = np.hypot((mid[:, 0] - q[0]) * 91, (mid[:, 1] - q[1]) * 111)
            dm[~seg] = 1e9
            best = r['new_w'][int(np.argmin(dm))]
        # 峠の点から、新しい道のトンネルの線までの近さ
        ax = np.array([((a[0] - q[0]) * 111.32 * math.cos(math.radians(q[1])), (a[1] - q[1]) * 110.95) for a in r['new']])
        v = ax[1:] - ax[:-1]
        f = np.clip(-(ax[:-1] * v).sum(1) / ((v ** 2).sum(1) + 1e-12), 0, 1)
        dt = np.hypot(*(ax[:-1] + f[:, None] * v).T)
        r['tun_km'] = float(dt[seg].min())
        refs, tg = NW[best]
        nm = tg.get('tunnel:name') or (tg.get('name', '') if re.search('トンネル|隧道', tg.get('name', '')) else '')
        r.update(refs=refs, tname=nm, tlen=tb[best])
        hit = None
        for n0 in refs:
            g = by.get(n0)
            if g is None:
                continue
            dl = (g.length - tb[best]).abs()
            g = g[g.pref.map(lambda v: near_pref(v, q))]
            dl = (g.length - tb[best]).abs()
            near = g[dl <= max(20, 0.05 * tb[best])]
            if nm:
                e = g[(g.k == key(nm)) & (dl <= max(60, 0.25 * tb[best]))]
                near = e if len(e) else near[[key(nm)[:2] in k for k in near.k]] if len(key(nm)) >= 2 else near[:0]
            elif near.name.map(key).nunique() > 1:
                near = near[dl[near.index] <= max(5, 0.01 * tb[best])]
                near = near if near.name.map(key).nunique() == 1 else near[:0]
            if len(near):
                hit = near.loc[(near.length - tb[best]).abs().idxmin()] if near.index.is_unique else near.iloc[0]
                r['tyear'], r['tpref'], r['tcity'], r['tname'], r['no'] = (None if pd.isna(hit.year) else int(hit.year)), hit.pref, hit.city, hit['name'], n0
                break
        if hit is None:
            r['tyear'], r['no'] = None, refs[0]
        # 旧道がいまも国道なら、同じ番号かを見る
        r['same_no'] = any(set(NW[w][0]) & set(refs) for w in r['old_w'] if w in NW)
        r['cls_old'] = Counter()
        for l, a, b in zip(r['old_l'], r['old'], r['old'][1:]):
            r['cls_old'][l] += math.hypot((a[0] - b[0]) * 91000, (a[1] - b[1]) * 111000)
        out.append(r)
        if i % 200 == 0:
            print(i, len(cand), flush=True)
    pickle.dump(out, open(C / 'passes.pkl', 'wb'))
    print('標高を付けた候補', len(out), '== done ==')


import csv
OTUN = {int(r['way']): 1 for r in csv.DictReader(open(REPO / 'tmp/.cache/longest-road-tunnels/osm_tunnels.csv'))}
if __name__ == '__main__':
    main()
