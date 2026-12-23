"""孤立した街と、同じくらいの大きさの街を比べる。隣とくっついた街、1920 年の順位、近いのに行きにくい街も出す。決まりは 00_rules.txt。

再現の手順 (リポジトリの根で実行する。01_rank.py のあと)
1. tmp/.cache/most-isolated-cities/fac/ に置く物
   hosp.zip: 厚生労働省「医療情報ネットのオープンデータ」病院 (施設票) 2026-06-01 時点 (公共データ利用規約 1.0)
   p29/P29-23_01.zip から _47.zip: 国土数値情報「学校」2023 年度 (CC BY 4.0)
2. 空港は airport-distance の airports.csv (空港管理状況調書の旅客数)、百貨店は department-store-towns の stores.csv
   (日本百貨店協会の店の一覧、2026-09-01)、テレビ局の本社は tv-stations-by-prefecture の stations.csv を読むだけに使う。
3. 1920 年と 2000 年の人口は shinkansen-towns-growth の ncs_k2020.js (2020 年の市の範囲に組み替えた国勢調査) と、
   capital-not-largest の wp_cap.txt (1920 年の、当時の市と町の範囲)。
4. systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
     python3 projects/_ideas/most-isolated-cities/trial/02_compare.py
出力: trial/out/pairs.csv、touching.csv、y1920.csv、標準出力に集計
"""
import csv
import importlib.util
import io
import json
import os
import pickle
import re
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
from pyproj import Geod
from scipy import stats
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components, dijkstra
from scipy.spatial import cKDTree

ROOT = Path.cwd()
P = ROOT / "projects/_ideas/most-isolated-cities/trial"
OUT = P / "out"
C = ROOT / "tmp/.cache/most-isolated-cities"
GEOD = Geod(ellps="GRS80")
METRO = {"東京都", "神奈川県", "埼玉県", "千葉県", "愛知県", "大阪府", "兵庫県", "京都府", "奈良県"}


def load(name, rel):
    s = importlib.util.spec_from_file_location(name, ROOT / rel)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def touching(T, line):
    print("\n######## 逆の順位: 役所どうしが近い組")
    n = len(T)
    i, j = np.triu_indices(n, 1)
    o = np.argsort(line[i, j])[:15]
    print(" / ".join(f"{T.name[i[k]]}と{T.name[j[k]]} {line[i[k], j[k]]:.1f}" for k in o))
    c = pd.read_parquet(C / "clusters.parquet")
    big = set(zip(T.name, T.code.str[:2].astype(int)))
    for lab, g in c.groupby("lab"):
        s = g.groupby(["city", "p"]).n.sum()
        k = [x for x in s.index if x in big and s[x] >= 50000]
        if len(k) >= 4:
            print("1 つのつながり", s.sort_values(ascending=False).index[0][0], f"{g.n.sum() / 1e4:.0f} 万人", "10 万人以上の市", len(k))
    # 境をはさんで向き合う、人の多いマス
    c = c[c.lab.notna()]
    cell = c.groupby(["y", "x"]).agg(city=("city", "first"), p=("p", "first"), k=("city", "nunique"))
    cell = cell[cell.k == 1]
    key = cell.city + "/" + cell.p.astype(str)
    rows = []
    for dy, dx in ((0, 1), (1, 0)):
        y, x = key.index.get_level_values(0), key.index.get_level_values(1)
        nb = key.reindex(pd.MultiIndex.from_arrays([y + dy, x + dx])).to_numpy()
        lat = (y.to_numpy() + 0.5) / 480
        km = np.where(dx, 111.0 / 480, 111.32 * np.cos(np.radians(lat)) / 320)
        ok = pd.notna(nb) & (nb != key.to_numpy())
        a, b = key.to_numpy()[ok], nb[ok]
        rows.append(pd.DataFrame({"a": [min(q) for q in zip(a, b)], "b": [max(q) for q in zip(a, b)], "km": km[ok]}))
    f = pd.concat(rows).groupby(["a", "b"]).km.sum().sort_values(ascending=False).reset_index()
    names = {f"{a}/{p}" for a, p in big}
    f = f[f.a.isin(names) & f.b.isin(names)]
    f.to_csv(OUT / "touching.csv", index=False)
    print("境をはさんで人の多いマスが向き合う長さ km", " / ".join(f"{r.a}と{r.b} {r.km:.1f}" for r in f.head(15).itertuples()))
    x = f[~f.a.str.contains("特別区部") & ~f.b.str.contains("特別区部")]
    return x


