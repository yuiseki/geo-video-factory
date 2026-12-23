"""八木新宮線の道のりを、停留所の並びと OpenStreetMap の道でたどり、標高、線路までの距離、沿線の人口を出す。

再現の手順 (リポジトリの根で、01_prepare.sh のあとに):
  P11=<国土数値情報 P11 2022 年版の bus_stop.parquet> MESH=<2020 年国勢調査 250 m メッシュの parquet のフォルダ> \
    python3 projects/_ideas/longest-bus-route/trial/02_route.py
メモリと CPU に上限を掛けて流す。標高タイルは地理院の dem_png (ズーム 13) を 1 枚ずつ取り、キャッシュに置く。
"""
import heapq, json, math, os, time, urllib.request, urllib.error
from collections import defaultdict
from pathlib import Path

import duckdb
import numpy as np
from PIL import Image
from scipy.spatial import cKDTree

ROOT = Path(__file__).resolve().parents[4]
C = ROOT / "tmp/.cache/longest-bus-route"
OUT = Path(__file__).parent / "out"
OUT.mkdir(exist_ok=True)

# 停留所の並び (新宮駅ゆき)。奈良交通の時刻表の順。P11 には順番が無いので手で並べた
ORDER = """大和八木駅（南） ミグランス橿原市役所分庁舎 橿原市役所前 医大病院前 四条 五井 忌部 国道曲川 イオンモール橿原北 今里東 今里 片塩町
高田市駅 栄町 東中 曽大根 新庄 北花内 忍海 忍海駅 御所元町 近鉄御所駅 御所済生会病院 御所橋 御所幸町 宮戸橋 寺田橋 小殿 鳥井戸 船路 かもきみの湯
風の森 東佐味 小山 居伝町 住川 国道三在 宇野 上今井 栄山寺口 今井 五條バスセンター 五条駅 五條町 戎神社前 大川橋南詰 野原（国道） 五條病院玄関口
五條病院前 霊安寺 丹原 上丹原 生子 老野 老野南口 神野 賀名生和田北口 賀名生和田 賀名生農協前 上和田 大日川 黒渕 黒渕口 城戸 塩川原橋 坂巻
宗川野橋 市原 大久保口 下永谷 永谷 天辻 星のくに 下天辻 阪本 下阪本 小代下 辻堂口 大塔支所 辻堂 辻堂南 閉君 宇井口 宇井 大塔温泉夢乃湯 塩鶴
長殿 長殿発電所前 旭橋 小栗栖 上野地 下上野地 月谷口 河津谷 高津 高津下 川津西 川津 風屋 滝川口 風屋花園 野尻 野尻口 岩村橋 山崎大橋 池穴南口
小井 上湯之原 湯之原 十津川村役場 十津川小原 滝 今戸 折立口 折立 折立山崎 込之上 下込之上 豆市 鈴入 平谷口 十津川温泉 ホテル昴 蕨尾 蕨尾口
櫟砂古 桑畑小井 果無隧道口 桑畑 桑畑隧道口 二津野 七色 土河屋 八木尾 熊野萩 三里橋 竹の本 道の駅奥熊野 平岩口 大居口 下向橋 祓所団地前
本宮大社前 本宮行政局前 大斎原前 大日越登り口 湯の峰温泉 下湯の峰 下湯川 将監の峯 渡瀬 渡瀬温泉 川湯温泉 かめや前 ふじや前 本宮小学校前 成石 請川
下地橋 高津橋 宮井大橋 志古 日足 神丸 速玉大社前 新宮高校前 新宮駅""".split()

M = 111320.0
K = math.cos(math.radians(34.1))
xy = lambda lon, lat: (lon * M * K, lat * M)


def load_stops():
    c = duckdb.connect(); c.sql("load spatial")
    r = c.sql(f"""select name, st_x(geometry), st_y(geometry) from '{os.environ['P11']}'
      where pref_code in ('29','30') and list_filter(routes, x -> x like '%大和八木駅ー新宮駅%' or x like '%新宮駅ー大和八木駅%') != []""").fetchall()
    d = defaultdict(list)
    for n, x, y in r:
        d[n].append((x, y))
    print("P11 の停留所", len(r), "並べた停留所", len(ORDER))
    print("並びに無い:", [n for n in d if n not in ORDER], "P11 に無い:", [n for n in ORDER if n not in d])
    return [(n, *d[n][0]) for n in ORDER if n in d]


FACT = dict(motorway=9, trunk=1, primary=1, secondary=1.02, tertiary=1.05, unclassified=1.3, residential=1.5, living_street=2, service=2.5)


