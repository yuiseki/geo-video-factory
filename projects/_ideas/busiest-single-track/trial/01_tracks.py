"""N02-25 の線路を 100 m おきに調べ、OSM の本線の数から単線かどうかを分ける。

手順 (リポジトリの根で実行。shapely 2、numpy、pandas が要る):
  1. 国土数値情報 N02-25 (CC BY 4.0) を展開し tmp/.cache/busiest-single-track/n02/ に置く
  2. OSM の日本の抽出 (2026-08-31、ODbL) から線路を抜く
       osmium tags-filter japan-260831.osm.pbf w/railway -o rail.osm.pbf ; osmium export -f geojsonseq rail.osm.pbf -o rail.geojsonl
     を tmp/.cache/busiest-single-track/rail.geojsonl に置く
  3. systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- python3 01_tracks.py
分け方: 線路に直角な片側 60 m の線を引き、同じ路線名の本線 (側線、渡り線、車庫線は除く) が何本横切るかを数える。
名前の無い本線が 20 m 以内に並ぶときは、同じ路線の線路として足す。
60 m に 1 本だけで、600 m 以内に同じ名前の並ぶ線があれば wide=1 (上下線が離れた複線かもしれない) の印を付ける。
出力: tmp/.cache/busiest-single-track/samples.parquet
"""
import json, re, unicodedata, collections
import numpy as np, pandas as pd, shapely
from shapely import STRtree
C = "tmp/.cache/busiest-single-track/"
LIVE = {"rail", "light_rail", "subway", "tram", "monorail", "narrow_gauge"}
R = 6378137.0

def merc(c):
    c = np.asarray(c, float)[:, :2]
    return np.c_[np.radians(c[:, 0]) * R, R * np.log(np.tan(np.pi / 4 + np.radians(c[:, 1]) / 2))]

def norm(s):
    s = unicodedata.normalize("NFKC", s or "")
    s = re.sub(r"\(.*?\)|\s|JR|鉄道|電鉄|電気|[・･]", "", s)
    return s.replace("本線", "線").replace("ヶ", "ケ")

osm, names, tr, lay = [], [], [], []
for l in open(C + "rail.geojsonl"):
    f = json.loads(l.strip("\x1e")); p = f["properties"]
    if p.get("railway") not in LIVE or p.get("service") or f["geometry"]["type"] != "LineString": continue
    if p.get("usage") in ("industrial", "military"): continue
    lay.append(str(p.get("layer") or "0")); osm.append(shapely.linestrings(merc(f["geometry"]["coordinates"])))
    names.append(norm(p.get("name"))); tr.append(2 if str(p.get("tracks")) in ("2", "3", "4") else 1)
osm = np.array(osm); names = np.array(names); tr = np.array(tr); lay = np.array(lay); tree = STRtree(osm)
print("OSM の本線", len(osm))

d = json.load(open(C + "n02/N02-25_RailroadSection.geojson"))
S, seen = [], set()
for f in d["features"]:
    p = f["properties"]; g = f["geometry"]
    for c in ([g["coordinates"]] if g["type"] == "LineString" else g["coordinates"]):
        k = (p["N02_003"], p["N02_004"], min(tuple(map(tuple, c)), tuple(map(tuple, c[::-1]))))
        if k in seen: continue
        seen.add(k)
        m = merc(c); ln = shapely.linestrings(m)
        lat = np.mean([q[1] for q in c]); s = np.cos(np.radians(lat)); L = ln.length * s
        if L <= 0: continue
        n = max(1, round(L / 100)); t = (np.arange(n) + .5) / n
        a = shapely.get_coordinates(shapely.line_interpolate_point(ln, np.clip(t - .02 / n * 10, 0, 1), normalized=True))
        b = shapely.get_coordinates(shapely.line_interpolate_point(ln, np.clip(t + .02 / n * 10, 0, 1), normalized=True))
        xy = shapely.get_coordinates(shapely.line_interpolate_point(ln, t, normalized=True))
        fid = len(seen)
        for i in range(n):
            v = b[i] - a[i]; h = np.hypot(*v)
            if h == 0: v = m[-1] - m[0]; h = np.hypot(*v) or 1
            S.append((p["N02_003"], p["N02_004"], p["N02_001"], p["N02_002"], fid, i, L / n, xy[i, 0], xy[i, 1], v[0] / h, v[1] / h, s))
S = pd.DataFrame(S, columns="line op k1 k2 fid i len x y ux uy s".split()); print("調べる点", len(S), "延長", S.len.sum() / 1000)

PAIR = {norm(a): norm(b) for a, b in [("相鉄新横浜線", "東急新横浜線"), ("東急新横浜線", "相鉄新横浜線"), ("榛名トンネル", "上越新幹線"),
        ("あおなみ線", "名古屋臨海高速鉄道西名古屋港線 (あおなみ線)"), ("横浜シーサイドライン", "横浜シーサイドライン 金沢シーサイドライン")]}

def perp(h):
    w = h / S.s.values; nx, ny = -S.uy.values, S.ux.values
    return shapely.linestrings(np.stack([np.c_[S.x - nx * w, S.y - ny * w], np.c_[S.x + nx * w, S.y + ny * w]], 1))

def cross(h):
    P = perp(h); q, o = tree.query(P, predicate="intersects")
    pt = shapely.get_coordinates(shapely.centroid(shapely.intersection(P[q], osm[o])))
    off = ((pt[:, 0] - S.x.values[q]) * -S.uy.values[q] + (pt[:, 1] - S.y.values[q]) * S.ux.values[q]) * S.s.values[q]
    df = pd.DataFrame(dict(q=q, o=o, off=off)); df["name"] = names[o]; df["tr"] = tr[o]; df["lay"] = lay[o]
    return df

key = np.array([norm(x) for x in S.line])
near = cross(60); near["key"] = key[near.q]
near["hit"] = [bool(k) and (k in n or (len(n) > 2 and n in k)) for k, n in zip(near.key, near.name)]
cnt = np.zeros(len(S), int); how = np.array(["none"] * len(S), dtype=object); nm = np.array([""] * len(S), dtype=object)
for q, g in near.groupby("q"):
    h = g[g.hit]
    if len(h): how[q] = "name"
    else:
        j = g.off.abs().idxmin(); h = g[g.name == g.name[j]]; how[q] = "near"
    o0 = h.off.iloc[h.off.abs().argmin()]  # 名前の無い本線と、上下で名前の違う本線 (相鉄と東急の新横浜線など) も、20 m 以内なら足す
    e = g[(~g.index.isin(h.index)) & ((g.name == "") | g.name.map(lambda v: PAIR.get(v) in set(h.name))) & ((g.off - o0).abs() < 20)]
    h = pd.concat([h, e]); u = h.assign(r=(h.off / 1.0).round()).sort_values("off")
    n = 1 + int(((np.diff(u.off.values) > 1.0) | (u["lay"].values[1:] != u["lay"].values[:-1])).sum())
    cnt[q] = max(n, h.tr.max()); nm[q] = h.name.iloc[0]
S["n"] = cnt; S["how"] = how; S["osm"] = nm
one = np.zeros(len(S), int); far = cross(600); far = far[far.off.abs() > 60]
for q, n in zip(far.q.values, far.name.values):
    if cnt[q] == 1 and n and n == nm[q]: one[q] = 1
S["wide"] = one
S.to_parquet(C + "samples.parquet")
print(S.groupby("how").len.sum() / 1000); print(S.groupby("n").len.sum() / 1000); print("wide", S[S.wide == 1].len.sum() / 1000)
