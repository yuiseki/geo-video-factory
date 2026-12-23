"""海岸線の輪を島に組み、2020 年の人口と、道の橋・トンネルのつながりを島ごとに付ける。

データ (どれも手元の抽出。OSM の公開サーバーには接続しない):
  - 海岸線: coastline-walk の <coast.geojsonseq> (作り方は projects/_ideas/coastline-walk/trial/measure_coast.py の冒頭)
  - 道と建物: osm-japan-src-2026-08 の planet_osm_line.parquet、planet_osm_polygon.parquet (2026-08-31、ODbL)
  - 人口: estat-census-mesh-250m-2020 の T001142.parquet (令和2年国勢調査 250 m メッシュ、JGD2011、人口総数)
方法:
  1. 海岸線をつなぎ、輪を面にする。OSM の海岸線が閉じた面 1 つを「陸の塊」とする。地図で堤防が海岸線に
     含まれている島は、隣の陸の塊と同じ面になる (この場合は 03 で名前から拾う)。
  2. 250 m メッシュが 1 つの面だけに触れるなら、人口を全部その面へ。2 つ以上に触れるなら、建物の数 (無ければ面積)
     で割る。面に触れないメッシュは、最も近い面へ。小さな島の人口は、按分のぶんだけ誤差が出る。
  3. 車の道、歩く道のうち、海岸線をまたぐ線と、橋・トンネルの線を取り出す。陸の頂点は面の番号に、海の上の頂点は
     座標そのものに置き換えて、同じ線の上の点をつなぐ (union-find)。同じ組になった面は、道でつながっている。
使い方 (リポジトリの根で):
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
    uv run --no-project --with 'duckdb>=1.5.5' --with shapely --with 'numpy<2' --with pandas --with pyarrow \
    python -I projects/_ideas/bridged-islands/trial/01_islands.py <coast.geojsonseq> <hf_published_dir> <cache_dir>
出力: <cache_dir>/islands.parquet (面、人口、面積、つながり)、<cache_dir>/alloc.parquet (メッシュと面の割り当て)、<cache_dir>/links.parquet (海をまたいだ線)
"""
import json
import sys
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
import shapely
from shapely import STRtree

COAST, PUB, CACHE = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
OSM = PUB / "osm-japan-src-2026-08/data/parquet"
R = 6378137.0
# planned (国道の海上区間など)、proposed、construction は、まだ無い道なので入れない
OK = "(" + ",".join(f"'{h}'" for h in "motorway trunk primary secondary tertiary motorway_link trunk_link primary_link secondary_link tertiary_link unclassified residential living_street service track road path footway steps cycleway bridleway pedestrian".split()) + ")"


def merc(c):
    return np.c_[np.radians(c[:, 0]) * R, R * np.log(np.tan(np.pi / 4 + np.radians(c[:, 1]) / 2))]


# 1. 面
lines, seen = [], set()
for s in open(COAST):
    f = json.loads(s.lstrip("\x1e"))
    if f["geometry"]["type"] != "LineString" or f["properties"]["@id"] in seen:
        continue
    seen.add(f["properties"]["@id"])
    lines.append(shapely.linestrings(merc(np.array(f["geometry"]["coordinates"]))))
m = shapely.line_merge(shapely.multilinestrings(lines))
parts = shapely.get_parts(m)
ring = shapely.is_closed(parts)
print("閉じた輪", int(ring.sum()), "閉じない線", int((~ring).sum()))
xy = [shapely.get_coordinates(p) for p in parts[ring]]
ccw = np.array([shapely.is_ccw(shapely.linearrings(c)) for c in xy])  # 陸は左: 反時計回りが陸
poly = shapely.make_valid(shapely.polygons([shapely.linearrings(c) for c, w in zip(xy, ccw) if w]))
print("陸の面", len(poly), "海の輪 (時計回り)", int((~ccw).sum()))
lat = np.degrees(2 * np.arctan(np.exp(shapely.get_y(shapely.centroid(poly)) / R)) - np.pi / 2)
lon = np.degrees(shapely.get_x(shapely.centroid(poly)) / R)
k = np.cos(np.radians(lat))
df = pd.DataFrame(dict(lon=lon, lat=lat, area_km2=shapely.area(poly) * k**2 / 1e6))


def split(g, i, n=200):
    """大きな面を、頂点が n 個以下になるまで半分に割る (検索を速くするため)。"""
    out, st = [], [g]
    while st:
        h = st.pop()
        if shapely.is_empty(h) or shapely.area(h) == 0:
            continue
        if shapely.get_num_coordinates(h) <= n:
            out.append(h); continue
        x0, y0, x1, y1 = shapely.bounds(h)
        if x1 - x0 > y1 - y0:
            m_ = (x0 + x1) / 2; bs = [(x0, y0, m_, y1), (m_, y0, x1, y1)]
        else:
            m_ = (y0 + y1) / 2; bs = [(x0, y0, x1, m_), (x0, m_, x1, y1)]
        st += [shapely.clip_by_rect(h, *q) for q in bs]
    return out, [i] * len(out)