def load_net():
    g, pts, rails = defaultdict(list), {}, []
    for l in open(C / "osm/net.geojsonl"):
        d = json.loads(l.lstrip("\x1e")); p = d["properties"]; co = d["geometry"]["coordinates"]
        rw = p.get("railway")
        if rw in ("rail", "light_rail", "subway"):
            if p.get("service") is None:
                rails.append(co)
            continue
        h = p.get("highway", "").replace("_link", "")
        if h not in FACT or not (135.6 < co[0][0] < 136.05 and 33.68 < co[0][1] < 34.56):
            continue
        ks = [(round(a * 1e7), round(b * 1e7)) for a, b in co]
        for k, q in zip(ks, co):
            pts[k] = q
        for a, b in zip(ks, ks[1:]):
            (x1, y1), (x2, y2) = xy(*pts[a]), xy(*pts[b])
            w = math.hypot(x1 - x2, y1 - y2)
            tun = p.get("tunnel") not in (None, "no")
            g[a].append((b, w, w * FACT[h], tun)); g[b].append((a, w, w * FACT[h], tun))
    return g, pts, rails


def dijkstra(g, s, t):
    D, prev, q = {s: 0}, {}, [(0, s)]
    while q:
        d, u = heapq.heappop(q)
        if u == t:
            break
        if d > D[u]:
            continue
        for v, w, c, tun in g[u]:
            if d + c < D.get(v, 1e18):
                D[v] = d + c; prev[v] = (u, w, tun); heapq.heappush(q, (d + c, v))
    if t not in D:
        return None
    path = [(t, 0, False)]; u = t
    while u != s:
        u, w, tun = prev[u][0], prev[u][1], prev[u][2]
        path.append((u, w, tun))
    return path[::-1]


Z = 13
_t = {}


