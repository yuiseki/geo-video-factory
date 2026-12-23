"""いまの日本地図と、破談になった組がすべて実現していた日本地図を並べる。飛び地になる組も数える。

再現の手順
1. 01_councils.py と 03_what_if.py を先に実行する。
2. 国土数値情報「行政区域データ」平成13年 (2000-10-01 時点) の 47 都道府県分の zip を
   tmp/.cache/across-river-leftovers/n03/N03-001001_XX_GML.zip に置く。
3. リポジトリの根で実行する。
   systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
     python3 projects/_ideas/broken-mergers-map/trial/04_map.py
出力: trial/out/map_japan.png、map_doto.png、map_saitama.png、map_fukuoka.png、not_touching.csv
"""
import csv
from collections import defaultdict
from pathlib import Path

import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import shapely
from matplotlib import patheffects as pe

ROOT = Path.cwd()
OUT = ROOT / "projects/_ideas/broken-mergers-map/trial/out"
N03 = ROOT / "tmp/.cache/across-river-leftovers/n03"
CACHE = ROOT / "tmp/.cache/broken-mergers-map/muni2000.parquet"
plt.rcParams["font.family"] = "Noto Sans CJK JP"
COL = ["#e07a3f", "#3d8fb5", "#7aa644", "#b565a7", "#d9a52b", "#4f9f8f", "#c9545c", "#7378c0"]
LCC = "+proj=lcc +lat_1=32 +lat_2=43 +lat_0=37 +lon_0=137 +ellps=GRS80"
CREDIT = "国土数値情報 (行政区域、2000年10月1日)、総務省の合併協議会の一覧、国勢調査から作成。仮の計算"


def base():
    """市町村の数に入れない所 (東京の特別区と北方領土) の下地"""
    g = gpd.GeoDataFrame(pd.read_parquet(N03.parent / "n03_2025.parquet"))
    g = g[(g.code.str[:2] == "13") & (g.code < "13200") | g.code.between("01695", "01700")]
    return gpd.GeoDataFrame(geometry=gpd.GeoSeries.from_wkb(g.wkb), crs=6668).to_crs(LCC).simplify(40)


def load():
    W = pd.read_csv(OUT / "what_if.csv", dtype={"old_code": str, "now_code": str})
    codes = set(W.old_code)
    if CACHE.exists():
        g = gpd.read_parquet(CACHE)
    else:
        L = []
        for z in sorted(N03.glob("N03-001001_*_GML.zip")):
            d = gpd.read_file(f"zip://{z}", engine="pyogrio")
            c = next(x for x in d.columns if x.startswith("N03") and d[x].dropna().astype(str).str.fullmatch(r"\d{5}").all() and d[x].notna().any())
            d = d[d[c].notna()]
            fix = {}
            for k in d[c].unique():
                if k in codes:
                    fix[k] = k
                else:  # 政令指定都市の区は、番号がすぐ手前の市にまとめる
                    up = [x for x in codes if x[:2] == k[:2] and x < k and x[2] == "1"]
                    fix[k] = max(up) if up and k[2] == "1" else None
                    if fix[k] is None:
                        print("対応なし", z.name, k)
            d["old_code"] = d[c].map(fix)
            d = d.dropna(subset=["old_code"]).set_crs(4612, allow_override=True).to_crs(LCC)
            d["geometry"] = shapely.make_valid(d.geometry.values)
            L.append(d.dissolve("old_code")[["geometry"]].reset_index())
        g = pd.concat(L).dissolve("old_code").reset_index()
        g.to_parquet(CACHE)
    m = g.merge(W, on="old_code", how="outer", indicator=True)
    print("地図と表の突き合わせ", m._merge.value_counts().to_dict(), m[m._merge != "both"].old_code.tolist()[:20])
    return gpd.GeoDataFrame(m[m._merge == "both"].drop(columns="_merge"), geometry="geometry", crs=g.crs)


def touching(m):
    """隣り合う 2000 年の市町村の組。ずれを吸収するため 60 m ふくらませて交わりを見る"""
    b = m.geometry.simplify(20).buffer(60).reset_index(drop=True)
    i, j = b.sindex.query(b, predicate="intersects")
    c = m.old_code.values
    adj = defaultdict(set)
    for x, y in zip(i, j):
        if x != y:
            adj[c[x]].add(c[y])
    return adj