pc, pid = [], []
for i, g in enumerate(poly):
    o, q = split(g, i); pc += o; pid += q
pc, pid = np.array(pc, dtype=object), np.array(pid)
ptree = STRtree(pc)
print("割った面", len(pc), flush=True)


def hits(g):
    """図形ごとに、触れる陸の面の番号 (重複なし)。"""
    a_, b_ = ptree.query(g, predicate="intersects")
    u = np.unique(np.c_[a_, pid[b_]], axis=0) if len(a_) else np.empty((0, 2), int)
    return u[:, 0], u[:, 1]


# 2. 人口
con = duckdb.connect()
con.execute("install spatial; load spatial; set memory_limit='2500MB'; set threads=2; set preserve_insertion_order=false")
con.execute(f"set temp_directory='{CACHE}/duck'")
cen = con.execute(f"select KEY_CODE k, T001142001::int p from '{PUB}/estat-census-mesh-250m-2020/data/parquet/T001142.parquet' where T001142001<>'*' and T001142001 is not null").df()
cen = cen[cen.p > 0].reset_index(drop=True)
print("人口の合計", int(cen.p.sum()))
s = cen.k.str
d = lambda a, b: s[a:b].astype(int).to_numpy()
la = d(0, 2) / 1.5 + d(4, 5) / 12 + d(6, 7) / 120
lo = d(2, 4) + 100 + d(5, 6) / 8 + d(7, 8) / 80
for i, n in ((8, 2), (9, 4)):
    q = d(i, i + 1) - 1
    la = la + (q // 2) / 120 / n
    lo = lo + (q % 2) / 80 / n
a = merc(np.c_[lo, la]); b = merc(np.c_[lo + 1 / 320, la + 1 / 480])
box = shapely.box(a[:, 0], a[:, 1], b[:, 0], b[:, 1])
qi, pi = hits(box)
cnt = np.bincount(qi, minlength=len(box))
pop = np.zeros(len(poly))
one = cnt[qi] == 1
np.add.at(pop, pi[one], cen.p.to_numpy()[qi[one]])
alloc = [pd.DataFrame(dict(c=qi[one], poly=pi[one], p=cen.p.to_numpy()[qi[one]].astype(float)))]  # メッシュ別の割り当て (04 で 2000 年に使う)
none = np.flatnonzero(cnt == 0)
nz = ptree.query_nearest(box[none], all_matches=False)
np.add.at(pop, pid[nz[1]], cen.p.to_numpy()[none][nz[0]])
print("面に触れないメッシュの人口", int(cen.p.to_numpy()[none].sum()))
mi = np.unique(qi[~one])
con.register("cells", pd.DataFrame(dict(c=mi, x0=a[mi, 0], y0=a[mi, 1], x1=b[mi, 0], y1=b[mi, 1], gx=np.floor(a[mi, 0] / 400).astype(int), gy=np.floor(a[mi, 1] / 400).astype(int))))
bl = con.execute(f"""with b as (select (bbox.xmin+bbox.xmax)/2 x,(bbox.ymin+bbox.ymax)/2 y from '{OSM}/planet_osm_polygon.parquet' where building is not null),
 g as (select c.*, gx+dx ggx, gy+dy ggy from cells c, (values(0),(1)) a(dx), (values(0),(1)) b(dy))
 select c,x,y from b join g on floor(b.x/400)::int=g.ggx and floor(b.y/400)::int=g.ggy where x>=x0 and x<x1 and y>=y0 and y<y1""").df()
print("またがるメッシュ", len(mi), "その中の建物", len(bl))
bi, bp = hits(shapely.points(bl.x, bl.y))
w = pd.Series(1.0, index=pd.MultiIndex.from_arrays([bl.c.to_numpy()[bi], bp])).groupby(level=[0, 1]).sum()
hasb = set(w.index.get_level_values(0))
for c, g in pd.Series(pi[~one]).groupby(qi[~one]):
    P = cen.p.iat[c]
    if c in hasb:
        ww = w.loc[c]; ids = ww.index.to_numpy(); v = ww.to_numpy()
    else:
        ids = g.to_numpy(); v = np.array([shapely.area(shapely.intersection(pc[(q := ptree.query(box[c]))[pid[q] == i]], box[c])).sum() for i in ids])
        v = v if v.sum() > 0 else np.ones(len(ids))
    np.add.at(pop, ids, P * v / v.sum())
    alloc.append(pd.DataFrame(dict(c=c, poly=ids, p=P * v / v.sum())))
df["pop"] = pop
alloc = pd.concat(alloc); alloc["k"] = cen.k.to_numpy()[alloc.c]
alloc[["k", "poly", "p"]].to_parquet(CACHE / "alloc.parquet")
print("割り当てた人口", round(pop.sum()))

# 3. 道
hw = con.execute(f"""select osm_id, highway, name, ref, bridge, tunnel, st_aswkb(way) w from '{OSM}/planet_osm_line.parquet'
  where highway is not null and osm_id>0 and highway in {OK} and (bridge is not null or tunnel is not null)""").df()
print("橋・トンネル", len(hw))
segs = []
for r in shapely.get_exterior_ring(shapely.get_parts(poly)[shapely.get_type_id(shapely.get_parts(poly)) == 3]):
    c = shapely.get_coordinates(r)
    segs += [shapely.linestrings(c[i:i + 41]) for i in range(0, len(c) - 1, 40)]
ct = STRtree(segs)
cell = np.unique(np.concatenate([np.floor(shapely.get_coordinates(x)[::3] / 300).astype(np.int64) for x in segs]), axis=0)
nb = np.unique(np.concatenate([cell + [i, j] for i in (-1, 0, 1) for j in (-1, 0, 1)]), axis=0)
con.register("cc", pd.DataFrame(nb, columns=["cx", "cy"]))
near = con.execute(f"""with h as (select osm_id, highway, name, ref, bridge, tunnel, way, floor((bbox.xmin+bbox.xmax)/600)::bigint cx, floor((bbox.ymin+bbox.ymax)/600)::bigint cy, greatest(bbox.xmax-bbox.xmin,bbox.ymax-bbox.ymin) len
   from '{OSM}/planet_osm_line.parquet' where highway is not null and osm_id>0 and highway in {OK} and bridge is null and tunnel is null)
 select osm_id, highway, name, ref, bridge, tunnel, st_aswkb(way) w from h where len>300 or exists(select 1 from cc where cc.cx=h.cx and cc.cy=h.cy)""")
FOOT = {"path", "footway", "steps", "cycleway", "bridleway", "pedestrian", "corridor", "via_ferrata"}
parent = {}


def find(x):
    while parent.setdefault(x, x) != x:
        parent[x] = parent[parent[x]]; x = parent[x]
    return x


keep = []


def take(t, force):
    g = shapely.from_wkb(np.array([bytes(v) for v in t.w], dtype=object))
    hit = np.unique(ct.query(g, predicate="intersects")[0])
    if force:
        hit = np.arange(len(g))
    for i in hit:
        r = t.iloc[i]
        c = shapely.get_coordinates(g[i])
        keep.append((r.osm_id, r.highway, r["name"], r.ref, r.bridge, r.tunnel, c))


take(hw, True); print("橋を読んだ", len(keep), flush=True)
while len(t := near.fetch_df_chunk(20)):
    take(t, False)
print("候補の線", len(keep), flush=True)
allc = np.concatenate([x[6] for x in keep]); off = np.cumsum([0] + [len(x[6]) for x in keep])
lab = np.full(len(allc), -1)
vi, vp = hits(shapely.points(allc)); lab[vi] = vp
key = np.round(allc * 100).astype(np.int64)
links = []
for mode in ("car", "any"):
    parent.clear()
    for j, x in enumerate(keep):
        if mode == "car" and x[1] in FOOT:
            continue
        s_ = slice(off[j], off[j + 1])
        nodes = [int(l) if l >= 0 else tuple(q) for l, q in zip(lab[s_], key[s_])]
        n0 = find(nodes[0])
        for n in nodes[1:]:
            parent[find(n)] = find(n0)
        if mode == "any" and len({*nodes}) > 1:
            links.append((x[0], x[1], x[2], x[3], x[4], x[5], sorted({n for n in nodes if isinstance(n, int)}), str(find(nodes[0])), shapely.to_wkb(shapely.linestrings(x[6]))))
    roots = [find(i) for i in range(len(poly))]
    df["comp_" + mode] = pd.factorize(pd.Series([str(r) for r in roots]))[0]
df["wkb"] = shapely.to_wkb(poly)
df.to_parquet(CACHE / "islands.parquet")
pd.DataFrame(links, columns="osm_id highway name ref bridge tunnel polys comp wkb".split()).to_parquet(CACHE / "links.parquet")
big = df.sort_values("area_km2", ascending=False).head(12)
print(big.drop(columns="wkb").to_string())