def dem_at(lon, lat):
    n = 2 ** Z * 256
    px = (lon + 180) / 360 * n; py = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
    tx, ty = int(px // 256), int(py // 256)
    if (tx, ty) not in _t:
        f = C / f"dem/{Z}_{tx}_{ty}.png"
        if not f.exists():
            f.parent.mkdir(exist_ok=True)
            try:
                f.write_bytes(urllib.request.urlopen(f"https://cyberjapandata.gsi.go.jp/xyz/dem_png/{Z}/{tx}/{ty}.png", timeout=30).read())
            except urllib.error.HTTPError as e:
                if e.code != 404:
                    raise
                f.write_bytes(b"")
            time.sleep(0.15)
        if f.stat().st_size == 0:
            _t[tx, ty] = None
        else:
            a = np.asarray(Image.open(f).convert("RGB")).astype(np.int64)
            v = a[..., 0] * 65536 + a[..., 1] * 256 + a[..., 2]
            h = np.where(v < 2 ** 23, v * 0.01, (v - 2 ** 24) * 0.01); h[v == 2 ** 23] = np.nan
            _t[tx, ty] = h
    h = _t[tx, ty]
    return 0.0 if h is None else float(h[int(py % 256), int(px % 256)])


def main():
    stops = load_stops()
    g, pts, rails = load_net()
    keys = [k for k in g if any(c / w <= 1.6 for _, w, c, _ in g[k] if w > 0)]
    tree = cKDTree([xy(*pts[k]) for k in keys])
    dist, idx = tree.query([xy(x, y) for _, x, y in stops])
    print("道から 60 m を超える停留所:", [(s[0], round(d)) for s, d in zip(stops, dist) if d > 60])
    line, cum, at, tun = [], [0.0], [], []
    for i, (n, *_q) in enumerate(stops):
        k = keys[idx[i]]
        if i == 0:
            line.append(pts[k]); at.append(0.0); tun.append(False); prevk = k; continue
        p = dijkstra(g, prevk, k)
        if p is None:
            print("つながらない", stops[i - 1][0], n); continue
        leg = 0
        for (a, w, t), (b, *_r) in zip(p, p[1:]):
            line.append(pts[b]); cum.append(cum[-1] + w); tun.append(t); leg += w
        # path の w は手前の点に付いている
        at.append(cum[-1]); prevk = k
        st = math.dist(xy(*stops[i - 1][1:]), xy(*stops[i][1:]))
        if leg > 2.2 * st + 900:
            print("回り道かもしれない:", stops[i - 1][0], "→", n, round(leg), "m 直線", round(st))
    L = cum[-1] / 1000
    print(f"道のり {L:.1f} km (奈良交通の公表は 169.3 km)")
    a, b = xy(*line[0]), xy(*line[-1]); print("直線", round(math.dist(a, b) / 1000, 1), "km")

    # 線路までの直線距離 (線路の頂点を 50 m ごとに補間)
    rp = []
    for co in rails:
        q = [xy(*c) for c in co]
        for u, v in zip(q, q[1:]):
            m = max(1, int(math.dist(u, v) // 50))
            rp += [(u[0] + (v[0] - u[0]) * j / m, u[1] + (v[1] - u[1]) * j / m) for j in range(m + 1)]
    rt = cKDTree(rp)
    s = np.arange(0, cum[-1], 100.0)
    X = np.interp(s, cum, [p[0] for p in line]); Y = np.interp(s, cum, [p[1] for p in line])
    rd = rt.query([xy(x, y) for x, y in zip(X, Y)])[0] / 1000
    print("線路から 5 km を超える道のり", round((rd > 5).mean() * L, 1), "10 km を超える", round((rd > 10).mean() * L, 1), "最大", round(rd.max(), 1), "km 位置", round(s[rd.argmax()] / 1000, 1))
    sd = rt.query([xy(x, y) for _, x, y in stops])[0] / 1000
    print("線路から最も遠い停留所:", sorted([(round(d, 1), n[0]) for d, n in zip(sd, stops)])[-5:])

    H = np.array([dem_at(x, y) for x, y in zip(X, Y)])
    tn = np.array(tun)[np.clip(np.searchsorted(cum, s), 0, len(cum) - 1)]  # tun は、その点で終わる辺がトンネルか
    print("トンネルの割合", round(tn.mean() * 100, 1), "%")
    H2 = H.copy(); H2[tn] = np.nan
    ok = ~np.isnan(H2); H2 = np.interp(s, s[ok], H2[ok])
    print("最高点", round(H2.max()), "m 位置", round(s[H2.argmax()] / 1000, 1), "km")

    # 沿線の人口。250 m メッシュの中心が、停留所から 500 m / 1 km の中にあるもの
    cols = json.load(open(Path(os.environ["MESH"]) / "columns.json"))
    tid = [k for k, v in cols.items() if v["name"].startswith("人口及び世帯") and "2011" in v["name"]][0]
    print("メッシュの表", tid)
    con = duckdb.connect()
    r = con.sql(f"""select KEY_CODE, try_cast({tid}001 as int), try_cast({tid}019 as int) from '{os.environ['MESH']}/{tid}.parquet'
      where prefecture in ('29','30','24','27')""").fetchall()
    mp = []
    for k, p, o in r:
        if len(k) != 10 or p is None:
            continue
        la = int(k[:2]) / 1.5 + int(k[4]) / 12 + int(k[6]) / 120; lo = int(k[2:4]) + 100 + int(k[5]) / 8 + int(k[7]) / 80
        dla, dlo = 1 / 120, 1 / 80
        for q in k[8:]:
            dla /= 2; dlo /= 2; q = int(q) - 1
            la += dla * (q // 2); lo += dlo * (q % 2)
        mp.append((lo + dlo / 2, la + dla / 2, p, o or 0))
    mp = np.array(mp)
    st = cKDTree([xy(x, y) for _, x, y in stops])
    md, mi = st.query([xy(x, y) for x, y in mp[:, :2]])
    names = [x[0] for x in stops]
    cut = [0, names.index("五条駅") + 1, names.index("下阪本") + 1, names.index("七色") + 1, len(stops)]
    lab = ["大和八木駅〜五条駅", "五條町〜下阪本", "小代下〜七色", "土河屋〜新宮駅"]
    res = {}
    for R in (500, 1000):
        tot = mp[md <= R, 2].sum(); print(f"停留所から {R} m の人口 {tot:.0f}、65 歳以上 {mp[md <= R, 3].sum() / tot * 100:.0f} % (伏せ字は 0 として数えた)")
        for l, a0, b0 in zip(lab, cut, cut[1:]):
            w = (md <= R) & (mi >= a0) & (mi < b0); P = mp[w, 2].sum()
            km = (at[b0 - 1] - at[max(a0 - 1, 0)]) / 1000
            res[f"{l}_{R}"] = P
            print("  ", l, b0 - a0, "か所", round(km, 1), "km", f"{P:.0f} 人 ({P / tot * 100:.1f} %)", f"{P / km:.0f} 人/km")
    json.dump(dict(length_km=L, stops=[(n, x, y, round(a / 1000, 2), round(float(d), 2)) for (n, x, y), a, d in zip(stops, at, sd)]),
              open(OUT / "stops.json", "w"), ensure_ascii=False, indent=0)
    np.savez(C / "route.npz", s=s, x=X, y=Y, h=H2, raw=H, tun=tn, rd=rd)


main()