def facilities(T):
    H = pd.DataFrame(csv.DictReader(io.TextIOWrapper(zipfile.ZipFile(C / "fac/hosp.zip").open("01-1_hospital_facility_info_20260601.csv"), "utf-8-sig")))
    H["beds"] = pd.to_numeric(H["合計病床数"], errors="coerce").fillna(0)
    H["code"] = H["都道府県コード"].str.zfill(2) + H["市区町村コード"].str.zfill(3)
    print("病院", len(H), "400 床以上", int((H.beds >= 400).sum()))
    code2 = {}
    mu = pd.read_parquet(Path(os.environ["HF_DATA"]) / "jp-admin-2026-09/data/municipalities.parquet", columns=["code5", "pref", "city", "name"])
    for r in mu.itertuples():
        code2[r.code5] = (r.pref, "特別区部" if r.pref == "東京都" and r.name.endswith("区") else (r.city or r.name))
    where = {(r.pref, r.name): i for i, r in enumerate(T.itertuples())}
    alias = {("東京都", "特別区部"): next(i for i, c in enumerate(T.code) if c == "13100")}
    where.update(alias)

    def idx(code):
        return where.get(code2.get(code))
    hospital, univ, beds = np.zeros(len(T), int), np.zeros(len(T), int), np.zeros(len(T), int)
    for r in H.itertuples():
        i = idx(r.code)
        if i is not None:
            beds[i] += r.beds
            hospital[i] += r.beds >= 400
    miss = H[(H.beds >= 400) & ~H.code.isin(code2)]
    print("町が分からない 400 床以上の病院", len(miss), miss["正式名称"].tolist()[:5], miss.code.tolist()[:5])
    names = [set() for _ in T.index]
    for k in range(1, 48):
        z = zipfile.ZipFile(C / f"fac/p29/P29-23_{k:02d}.zip")
        for f in json.loads(z.read(next(x for x in z.namelist() if x.endswith("geojson"))))["features"]:
            q = f["properties"]
            if q["P29_003"] == "16007":
                i = idx(q["P29_001"])
                if i is not None:
                    names[i].add(q["P29_004"])
    univ[:] = [len(x) for x in names]
    A = pd.read_csv(ROOT / "tmp/.cache/airport-distance/airports.csv").dropna(subset=["pax"])
    d = np.array([GEOD.inv(np.full(len(A), a), np.full(len(A), b), A.lon, A.lat)[2] / 1000 for a, b in T[["rep_lon", "rep_lat"]].values])
    S = pd.read_csv(ROOT / "projects/_ideas/department-store-towns/trial/out/stores.csv")
    S = S[S.date == "2026-09-01"]
    S["machi"] = S.machi.where(~((S.pref == "東京都") & S.machi.str.endswith("区")), "特別区部")
    dep = S.groupby(["pref", "machi"]).size()
    old = pd.read_csv(ROOT / "projects/_ideas/department-store-towns/trial/out/stores.csv")
    old = old[old.date == "1998-12-03"].groupby(["pref", "machi"]).size()
    T = T.assign(hosp=hospital, beds=beds, univ=univ, airport=(d <= 30).any(1).astype(int), airport_km=d.min(1).round(1),
                 airport_name=A.name.values[d.argmin(1)],
                 dept=[int(dep.get((r.pref, r.name), 0)) for r in T.itertuples()],
                 dept98=[int(old.get((r.pref, r.name), 0)) for r in T.itertuples()],
                 univ_names=["、".join(sorted(x))[:90] for x in names])
    T["bed_rate"] = (T.beds / T.p2025 * 1e5).round(0)
    return T


def growth(T):
    d = json.loads(re.search(r'NCS_DATA\["2020"\]=(\{.*\});', (ROOT / "tmp/.cache/shinkansen-towns-growth/web/ncs_k2020.js").read_text(), re.S)[1])
    ys = d["years"]
    a = {r[0]: dict(zip(ys, r[7:7 + len(ys)])) for r in d["rows"]}
    a["13100"] = {y: sum(a[f"131{k:02d}"][y] for k in range(1, 24)) for y in ys}
    for y in (1920, 1950, 1980, 2000):
        T[f"p{y}"] = [a[c][y] if c in a else np.nan for c in T.code]
    bad = [(r.name, r.p2025, a[r.code][2025]) for r in T.itertuples() if r.code in a and a[r.code][2025] != r.p2025]
    print("2025 年の人口が原表と違う市", bad, "表に無い市", [r.name for r in T.itertuples() if r.code not in a])
    T["g25"] = ((T.p2025 / T.p2000 - 1) * 100).round(1)
    T["g45"] = ((T.p2025 / T.p1980 - 1) * 100).round(1)
    T["g75"] = ((T.p2025 / T.p1950 - 1) * 100).round(1)
    T["f100"] = (T.p2025 / T.p1920).round(2)
    return T


