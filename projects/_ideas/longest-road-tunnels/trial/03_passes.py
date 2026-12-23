"""トンネルの前の道 (峠道) と後の道を、同じ 2 点の間で測り、標高の断面を作る (手順は 01_tunnels.py の冒頭)。

- 道: OpenStreetMap の日本の抽出 (2026-08-31) から、対象の範囲だけを osmium extract で切り出した ext/<id>.osm.pbf。
- 道のり: 2 点の間を、時間が短い道で結ぶ。前の道は、トンネルの線を外すか、峠の点を通らせる。
- 標高: 国土地理院の標高タイル DEM5A (z15、無い所は DEM10B の z14) を、10 m おきに読む。
  トンネルの中は、両側の道の高さを直線で結ぶ。橋も同じ。実際のトンネルは中央が高いことがあるので、中の高さは目安。
- 最高地点は、崖ぎわの読み違いを減らすため、前後 50 m の中央値で取る。
出力: tmp/.cache/longest-road-tunnels/passes.json、画面への表
"""
import heapq
import importlib.util
import json
import re
import time
import urllib.error
import urllib.request
from collections import defaultdict
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
C = REPO / 'tmp/.cache/longest-road-tunnels'
GSI = REPO / 'tmp/.cache/gsi'
sp = importlib.util.spec_from_file_location('osmmod', HERE / '02_osm.py')
O = importlib.util.module_from_spec(sp)
sp.loader.exec_module(O)
mem = {}


def tile(layer, z, x, y):
    k = (layer, x, y)
    if k in mem:
        return mem[k]
    p = GSI / layer / str(z) / str(x) / f'{y}.png'
    if not p.exists():
        data = None
        for a in range(4):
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
            raise RuntimeError(f'取得できない {layer}/{z}/{x}/{y}')
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
        time.sleep(0.05)
    g = None
    if p.stat().st_size:
        a = np.asarray(Image.open(p).convert('RGB')).astype('int64')
        v = a[..., 0] * 65536 + a[..., 1] * 256 + a[..., 2]
        g = np.where(v == 2 ** 23, np.nan, np.where(v < 2 ** 23, v, v - 2 ** 24) * 0.01)
    mem[k] = g
    return g


