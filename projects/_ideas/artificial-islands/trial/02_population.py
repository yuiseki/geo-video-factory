"""人工島ごとに、面積、岸からの水の幅、住む人の数 (2000〜2025 年) を計算する。

データ:
  - 島の判定: trial/islands.tsv。1 行 1 面。lon と lat は面の中の点。名前が同じ行は 1 つの島にまとめる。
    in = 数える、unknown = 明治以降の埋立だと確かめきれない、out = 決まりにより数えない
  - 島の形: 01_find_islands.py の pieces.parquet と、海岸線の面 islands.parquet (OSM、ODbL)
  - 人口 1: 2020 年国勢調査の町丁・字の境界 (estat-boundary-2020) に、2025 年と 2000〜2020 年の町丁・字の人口
    (newtown-same-age の 01_download.py と 02_join.py が作る towns.parquet) を番号でつなぐ
  - 人口 2: 2020 年国勢調査の 250 m メッシュ (T001142)
人口の割り振り (海の境の扱い):
  町丁・字やメッシュが 1 つの島と、海だけにかかるときは、全員をその島に入れる。
  メッシュが 2 つ以上の陸にかかるときは、OSM の建物の床の広さ (面積に、階数が分かれば階数を掛ける) の割合で分ける。
  建物が無ければ、陸の面積の割合で分ける。海の上の面積は割合に入れない。
  町丁・字が 2 つ以上の陸にかかるときは、上の方法でメッシュの人を建物へ配り、町丁・字の中の建物の人の割合で分ける。
  工場だけの島に、同じ町の岸の側に住む人を入れないため (メッシュの人口が 0 の所の建物には、人を配らない)。
使い方 (リポジトリの根で。01 と同じ囲みで):
  python3 projects/_ideas/artificial-islands/trial/02_population.py <hf_published_dir> <bridged_cache_dir> <newtown_cache_dir> <cache_dir>
出力: research/islands_population.csv、<cache_dir>/islands_final.parquet、<cache_dir>/town_share.parquet
"""
import sys
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
import shapely
from shapely import STRtree

PUB, BR, NT, CACHE = map(Path, sys.argv[1:5])
HERE = Path(__file__).resolve().parents[1]
OSM = PUB / "osm-japan-src-2026-08/data/parquet"
R = 6378137.0


def merc(lon, lat):
    return np.radians(lon) * R, R * np.log(np.tan(np.pi / 4 + np.radians(lat) / 2))


t = pd.read_csv(HERE / "trial/islands.tsv", sep="\t", keep_default_na=False)
pcs = pd.read_parquet(CACHE / "pieces.parquet")
G = shapely.from_wkb(pcs.wkb.to_numpy())
tree = STRtree(G)
x, y = merc(t.lon.to_numpy(), t.lat.to_numpy())
a, b = tree.query(shapely.points(x, y), predicate="intersects")
h = pd.DataFrame(dict(i=a, p=b, d=np.abs(pcs.area_km2.to_numpy()[b] - t["面積km2"].to_numpy()[a])))
h = h.sort_values("d").groupby("i").first()
assert len(h) == len(t) and h.d.max() < .02, h.d.max()
t["g"] = G[h.p.sort_index().to_numpy()]
isl = t.groupby("名前", sort=False).agg({"判定": "first", "使い道か理由": "first", "もとが海だった確認": "first", "lon": "first", "lat": "first", "g": lambda s: shapely.union_all(list(s))}).reset_index()
g = np.array(isl.g.tolist(), dtype=object)
k = np.cos(np.radians(isl.lat.to_numpy()))
isl["area"] = shapely.area(g) * k**2 / 1e6
con = duckdb.connect()
con.execute("install spatial; load spatial; set memory_limit='2000MB'; set threads=2")


def boxes(gs, pad):
    b = shapely.bounds(gs)
    return pd.DataFrame(dict(x0=b[:, 0] - pad, y0=b[:, 1] - pad, x1=b[:, 2] + pad, y1=b[:, 3] + pad))


con.register("bx", boxes(g, 2500))
base = pd.read_parquet(BR / "islands.parquet", columns=["wkb"])
bg = shapely.from_wkb(base.wkb.to_numpy())
btree = STRtree(bg)
w = con.execute(f"""select distinct st_aswkb(way) w from '{OSM}/planet_osm_polygon.parquet' p join bx on p.bbox.xmax>bx.x0 and p.bbox.xmin<bx.x1 and p.bbox.ymax>bx.y0 and p.bbox.ymin<bx.y1
  where ("natural"='water' or waterway in ('riverbank','canal','dock','river')) and way_area>1500""").df()