def pairs(T):
    M = T[T.pref != "沖縄県"].copy()
    top = M.sort_values("road10", ascending=False).head(15)
    print("\n######## 孤立した 15 の街\n", top[["name", "p2025", "road10", "road10_to", "hosp", "beds", "bed_rate", "univ", "airport", "airport_name", "airport_km", "dept", "dept98", "g25", "g45", "g75", "f100"]].to_string())
    print(top[["name", "univ_names"]].to_string())
    out = []
    for label, pool in (("全国", M), ("3 大都市圏の 9 都府県を除く", M[~M.pref.isin(METRO)])):
        pool = pool[(pool.road10 < 30) & ~pool.name.isin(top.name)]
        used, rows = set(), []
        for r in top.itertuples():
            q = pool[~pool.index.isin(used)]
            k = np.log(q.p2025 / r.p2025).abs().idxmin()
            used.add(k)
            rows.append((r.Index, k))
        a, b = M.loc[[x for x, _ in rows]], M.loc[[y for _, y in rows]]
        print(f"\n## 組 ({label})", " / ".join(f"{x}と{y}" for x, y in zip(a.name, b.name)))
        for c in ("hosp", "beds", "bed_rate", "univ", "airport", "dept", "dept98", "g25", "g45", "g75", "f100"):
            u, v = a[c].values.astype(float), b[c].values.astype(float)
            w, l = int((u > v).sum()), int((u < v).sum())
            p = stats.binomtest(w, w + l).pvalue if w + l else 1
            print(f"{c}: 孤立 中央値 {np.nanmedian(u):.1f} 平均 {np.nanmean(u):.2f} 有る街 {(u > 0).sum()} / 相手 中央値 {np.nanmedian(v):.1f} 平均 {np.nanmean(v):.2f} 有る街 {(v > 0).sum()} / 多い {w} 同じ {15 - w - l} 少ない {l} 符号検定 p={p:.3f}")
        z = a[["name", "p2025", "hosp", "univ", "airport", "dept", "g25"]].reset_index(drop=True).join(b[["name", "p2025", "hosp", "univ", "airport", "dept", "g25"]].reset_index(drop=True), rsuffix="_b")
        z["set"] = label
        out.append(z)
    pd.concat(out).to_csv(OUT / "pairs.csv", index=False)
    cap = M.name.isin([x + "市" for x in "札幌 青森 盛岡 仙台 秋田 山形 福島 水戸 宇都宮 前橋 さいたま 千葉 横浜 新潟 富山 金沢 福井 甲府 長野 岐阜 静岡 名古屋 津 大津 京都 大阪 神戸 奈良 和歌山 鳥取 松江 岡山 広島 山口 徳島 高松 松山 高知 福岡 佐賀 長崎 熊本 大分 宮崎 鹿児島".split()])
    nc = M[~cap & (M.p2025 < 400000)]
    for lab, q in (("全部の市", M), ("9 都府県を除く", M[~M.pref.isin(METRO)]), ("県庁の無い 40 万人未満", nc), ("県庁の無い 40 万人未満で 9 都府県を除く", nc[~nc.pref.isin(METRO)])):
        print("道のりとの順位相関", lab, len(q), {c: tuple(np.round(stats.spearmanr(q.road10, q[c], nan_policy="omit"), 3)) for c in ("hosp", "bed_rate", "univ", "airport", "dept", "g25", "g45", "f100")})
        s = q.assign(far=q.road10 >= 50)
        print("  50 km 以上と未満", s.groupby("far")[["hosp", "bed_rate", "univ", "airport", "dept", "g25", "g45"]].agg("median").round(1).to_dict("index"), s.far.sum())


