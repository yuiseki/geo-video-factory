"""主役が入れ替わった線路の、前と後の道筋を測る (距離、最高地点、登りの合計、勾配)。

再現の手順 (リポジトリの根で実行する。geopandas、networkx、pyproj、Pillow が要る)
  1. 手元の OpenStreetMap の抽出から鉄道の線だけを出す
     osmium tags-filter <japan-260831.osm.pbf> w/railway=rail,abandoned,disused,razed,destroyed w/destroyed:railway=rail w/razed:railway=rail -o $CACHE/rail.osm.pbf
     osmium export $CACHE/rail.osm.pbf -f geojsonseq -u type_id --geometry-types=linestring -o $CACHE/rail.geojsonl
  2. systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- python3 <このファイル>
データ: OpenStreetMap (ODbL)、国土数値情報 鉄道 N02-25 (駅の位置、CC BY 4.0)、地理院タイル dem_png ズーム 14 (10 m メッシュ)
やり方:
  線の点をつないだ網の上で、駅から駅へ最短の道をたどる。新幹線、引き込み線、廃線は、必要な組のほかは使わない。
  25 m ごとに標高を読む。トンネルと橋の中は、両端の標高をまっすぐ結ぶ。
  そのあと、前後 250 m の中央値でならし、2 km ごとの平均の勾配 (千分率)を出す。
  10 m メッシュは切り通しや盛り土の細かい高さを持たないので、勾配は目安である。公表の値と並べて確かめる。
出力: $CACHE/profiles.json、research/routes.csv
"""
import io, json, math, time, urllib.request, csv, sys
from pathlib import Path
import networkx as nx
import numpy as np
from PIL import Image
from pyproj import Geod

C = Path("tmp/.cache/demoted-main-lines"); N02 = Path("tmp/.cache/lost-rail-cities/n02/N02-25_GML/UTF-8")
OUT = Path(__file__).resolve().parents[1] / "research"
G = Geod(ellps="GRS80"); Z = 14
DEM = [Path("tmp/.cache/gsi/dem_png/14"), Path("tmp/.cache/tokaido-post-town-stations/dem_png/14"), C / "dem_png/14"]
# 組: 名前, 前の道 [駅...], 後の道 [駅...]。@ は路線名で駅を選ぶ印。営業キロは時刻表の公表値 (前, 後)
P = [
 ("国府津-沼津", ["国府津", "御殿場", "沼津"], ["国府津", "熱海", "沼津"], 60.2, 48.5, 0),
 ("岩国-櫛ケ浜", ["岩国", "柳井", "櫛ケ浜"], ["岩国", "玖珂", "櫛ケ浜"], 65.4, 43.7, 0),
 ("八代-鹿児島", ["八代", "人吉", "吉松", "隼人", "鹿児島"], ["八代", "水俣", "川内", "鹿児島"], None, 166.4, 1),
 ("江北-諫早", ["江北", "早岐", "諫早"], ["江北", "肥前鹿島", "諫早"], 87.5, 60.8, 0),
 ("都城-隼人", ["都城", "吉松", "隼人"], ["都城", "霧島神宮", "隼人"], None, None, 0),
 ("岡谷-塩尻", ["岡谷", "辰野", "塩尻"], ["岡谷", "みどり湖", "塩尻"], 27.7, 11.7, 0),
 ("向井原-伊予大洲", ["向井原", "伊予長浜", "伊予大洲"], ["向井原", "内子", "伊予大洲"], None, None, 0),
 ("喜々津-浦上", ["喜々津", "長与", "浦上"], ["喜々津", "市布", "浦上"], None, None, 0),
 ("長万部-札幌", ["長万部", "倶知安", "小樽", "札幌"], ["長万部", "東室蘭", "苫小牧", "札幌"], None, None, 0),
 ("高崎-長岡", ["高崎", "横川", "軽井沢", "長野", "直江津", "長岡"], ["高崎", "水上", "越後湯沢", "長岡"], None, None, 1),
 ("木ノ本-敦賀", ["木ノ本", (136.1537, 35.6050), "敦賀"], ["木ノ本", "近江塩津", "敦賀"], None, None, 1),
 ("音威子府-南稚内", ["音威子府", (142.3705, 45.1235), "南稚内"], ["音威子府", "幌延", "南稚内"], 148.9, None, 1),
 ("旭川-北見", ["旭川", "富良野", "新得", "池田", (143.7445, 43.2440), "北見"], ["旭川", "上川", "遠軽", "北見"], None, None, 1),
 ("滝川-新得 と 札幌-新得", ["札幌", "滝川", "富良野", "新得"], ["札幌", "南千歳", "追分", "新得"], None, None, 1),
]
cache = {}