wg = shapely.make_valid(shapely.from_wkb(np.array([bytes(v) for v in w.w], dtype=object)))
wt = STRtree(wg)
ok = np.flatnonzero(isl["判定"] == "in")
allin = STRtree(g[ok])
gap, other = [], []
for i in range(len(isl)):  # 島の外の陸 (ほかの人工島を除く) を作り、いちばん近い所までの水の幅を測る
    q = shapely.box(*(np.array(shapely.bounds(g[i])) + np.array([-2500, -2500, 2500, 2500])))
    land = shapely.union_all([shapely.intersection(shapely.make_valid(bg[j]), q) for j in btree.query(q, predicate="intersects")])
    wi = wt.query(q, predicate="intersects")
    if len(wi):
        land = shapely.difference(land, shapely.union_all(shapely.intersection(wg[wi], q)))
    land = shapely.difference(land, g[i].buffer(4)).buffer(-5).buffer(5)
    other.append(land)
    mine = [g[ok[j]] for j in allin.query(q, predicate="intersects") if ok[j] != i]
    if mine:
        land = shapely.difference(land, shapely.union_all(mine).buffer(8))
    parts = [p for p in shapely.get_parts(land) if p.area > 2e4]
    gap.append(min((shapely.distance(p, g[i]) for p in parts), default=np.nan) * k[i])
isl["gap_m"] = np.round(gap)

bl = con.execute(rf"""select st_x(st_centroid(way)) x, st_y(st_centroid(way)) y, max(way_area) a, max(try_cast(regexp_extract(tags::varchar, 'building:levels"?\s*(?:=>|:|=)\s*"?([0-9.]+)', 1) as double)) lv
  from '{OSM}/planet_osm_polygon.parquet' p join bx on p.bbox.xmax>bx.x0 and p.bbox.xmin<bx.x1 and p.bbox.ymax>bx.y0 and p.bbox.ymin<bx.y1 where building is not null group by 1,2""").df()
bl["f"] = bl.a * bl.lv.fillna(1).clip(1, 60)
bp = shapely.points(bl.x, bl.y)
bt = STRtree(bp)
gt = STRtree(g)


def share(U):
    """面 U ごとに、島 i に入る割合。"""
    rows = []
    a, b = gt.query(U, predicate="intersects")
    for u in np.unique(a):
        ids = b[a == u]
        ar = np.array([shapely.area(shapely.intersection(U[u], g[i])) for i in ids])
        ids, ar = ids[ar > 50], ar[ar > 50]
        if not len(ids):
            continue
        near = shapely.union_all(g[ids])
        rest = shapely.area(shapely.difference(shapely.intersection(shapely.union_all([other[i] for i in ids]), U[u]), near))
        c = bt.query(U[u], predicate="contains")
        f = bl.f.to_numpy()[c]
        ins = np.array([f[shapely.contains(g[i], bp[c])].sum() for i in ids]) if len(c) else np.zeros(len(ids))
        tot = f[shapely.intersects(shapely.union_all([near.buffer(3), *[other[i] for i in ids]]), bp[c])].sum() if len(c) else 0
        for i, s, v in zip(ids, ar, ins):
            sh = v / max(tot, ins.sum()) if tot > 0 else s / (ar.sum() + rest)
            if rest < 100 and len(ids) == 1:
                sh = 1.0
            rows.append((u, i, sh, rest > 100 or len(ids) > 1))
    return pd.DataFrame(rows, columns=["u", "i", "sh", "cut"])