def y1920(T):
    print("\n######## 1920 年")
    m = load("ratio", "projects/_ideas/top-city-dominance/trial/01_ratio_by_city.py")
    by = m.y1920()
    N = pickle.load(open(ROOT / "tmp/.cache/farthest-from-expressway/net.pkl", "rb"))["A"]
    xy = {(r.pref, r.name): (r.rep_lon, r.rep_lat) for r in N.itertuples()}
    # いまの市の名前と違う所。位置は、いまの市の役所
    now = {"東京市": ("東京都", "千代田区"), "八幡市": ("福岡県", "北九州市"), "門司市": ("福岡県", "北九州市"), "宇治山田市": ("三重県", "伊勢市"), "渋谷町": ("東京都", "渋谷区"),
           "豊崎町": ("大阪府", "大阪市"), "今宮町": ("大阪府", "大阪市"), "鷺洲町": ("大阪府", "大阪市"), "西巣鴨町": ("東京都", "豊島区"), "南千住町": ("東京都", "荒川区"),
           "平野村": ("長野県", "岡谷市"), "日暮里町": ("東京都", "荒川区"), "品川町": ("東京都", "品川区"), "滝野川町": ("東京都", "北区"), "淀橋町": ("東京都", "新宿区"),
           "亀戸町": ("東京都", "江東区"), "王子町": ("東京都", "北区"), "宇部村": ("山口県", "宇部市"), "穂波村": ("福岡県", "飯塚市"), "大井町": ("東京都", "品川区"),
           "千駄ヶ谷町": ("東京都", "渋谷区"), "大崎町": ("東京都", "品川区"), "天王寺村": ("大阪府", "大阪市"), "小倉市": ("福岡県", "北九州市"), "戸畑町": ("福岡県", "北九州市"),
           "鶴橋町": ("大阪府", "大阪市"), "中本町": ("大阪府", "大阪市"), "足尾町": ("栃木県", "日光市"), "沼貝村": ("北海道", "美唄市"), "千住町": ("東京都", "足立区"),
           "愛知町": ("愛知県", "名古屋市"), "吾嬬町": ("東京都", "墨田区"), "野付牛町": ("北海道", "北見市"), "篠山町": ("兵庫県", "丹波篠山市")}
    xy[("福島県", "若松市")] = xy[("福島県", "会津若松市")]
    fix = {("福岡県", "門司市"): (130.9626, 33.9446), ("福岡県", "八幡市"): (130.8120, 33.8640), ("福岡県", "若松市"): (130.8110, 33.9050), ("福岡県", "小倉市"): (130.8740, 33.8830),
           ("福岡県", "嘉穂郡穂波村"): (130.6860, 33.6200), ("栃木県", "上都賀郡足尾町"): (139.4410, 36.6480), ("北海道", "空知郡沼貝村"): (141.8570, 43.3320)}
    R = []
    for pref, v in by.items():
        for n, nm in v:
            if n < 30000:
                continue
            s = re.sub(r"^.*?郡", "", nm).replace("区", "市") if pref == "北海道" or nm == "那覇区" else re.sub(r"^.*?郡", "", nm)
            q = fix.get((pref, nm)) or xy.get(now.get(s, (pref, s))) or xy.get((pref, re.sub("[町村]$", "市", s)))
            if q is None and pref == "東京都":
                q = (139.70, 35.70)
            if q is None:
                print("位置が無い", pref, nm, n)
                continue
            R.append((nm, pref, n, *q))
    R = pd.DataFrame(sorted(set(R), key=lambda x: -x[2]), columns=["name", "pref", "pop", "lon", "lat"])
    for th in (30000, 50000, 100000):
        S = R[R["pop"] >= th].reset_index(drop=True)
        n = len(S)
        i, j = np.meshgrid(np.arange(n), np.arange(n), indexing="ij")
        D = GEOD.inv(S.lon.values[i.ravel()], S.lat.values[i.ravel()], S.lon.values[j.ravel()], S.lat.values[j.ravel()])[2].reshape(n, n) / 1000
        np.fill_diagonal(D, np.inf)
        S["km"], S["to"] = D.min(1).round(1), S.name.values[D.argmin(1)]
        S["th"] = th
        print(th, "人以上", n)
        for r in S.sort_values("km", ascending=False).head(12).values.tolist():
            print("   ", r[0], r[2], r[5], "→", r[6])
        if th == 50000:
            S.to_csv(OUT / "y1920.csv", index=False)
    # いまの市の範囲で数えた 1920 年
    G = T[T.p1920.notna()]
    print("いまの範囲で 1920 年", {r.name: int(r.p1920) for r in G.itertuples() if r.name in ("函館市", "釧路市", "帯広市", "北見市", "旭川市", "秋田市", "高知市", "札幌市")})