def colours(m, adj):
    unit = dict(zip(m.old_code, m.unit))
    near = defaultdict(set)
    for a, bs in adj.items():
        for b in bs:
            if unit[a] != unit[b] and unit[b][0] == "新":
                near[unit[a]].add(unit[b])
    col = {}
    for u in sorted({u for u in m.unit if u[0] == "新"}, key=lambda u: -len(near[u])):
        used = {col.get(v) for v in near[u]}
        free = [k for k in range(len(COL)) if k not in used]
        col[u] = free[len(col) % len(free)]
    return col


def panels(m, U, R, col, box, title, path, names=(), size=(16, 9), okinawa=False):
    fig, ax = plt.subplots(1, 2, figsize=size, dpi=120)
    for a, d, t in ((ax[0], R, f"いま\n{m.now_code.nunique():,} 市町村"), (ax[1], U, f"破談の組が実現していたら\n{m.unit.nunique():,} 市町村")):
        a.set_facecolor("#dfeaf0")
        BASE.plot(ax=a, color="#d9d6ce", linewidth=0)
        fc = ["#f4f1ea" if (d is R or u[0] != "新") else COL[col[u]] for u in d.index]
        d.plot(ax=a, color=fc, edgecolor="#8a8578" if not okinawa else "#a8a294", linewidth=0.2 if okinawa else 0.7)
        a.set_xlim(box[0], box[2]); a.set_ylim(box[1], box[3]); a.set_xticks([]); a.set_yticks([])
        if okinawa:
            a.text(0.03, 0.96, t, transform=a.transAxes, va="top", fontsize=21, weight="bold", linespacing=1.3)
            s = a.inset_axes([0.5, 0.02, 0.48, 0.3]); s.set_facecolor("#dfeaf0")
            d.plot(ax=s, color=fc, edgecolor="#a8a294", linewidth=0.2)
            BB = m[m.pref == "沖縄県"].total_bounds; s.set_xlim(BB[0] - 2e4, -5.4e5); s.set_ylim(BB[1] - 2e4, -9.2e5); s.set_aspect("equal"); s.set_xticks([]); s.set_yticks([])
        else:
            a.set_title(t.split("\n")[0], fontsize=22, weight="bold")
        halo = [pe.withStroke(linewidth=3.5, foreground="white")]
        for code, text, which in names:
            if which in ("両", "今" if d is R else "新"):
                g = d.loc[m.loc[m.old_code == code, "now_code" if d is R else "unit"].iloc[0]].geometry
                if text == m.loc[m.old_code == code, "old_name"].iloc[0]:
                    g = m.loc[m.old_code == code].geometry.iloc[0]
                p = max(g.geoms, key=lambda x: x.area).representative_point() if g.geom_type == "MultiPolygon" else g.representative_point()
                a.text(p.x, p.y, text, ha="center", va="center", fontsize=13, weight="bold", path_effects=halo)
    fig.suptitle(title, fontsize=23, weight="bold", y=0.985)
    fig.text(0.995, 0.008, CREDIT, ha="right", fontsize=10, color="#555")
    fig.subplots_adjust(left=0.008, right=0.992, bottom=0.035, top=0.93 if okinawa else 0.885, wspace=0.015)
    fig.savefig(path); plt.close(fig); print(path.name)