def tile(x, y):
    if (x, y) in cache: return cache[x, y]
    for d in DEM:
        p = d / str(x) / f"{y}.png"
        if p.exists(): break
    else:
        p.parent.mkdir(parents=True, exist_ok=True); time.sleep(.1)
        try: b = urllib.request.urlopen(f"https://cyberjapandata.gsi.go.jp/xyz/dem_png/{Z}/{x}/{y}.png", timeout=30).read()
        except urllib.error.HTTPError as e:
            if e.code != 404: raise
            b = b""
        p.write_bytes(b)
    b = p.read_bytes()
    if not b: a = np.full((256, 256), np.nan)
    else:
        i = np.asarray(Image.open(io.BytesIO(b)).convert("RGB")).astype(float)
        v = i[..., 0] * 65536 + i[..., 1] * 256 + i[..., 2]
        a = np.where(v == 8388608, np.nan, np.where(v > 8388608, v - 16777216, v) * .01)
    cache[x, y] = a
    return a

def elev(lon, lat):
    n = 256 * 2 ** Z; x = (lon + 180) / 360 * n; y = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
    v = tile(int(x) // 256, int(y) // 256)[int(y) % 256, int(x) % 256]
    return 0. if np.isnan(v) else float(v)

def load():
    live, dead = nx.Graph(), []
    for l in open(C / "rail.geojsonl"):
        f = json.loads(l.lstrip("\x1e")); p = f["properties"]
        nm = p.get("name", "")
        if p.get("gauge") == "1435" or p.get("highspeed") == "yes" or "新幹線" in nm: continue
        r = p.get("railway", "destroyed")
        k = 1 if p.get("usage") in ("main", "branch") else 1.3
        if p.get("service"): k = 4
        t = 1 if p.get("tunnel") not in (None, "no") else 2 if p.get("bridge") not in (None, "no") else 0
        c = [tuple(a) for a in f["geometry"]["coordinates"]]
        if r != "rail": dead.append((c, t)); continue
        for a, b in zip(c, c[1:]):
            d = G.inv(*a, *b)[2]
            if not live.has_edge(a, b) or live[a][b]["w"] > d * k: live.add_edge(a, b, d=d, w=d * k, t=t)
    allg = live.copy()
    for c, t in dead:
        for a, b in zip(c, c[1:]):
            d = G.inv(*a, *b)[2]
            if not allg.has_edge(a, b): allg.add_edge(a, b, d=d, w=d * 1.5, t=t)
    # 廃線の線の切れ目 (400 m まで) を仮につなぐ
    from scipy.spatial import cKDTree
    nodes = [n for n in allg if allg.degree(n) == 1]
    everyone = list(allg)
    xy = lambda L: np.array([(x * 91000 * math.cos(math.radians(38)) / math.cos(math.radians(35)), y * 111000) for x, y in L])
    T = cKDTree(xy(everyone))
    for n, js in zip(nodes, T.query_ball_point(xy(nodes), 1500)):
        for j in js:
            m = everyone[j]
            if m != n and not allg.has_edge(n, m):
                d = G.inv(*n, *m)[2]; allg.add_edge(n, m, d=d, w=d * 4 + 50, t=0)
    return live, allg

def main():
    live, allg = load()
    st = {}
    for f in json.load(open(N02 / "N02-25_Station.geojson"))["features"]:
        p = f["properties"]
        if p["N02_002"] == "1": continue
        c = np.array(f["geometry"]["coordinates"]); st.setdefault(p["N02_005"].replace("ヶ", "ケ"), []).append(tuple(c[len(c) // 2][:2]))
    rows = []; prof = {}
    # 駅は点でなく、周り 250 m の線の点を全部まとめた仮の節にする (ホームごとに線が分かれているため)
    def near(g, lon, lat, r=250):
        k = ("駅", lon, lat)
        c = [n for n in list(g) if n[0] != "駅" and abs(n[0] - lon) < .02 and abs(n[1] - lat) < .02]
        if not c: return None
        d = {n: G.inv(lon, lat, *n)[2] for n in c}; m = min(d.values())
        for n in c:
            if d[n] <= max(r, m + 1): g.add_edge(k, n, d=0., w=d[n], t=0)
        return k
    for name, old, new, ko, kn, dead in P:
        for side, via, km in (("前", old, ko), ("後", new, kn)):
            g = allg if dead and side == "前" else live
            pts = []; ref = None
            for v in via:
                if isinstance(v, tuple): cand = [v]
                else: cand = st[v]
                if ref is None and len(cand) > 1:
                    q = [st[u][0] for u in via if not isinstance(u, tuple) and len({(round(a), round(b)) for a, b in st[u]}) == 1]
                    ref = q[0] if q else None
                c = min(cand, key=lambda a: G.inv(*a, *(ref or a))[2]); ref = c
                pts.append(near(g, *c))
            if None in pts: print(name, side, "線が無い", via[pts.index(None)]); continue
            g2 = nx.subgraph_view(g, filter_node=lambda n: n[0] != "駅" or n in pts); path = [pts[0]]
            try:
                for a, b in zip(pts, pts[1:]):
                    path += nx.dijkstra_path(g2, a, b, weight="w")[1:]
            except nx.NetworkXNoPath:
                print(name, side, "つながらない", a, b); continue
            path = [n for n in path if n[0] != "駅"]
            # 25 m ごとの点
            S, T, X = [0.], [], [path[0]]
            for a, b in zip(path, path[1:]):
                e = g[a][b] if g.has_edge(a, b) else dict(d=G.inv(*a, *b)[2], t=0); n = max(1, int(e["d"] // 25))
                for i in range(1, n + 1):
                    S.append(S[-1] + e["d"] / n); T.append(e["t"]); X.append((a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n))
            S = np.array(S); T = np.array([0] + T)
            h = np.array([elev(*x) for x in X]); ok = T == 0
            # トンネルの口の 50 m は地面が高く出るので、口の外側の点だけを使う
            tun = T == 1; pad = tun.copy()
            for i in np.flatnonzero(np.diff(tun.astype(int))): pad[max(0, i - 1):i + 3] = True
            ok &= ~pad; h = np.interp(S, S[ok], h[ok])
            u = np.arange(0, S[-1], 50.); hu = np.interp(u, S, h)
            m = np.array([np.median(hu[max(0, i - 5):i + 6]) for i in range(len(u))])
            gr = np.abs(m[40:] - m[:-40]) / 2 if len(m) > 40 else np.zeros(1)
            # 登りの合計: 5 m 未満の上下は数えない
            up = 0; lo = hi = m[0]
            for z in m:
                if z > hi: hi = z
                elif hi - z > 5:
                    up += max(0, hi - lo); lo = hi = z
                if z < lo: lo = hi = z
            up += max(0, hi - lo)
            tl = float(np.sum(np.diff(S)[T[1:] == 1])) / 1000
            r = dict(組=name, 前後=side, 経由="・".join(v if isinstance(v, str) else "廃線の途中" for v in via[1:-1]), 測った距離km=round(S[-1] / 1000, 1), 公表km=km or "",
                     最高m=round(float(m.max())), 登りの合計m=round(float(up)), 急な2kmの勾配=round(float(gr.max()), 1), 勾配12以上のkm=round(float((gr >= 12).sum() * .05), 1), トンネルkm=round(tl, 1))
            rows.append(r); print(r, flush=True)
            k = max(1, len(u) // 1500)
            prof[f"{name}|{side}"] = dict(s=[round(a / 1000, 3) for a in u[::k]], h=[round(float(a), 1) for a in m[::k]], xy=[[round(a, 5), round(b, 5)] for a, b in X[::max(1, len(X) // 1500)]])
    json.dump(prof, open(C / "profiles.json", "w"))
    w = csv.DictWriter(open(OUT / "routes.csv", "w"), rows[0].keys()); w.writeheader(); w.writerows(rows)

main()