# 1. メッシュ
cen = con.execute(f"select KEY_CODE k, T001142001::int p from '{PUB}/estat-census-mesh-250m-2020/data/parquet/T001142.parquet' where try_cast(T001142001 as int)>0").df()
c = cen.k.str
d_ = lambda a, b: c[a:b].astype(int).to_numpy()
la = d_(0, 2) / 1.5 + d_(4, 5) / 12 + d_(6, 7) / 120
lo = d_(2, 4) + 100 + d_(5, 6) / 8 + d_(7, 8) / 80
for i, n in ((8, 2), (9, 4)):
    q = d_(i, i + 1) - 1
    la, lo = la + (q // 2) / 120 / n, lo + (q % 2) / 80 / n
x0, y0 = merc(lo, la); x1, y1 = merc(lo + 1 / 320, la + 1 / 480)
bx = shapely.box(x0, y0, x1, y1)
m = share(bx)
m["p"] = cen.p.to_numpy()[m.u]
isl["mesh2020"] = (m.p * m.sh).groupby(m.i).sum().reindex(isl.index).fillna(0).round(1)
isl["mesh_min"] = m[~m.cut].groupby("i").p.sum().reindex(isl.index).fillna(0)
isl["mesh_max"] = m.groupby("i").p.sum().reindex(isl.index).fillna(0)
# 建物ごとの人
qi, qb = STRtree(bx).query(bp, predicate="intersects")[::-1]
z = pd.DataFrame(dict(c=qi, b=qb)).drop_duplicates("b")
z["f"] = bl.f.to_numpy()[z.b]
z["pb"] = cen.p.to_numpy()[z.c] * z.f / z.groupby("c").f.transform("sum")
pb = np.zeros(len(bl)); pb[z.b] = z.pb
# 2. 町丁・字
tw = pd.read_parquet(NT / "towns.parquet")
pref = sorted({p for p in range(1, 48)})
bs = []
from pyproj import Transformer
tr = Transformer.from_crs(6668, 3857, always_xy=True)
hull = shapely.union_all(shapely.box(*boxes(g, 50).to_numpy().T))
for p in pref:
    d = pd.read_parquet(PUB / f"estat-boundary-2020/data/parquet/r2ka{p:02d}.parquet", columns=["KEY_CODE", "CITY_NAME", "S_NAME", "HCODE", "JINKO", "geometry"])
    d = d[pd.to_numeric(d.HCODE, errors="coerce") != 8154]  # 8154 は水面
    d["JINKO"] = pd.to_numeric(d.JINKO, errors="coerce").fillna(0)
    q = shapely.transform(shapely.from_wkb(d.geometry.to_numpy()), lambda c: np.c_[tr.transform(c[:, 0], c[:, 1])])
    m = shapely.intersects(hull, q)
    bs.append(d[m].drop(columns="geometry").assign(q=q[m]))
bs = pd.concat(bs)
bs = bs.groupby("KEY_CODE").agg({"CITY_NAME": "first", "S_NAME": "first", "JINKO": "sum", "q": lambda s: shapely.union_all(list(shapely.make_valid(np.array(list(s), dtype=object))))}).reset_index()
Q = np.array(bs.q.tolist(), dtype=object)
s = share(Q)
for n in s.index[s.cut]:
    u, i = int(s.u[n]), int(s.i[n])
    c = bt.query(Q[u], predicate="contains")
    v = pb[c][shapely.contains(g[i], bp[c])].sum() if len(c) else 0
    s.loc[n, "sh"] = v / max(pb[c].sum() if len(c) else 0, bs.JINKO.iloc[u], 1e-9)
s = s.join(bs.drop(columns="q"), on="u")
years = [2000, 2005, 2010, 2015, 2020]
tw = tw.dropna(subset=["key"]).drop_duplicates("key")
tw["key"] = tw.key.astype(str)
ky = tw.set_index("key")
probe = s.KEY_CODE.astype(str)
key = probe.where(probe.isin(ky.index), probe + "00")
key = key.where(key.isin(ky.index), probe.str[:9])
s["hit"] = key.isin(ky.index)
cols = {"n": 2025, **{f"n_{v}": v for v in years}, "o65": "o65_2025", "u15": "u15_2025"}
# 2020 年に 0 人の町丁・字が、名前でつないだ先で大きな値になる所は、広い大字の合計を拾っているので 0 にする
for c, n in cols.items():
    s[f"p{n}"] = ky[c].astype(float).reindex(key).to_numpy()
s["p2020b"] = s.JINKO.astype(float)
s.loc[(s.JINKO == 0) & (s.p2020 > 30), "sh"] = 0
print("つなげない町丁・字の 2020 年人口", s[~s.hit & (s.sh > .01)][["CITY_NAME", "S_NAME", "KEY_CODE", "JINKO", "sh"]].query("JINKO>0").to_string())
s.assign(name=isl["名前"].to_numpy()[s.i]).to_parquet(CACHE / "town_share.parquet")
for n in ["2020b", 2025, *years, "o65_2025", "u15_2025"]:
    isl[f"p{n}"] = (s[f"p{n}"].fillna(0) * s.sh).groupby(s.i).sum().reindex(isl.index).fillna(0).round(1)
miss = [";".join(str(v) for v in years[:-1] if (s[(s.i == i) & (s.p2020b * s.sh > 30)][f"p{v}"].isna()).any()) for i in isl.index]
isl["つなげない町がある年"] = miss  # その年の人口は、つなげた町だけの合計 (少なめの値)
isl = isl.drop(columns="p2020").rename(columns={"p2020b": "p2020"})
isl["wkb"] = shapely.to_wkb(g)
isl.drop(columns="g").to_parquet(CACHE / "islands_final.parquet")
o = isl.drop(columns=["g", "wkb"]).round({"area": 2})
o.sort_values(["判定", "p2025"], ascending=[True, False]).to_csv(HERE / "research/islands_population.csv", index=False)
print(o[o["判定"] != "out"].sort_values("p2025", ascending=False).drop(columns=["もとが海だった確認", "lon", "lat"]).head(75).to_string())
for j in ("in", "unknown", "out"):
    print(j, (o["判定"] == j).sum(), o[o["判定"] == j][["area", "p2020", "mesh2020", "p2025", "p2000"]].sum().round(1).to_dict())