def main():
    global BASE
    BASE = base()
    m = load()
    adj = touching(m)
    unit = dict(zip(m.old_code, m.unit)); nm = dict(zip(m.old_code, m.old_name)); now = dict(zip(m.old_code, m.now_code))
    def parts(s):
        s, k = set(s), []
        while s:
            q = [s.pop()]; w = set(q)
            while q:
                for v in adj[q.pop()] & s:
                    s.discard(v); w.add(v); q.append(v)
            k.append(w)
        return k
    rows = []
    for u, d in m[m.unit.str[0] == "新"].groupby("unit"):
        k = parts(d.old_code)
        if len(k) > 1:
            rows.append([u, d.pref.iloc[0], len(k), " / ".join("・".join(nm[c] for c in sorted(w)) for w in sorted(k, key=len, reverse=True))])
    with open(OUT / "not_touching.csv", "w", newline="") as fo:
        w = csv.writer(fo); w.writerow(["unit", "pref", "parts", "members"]); w.writerows(rows)
    print("つながらない組 (島も含む)", len(rows)); [print(r) for r in rows]
    cut = [(d.pref.iloc[0], d.now_name.iloc[0] if d.now_code.nunique() == 1 else "?", " / ".join("・".join(nm[c] for c in w) for w in parts(d.old_code)))
           for u, d in m[m.unit.str[0] == "今"].groupby("unit") if len(parts(d.old_code)) > len(parts([c for c in now if now[c] == u[1:]]))]
    print("相手を取られて、残りが離れた所", len(cut), cut[:12])
    col = colours(m, adj)
    s = m.copy(); s["geometry"] = s.geometry.simplify(250)
    U, R = s.dissolve("unit")[["geometry"]], s.dissolve("now_code")[["geometry"]]
    panels(m, U, R, col, (-7.4e5, -7.2e5, 7.9e5, 9.9e5), "破談になった合併がすべて実現していたら、日本地図はどう変わる？", OUT / "map_japan.png", okinawa=True)
    f = m.copy(); f["geometry"] = f.geometry.simplify(40)

    def region(prefs, title, path, names, codes=None, pad=6000):
        d = f[f.pref.isin(prefs)]
        U, R = d.dissolve("unit")[["geometry"]], d.dissolve("now_code")[["geometry"]]
        b = (d[d.old_code.isin(codes)] if codes else d).total_bounds
        w, h = b[2] - b[0] + 2 * pad, b[3] - b[1] + 2 * pad
        cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2
        if w / h < 0.99: w = h * 0.99
        else: h = w / 0.99
        panels(m, U, R, col, (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2), title, OUT / path, names)
    code = lambda p, n: m[(m.pref == p) & (m.old_name == n)].old_code.iloc[0]
    H, S, F = "北海道", "埼玉県", "福岡県"
    region([H], "北海道の東部：日本でいちばん広い市が入れ替わる", "map_doto.png",
           [(code(H, "釧路市"), "釧路市", "今"), (code(H, "釧路市"), "釧路市・釧路町・\n白糠町など 6 市町村", "新"), (code(H, "北見市"), "北見市", "両"),
            (code(H, "中標津町"), "中標津町", "両"), (code(H, "羅臼町"), "羅臼町", "両"), (code(H, "標津町"), "標津町", "両"), (code(H, "帯広市"), "帯広市", "両")],
           [code(H, x) for x in ("釧路市", "羅臼町", "北見市", "帯広市", "根室市", "佐呂間町")])
    region([S, "東京都", "茨城県", "千葉県", "群馬県", "栃木県"], "埼玉県：33 の協議会のうち、合併まで進んだのは 14", "map_saitama.png",
           [(code(S, "川口市"), "川口市", "今"), (code(S, "川口市"), "川口市・蕨市・\n鳩ヶ谷市", "新"), (code(S, "春日部市"), "春日部市", "今"), (code(S, "春日部市"), "春日部市など 4 市町", "新"),
            (code(S, "新座市"), "新座市", "今"), (code(S, "新座市"), "朝霞市・志木市・\n和光市・新座市", "新"), (code(S, "狭山市"), "狭山市", "今"), (code(S, "狭山市"), "狭山市・入間市", "新"),
            (code(S, "浦和市"), "さいたま市", "両"), (code(S, "川越市"), "川越市", "両"), (code(S, "所沢市"), "所沢市", "両"), (code(S, "越谷市"), "越谷市", "両")],
           [code(S, x) for x in ("新座市", "入間市", "行田市", "吉川市", "三郷市", "加須市")], 3000)
    region([F, "佐賀県", "大分県", "熊本県", "山口県"], "福岡県の北部：破談になった合併が、隣り合って並ぶ", "map_fukuoka.png",
           [(code(F, "北九州市"), "北九州市", "両"), (code(F, "中間市"), "中間市", "今"), (code(F, "直方市"), "直方市", "今"), (code(F, "直方市"), "直方市・宮田町\nなど 5 市町", "新"),
            (code(F, "飯塚市"), "飯塚市", "今"), (code(F, "飯塚市"), "飯塚市・山田市\nなど 10 市町", "新"), (code(F, "岡垣町"), "岡垣町", "今"), (code(F, "岡垣町"), "遠賀郡 4 町", "新"),
            (code(F, "行橋市"), "行橋市", "今"), (code(F, "行橋市"), "行橋市など\n6 市町", "新")],
           [code(F, x) for x in ("北九州市", "飯塚市", "福間町", "嘉穂町", "築城町")], 2000)


if __name__ == "__main__":
    main()