def height(lon, lat):
    for layer, z in (('dem5a_png', 15), ('dem_png', 14)):
        n = 2 ** z * 256
        px = (lon / 360 + 0.5) * n
        py = (0.5 - np.log(np.tan(np.pi / 4 + np.radians(lat) / 2)) / (2 * np.pi)) * n
        g = tile(layer, z, int(px // 256), int(py // 256))
        if g is not None:
            v = g[int(py % 256), int(px % 256)]
            if not np.isnan(v):
                return float(v)
    return float('nan')


SPEED = dict(motorway=80, motorway_link=40, trunk=45, trunk_link=35, primary=40, primary_link=30, secondary=35, secondary_link=30, tertiary=30, tertiary_link=30,
             unclassified=22, residential=20, living_street=10, service=12, track=8, road=15)
FOOT = dict(path=3, footway=3, steps=2, bridleway=3)


def graph(cid, foot=False, ban=None, extra=()):
    nodes, ways = O.opl(C / 'ext' / f'{cid}.osm.pbf')
    adj = defaultdict(list)
    for w, t, ns in ways:
        h = t.get('highway')
        s = SPEED.get(h) or (FOOT.get(h) if foot else None)
        if not s:
            continue
        if ban and ban(w, t):
            continue
        ns = [n for n in ns if n in nodes]
        tun = t.get('tunnel') in ('yes', 'building_passage') or 'bridge' in t or t.get('covered') == 'yes'
        kind = 'T' if t.get('tunnel') else ('B' if 'bridge' in t else '')
        one = t.get('oneway') == 'yes' or (h == 'motorway' and t.get('oneway') != 'no')
        for a, b in zip(ns, ns[1:]):
            d = O.dist(nodes[a], nodes[b])
            adj[a].append((b, d, s, kind, w))
            if not one:
                adj[b].append((a, d, s, kind, w))
    for p, q in extra:      # 線が切れている所をつなぐ
        a, b = snap(nodes, adj, p), snap(nodes, adj, q)
        d = O.dist(nodes[a], nodes[b])
        adj[a].append((b, d, 8, 'T', 0))
        adj[b].append((a, d, 8, 'T', 0))
    return nodes, adj


def snap(nodes, adj, p):
    return min(adj, key=lambda n: O.dist(nodes[n], p) if abs(nodes[n][1] - p[1]) < 0.02 and abs(nodes[n][0] - p[0]) < 0.02 else 1e9)


def route(nodes, adj, pts):
    out = []
    ids = [snap(nodes, adj, p) for p in pts]
    for s, e in zip(ids, ids[1:]):
        D, P, h, done = {s: 0}, {}, [(0, s)], set()
        while h:
            d, u = heapq.heappop(h)
            if u in done:
                continue
            done.add(u)
            if u == e:
                break
            for v, L, sp_, k, w in adj[u]:
                nd = d + L / sp_
                if nd < D.get(v, 1e18):
                    D[v] = nd
                    P[v] = (u, L, sp_, k, w)
                    heapq.heappush(h, (nd, v))
        if e not in P:
            return None
        seg, u = [], e
        while u != s:
            q = P[u]
            seg.append((q[0], u, *q[1:]))
            u = q[0]
        out += seg[::-1]
    return out


def profile(nodes, r):
    """10 m おきの (距離, 標高, トンネルか)。トンネルと橋は両端を直線で結ぶ"""
    d0, D, X, Y, K = 0, [], [], [], []
    for a, b, L, s, k, w in r:
        n = max(1, int(L // 10))
        for i in range(n):
            f = i / n
            D.append(d0 + L * f)
            X.append(nodes[a][0] * (1 - f) + nodes[b][0] * f)
            Y.append(nodes[a][1] * (1 - f) + nodes[b][1] * f)
            K.append(k)
        d0 += L
    H = np.array([height(x, y) for x, y in zip(X, Y)])
    K = np.array(K)
    D = np.array(D)
    ok = (K == '') & ~np.isnan(H)
    # トンネルの口のすぐ外は、口の上の斜面を読むことがあるので、口から 30 m は使わない
    tn = K == 'T'
    near = np.zeros(len(D), bool)
    for i in np.flatnonzero(np.diff(tn.astype(int)) != 0):
        near |= np.abs(D - D[i]) < 30
    use = ok & ~near
    if use.sum() < 10:
        use = ok
    H2 = np.interp(D, D[use], H[use])
    pad = np.pad(H2, 5, mode='edge')
    H3 = np.median(np.lib.stride_tricks.sliding_window_view(pad, 11), axis=1)
    return D, H3, tn, X, Y


def way_ban(names='', cls=(), ids=()):
    rx = re.compile(names) if names else None

    def f(w, t):
        s = ' '.join(t.get(k, '') for k in ('name', 'tunnel:name', 'ref'))
        return w in ids or t.get('highway') in cls or bool(rx and t.get('tunnel') and rx.search(s))
    return f


MW = ('motorway', 'motorway_link')
PRIV = lambda w, t: t.get('access') in ('private', 'no') or t.get('motor_vehicle') in ('private', 'no')
KARI = (43251581, 1259309449)
# id: (範囲, 2 点, [(名前, 開通年, 通らせる点, 外す道, 歩く道も使うか, つなぐ所)])
CASES = dict(
    kuriko=('栗子峠 (福島市と米沢市)', 'kuriko', [(140.3560, 37.8330), (140.1700, 37.8960)], [
        ('明治と昭和の栗子隧道の道', 1881, [(140.2952, 37.8469), (140.2709, 37.8610), (140.2633, 37.8661)], way_ban(cls=MW), True, [((140.26625, 37.86406), (140.26660, 37.86381))]),
        ('国道13号 東栗子・西栗子トンネル', 1966, [(140.2700, 37.8262)], way_ban(cls=MW), False, []),
        ('東北中央自動車道 栗子トンネル', 2017, [(140.2293, 37.8682)], None, False, [])]),
    kanetsu=('上越国境 (月夜野ICと湯沢IC)', 'kanetsu', [(138.9930, 36.6900), (138.8080, 36.9400)], [
        ('国道17号 三国峠', 1959, [(138.8155, 36.7692)], way_ban(cls=MW), False, []),
        ('関越トンネル', 1985, [(138.8760, 36.8644)], None, False, [])]),
    ena=('木曽山脈 (園原ICと中津川IC)', 'ena', [(137.7200, 35.4560), (137.5350, 35.4880)], [
        ('神坂峠の道 (古代の東山道の峠)', None, [(137.6310, 35.4715)], way_ban(names='恵那山', cls=MW), True, []),
        ('清内路峠の道 (国道256号)', None, [], way_ban(names='恵那山', cls=MW), False, []),
        ('恵那山トンネル', 1975, [], None, False, [])]),
    hida=('高山市役所と白川郷IC', 'hida', [(137.2520, 36.1460), (136.9000, 36.2700)], [
        ('夏の道 国道360号 天生峠', None, [(136.9634, 36.2578)], way_ban(cls=MW), False, []),
        ('冬の道 国道158号と156号 (荘川まわり)', None, [], lambda w, t: t.get('highway') in MW or t.get('ref', '').startswith('360') or t.get('highway') in ('track', 'service'), False, []),
        ('飛驒トンネル', 2008, [], None, False, [])]),
    abo=('安房峠 (中ノ湯と平湯)', 'abo', [(137.6120, 36.2070), (137.5500, 36.1890)], [
        ('国道158号旧道 安房峠', None, [(137.5790, 36.1960)], way_ban(ids=(622149250,)), False, []),
        ('安房トンネル', 1997, [], None, False, [])]),
    karisaka=('雁坂峠 (広瀬と川又)', 'karisaka', [(138.7560, 35.8630), (138.8560, 35.9380)], [
        ('雁坂峠を歩く道', None, [(138.7830, 35.8870)], way_ban(ids=KARI), True, []),
        ('車での回り道', None, [], lambda w, t: PRIV(w, t) or w in KARI or t.get('highway') in ('track', 'service'), False, []),
        ('雁坂トンネル', 1998, [], None, False, [])]),
    kanpu=('寒風山 (桑瀬と藤之石)', 'kanpu', [(133.2905, 33.7945), (133.2300, 33.8135)], [
        ('旧道の寒風山隧道', 1964, [(133.2660, 33.7999), (133.2563, 33.8029)], way_ban(ids=(35152973,)), False, []),
        ('寒風山トンネル', 1999, [], None, False, [])]),
    gonbei=('権兵衛峠 (伊那と木曽)', 'gonbei', [(137.9250, 35.8781), (137.7880, 35.9200)], [
        ('権兵衛街道 権兵衛峠', None, [(137.8600, 35.8960)], way_ban(names='権兵衛'), False, []),
        ('権兵衛トンネル', 2006, [], None, False, [])]),
    sasago=('笹子峠 (笹子と甲斐大和)', 'sasago', [(138.8130, 35.6060), (138.7750, 35.6400)], [
        ('笹子峠の道 笹子隧道', 1938, [(138.7812, 35.6126)], way_ban(cls=MW), False, []),
        ('国道20号 新笹子隧道', 1958, [(138.7934, 35.6329)], way_ban(cls=MW), False, []),
        ('中央自動車道 笹子トンネル (高速道路の線の上だけ)', 1977, [], None, False, [], [(138.8300, 35.6040), (138.7700, 35.6420)])]),
    higo=('八代と人吉', 'higo', [(130.6280, 32.5090), (130.7560, 32.2280)], [
        ('球磨川沿い 国道219号', None, [], way_ban(names='肥後', cls=MW), False, []),
        ('肥後トンネル', 1989, [], None, False, [])]),
    kakuto=('加久藤峠 (人吉とえびの)', 'higo', [(130.7560, 32.2110), (130.8080, 32.0480)], [
        ('国道221号 加久藤トンネル', 1972, [], way_ban(cls=MW), False, []),
        ('九州自動車道 加久藤トンネル', 1995, [], None, False, [])]),
)

if __name__ == '__main__':
    res = {}
    for cid, (title, ext, base, gens) in CASES.items():
        res[cid] = dict(title=title, routes=[])
        print('##', title)
        for nm, yr, via, ban, foot, extra, *alt in gens:
            ends = alt[0] if alt else base
            nodes, adj = graph(ext, foot, ban, extra)
            r = route(nodes, adj, [ends[0], *via, ends[1]])
            if r is None and via:
                # 上下線で向きが逆の線を拾ったときは、逆向きに走る
                r = route(nodes, adj, [ends[1], *via[::-1], ends[0]])
            if r is None:
                print('  道が見つからない', nm)
                continue
            D, H, T, X, Y = profile(nodes, r)
            L = sum(q[2] for q in r)
            i = int(np.argmax(H))
            up = float(np.clip(np.diff(H[::10]), 0, None).sum())
            hrs = sum(q[2] / 1000 / q[3] for q in r)
            tl = sum(q[2] for q in r if q[4] == 'T')
            # いちばん長いトンネルの両端の高さ
            best, j = (0, 0, 0), 0
            while j < len(T):
                if T[j]:
                    k = j
                    while k + 1 < len(T) and T[k + 1]:
                        k += 1
                    best = max(best, (D[k] - D[j], j, k))
                    j = k
                j += 1
            tp = [round(best[0]), round(H[best[1]]), round(H[best[2]])] if best[0] else None
            print(f'  {nm}: {L/1000:.1f} km、最高 {H[i]:.0f} m ({X[i]:.4f},{Y[i]:.4f} {"トンネル内" if T[i] else ""})、上り合計 {up:.0f} m、トンネル計 {tl/1000:.1f} km、最長と両口の高さ {tp}、仮の速さで {hrs*60:.0f} 分、両端 {H[0]:.0f} {H[-1]:.0f}')
            res[cid]['routes'].append(dict(name=nm, year=yr, km=L / 1000, top=float(H[i]), climb=up, tunnel=tp, minutes=hrs * 60,
                                           d=D[::5].round().tolist(), h=H[::5].round(1).tolist(), t=T[::5].astype(int).tolist(),
                                           xy=[[round(x, 5), round(y, 5)] for x, y in zip(X[::5], Y[::5])]))
    json.dump(res, open(C / 'passes.json', 'w'), ensure_ascii=False)