def detour(T, line, road):
    print("\n######## 近いのに行きにくい組 (直線 60 km 以内)")
    n = len(T)
    i, j = np.triu_indices(n, 1)
    d, r = line[i, j], road[i, j]
    ok = (d <= 60) & (d >= 5) & np.isfinite(r)
    i, j, d, r = i[ok], j[ok], d[ok], r[ok]
    for k in np.argsort(-r / d)[:25]:
        print(f"  {T.name[i[k]]}と{T.name[j[k]]} 直線 {d[k]:.1f} 道 {r[k]:.0f} 比 {r[k] / d[k]:.2f}")
    # 橋とトンネルを抜く。海峡に引いた線を横切る道を網から外す
    N = pickle.load(open(ROOT / "tmp/.cache/farthest-from-expressway/net.pkl", "rb"))
    pos, E = N["pos"], N["E"]
    e = E.assign(a=np.minimum(E.u, E.v), b=np.maximum(E.u, E.v)).groupby(["a", "b"]).km.min().reset_index()
    a, b = pos[e.a.values], pos[e.b.values]
    LINES = {"関門": [(130.80, 33.955), (130.90, 33.930), (130.935, 33.943), (130.950, 33.955), (130.963, 33.9635), (131.03, 33.98)],
             "瀬戸大橋": [(133.70, 34.41), (133.90, 34.415)], "明石": [(134.90, 34.60), (135.10, 34.622)], "しまなみ": [(132.975, 34.155), (133.013, 34.085)],
             "アクアライン": [(139.80, 35.40), (139.92, 35.52)]}
    cross = lambda o, p, q: (p[..., 0] - o[..., 0]) * (q[..., 1] - o[..., 1]) - (p[..., 1] - o[..., 1]) * (q[..., 0] - o[..., 0])
    cut = np.zeros(len(e), bool)
    for nm, L in LINES.items():
        w = np.zeros(len(e), bool)
        for s, t in zip(L[:-1], L[1:]):
            s, t = np.array(s), np.array(t)
            w |= (cross(a, b, s[None]) * cross(a, b, t[None]) < 0) & (cross(s[None], t[None], a) * cross(s[None], t[None], b) < 0)
        print("抜いた道", nm, int(w.sum()))
        cut |= w
    n0 = len(pos)
    e = e[~cut]
    G = csr_matrix((np.maximum(e.km, 1e-6), (e.a, e.b)), (n0, n0))
    comp = connected_components(G, False)[1]
    sph = lambda q: np.c_[np.cos(np.radians(q[:, 1])) * np.cos(np.radians(q[:, 0])), np.cos(np.radians(q[:, 1])) * np.sin(np.radians(q[:, 0])), np.sin(np.radians(q[:, 1]))] * 6371
    big = np.flatnonzero((np.bincount(comp) > 3000)[comp])
    v = big[cKDTree(sph(pos[big])).query(sph(T[["rep_lon", "rep_lat"]].values))[1]]
    W = np.vstack([dijkstra(G, directed=False, indices=v[s:s + 10], limit=900)[:, v] for s in range(0, n, 10)])
    nm = {x: k for k, x in enumerate(T.name)}
    print("橋が無い時の網の数", len(set(comp[v])))
    for x, y in (("倉敷市", "丸亀市"), ("岡山市", "高松市"), ("神戸市", "徳島市"), ("福山市", "今治市"), ("尾道市", "今治市"), ("下関市", "北九州市"), ("川崎市", "木更津市"), ("特別区部", "木更津市"), ("横浜市", "木更津市")):
        if x in nm and y in nm:
            p, q = nm[x], nm[y]
            print(f"  {x}と{y} 直線 {line[p, q]:.0f} いま {road[p, q]:.0f} 橋とトンネルが無い {W[p, q]:.0f}")
    for th in (100_000, 200_000, 300_000):
        k = np.flatnonzero((T.p2025 >= th) & (T.pref != "沖縄県"))
        for tag, D in (("いま", road), ("抜いた", W)):
            q = D[np.ix_(k, k)].copy()
            np.fill_diagonal(q, np.inf)
            z = q.min(1)
            o = np.argsort(-np.where(np.isfinite(z), z, 9999))[:8]
            print(th, tag, " / ".join(f"{T.name[k[x]]} {z[x]:.0f}→{T.name[k[q[x].argmin()]]}" for x in o))
    # 海で隔てられた、船か鉄道だけの隣
    a = nm["函館市"]
    o = np.argsort(line[a])[1:7]
    print("函館からの直線と道", [(T.name[x], round(line[a, x]), road[a, x].round()) for x in o])


def main():
    S = pickle.load(open(C / "dist.pkl", "rb"))
    T, line, road = S["A"]
    T = T.reset_index(drop=True)
    touching(T, line)
    T = growth(facilities(T))
    T.to_csv(OUT / "cities.csv", index=False)
    pairs(T)
    y1920(T)
    detour(T, line, road)


if __name__ == "__main__":
    main()
