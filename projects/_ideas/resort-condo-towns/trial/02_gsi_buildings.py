"""国土地理院ベクトルタイル (最適化ベクトルタイル optimal_bvmap-v1) の建物を、町ごとに同じ決まりで数える (物差し D)。

コード: 3102 堅ろう建物、3103 高層建物 (高さ 60 m 以上)。ホテル、学校、住むためのマンションも入る。
方法: 町を覆うズーム 14 のタイルを 1 枚ずつ順に取り (間を 0.05 秒空ける)、タイルの境で切れた図形をつなぎ、
    代表点が町の中にある建物を数える。1 枚が取れなかったら、404 以外は止まる。
出典: 国土地理院最適化ベクトルタイル (地理院タイル、国土地理院コンテンツ利用規約、出典の表示)。町の境は手元の jp-admin-2026-09。
実行 (リポジトリの根で。ADMIN は municipalities.parquet のパス):
    systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
      uv run --no-project --with mapbox-vector-tile --with shapely --with duckdb python -I \
      projects/_ideas/resort-condo-towns/trial/02_gsi_buildings.py ADMIN
出力: tmp/.cache/resort-condo-towns/buildings/<町>.geojson、research/gsi-buildings.csv
"""
import csv, json, math, sys, time, urllib.error, urllib.request
from pathlib import Path

import duckdb
import mapbox_vector_tile
from shapely import from_wkb, STRtree
from shapely.geometry import box, mapping, shape
from shapely.ops import transform, unary_union

HERE = Path(__file__).resolve().parent
CACHE = HERE.parents[3] / "tmp/.cache/resort-condo-towns"
NAMES = ["湯沢町", "熱海市", "草津町", "箱根町", "白浜町", "伊東市", "山中湖村", "軽井沢町", "那須町"]
PREF = {"白浜町": "和歌山県"}
Z, N = 14, 2**14
(CACHE / "tiles").mkdir(exist_ok=True); (CACHE / "buildings").mkdir(exist_ok=True)


def tile(x, y):
    p = CACHE / "tiles" / f"{Z}-{x}-{y}.pbf"
    if not p.exists():
        try:
            data = urllib.request.urlopen(f"https://cyberjapandata.gsi.go.jp/xyz/optimal_bvmap-v1/{Z}/{x}/{y}.pbf", timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code != 404: raise
            data = b""
        p.write_bytes(data); time.sleep(0.05)
    return p.read_bytes()


def ty(lat): return (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * N
def lonlat(X, Y): return X / N * 360 - 180, math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * Y / N))))


con, rows = duckdb.connect(), []
for name in NAMES:
    g, pop, hh = con.execute("select geometry, population, households from read_parquet(?) where name=? and pref like ?", [sys.argv[1], name, PREF.get(name, "%")]).fetchone()
    town = from_wkb(bytes(g)); a, b, c, d = town.bounds
    parts = {3102: [], 3103: []}
    for x in range(int((a + 180) / 360 * N), int((c + 180) / 360 * N) + 1):
        for y in range(int(ty(d)), int(ty(b)) + 1):
            w = box(*lonlat(x, y + 1), *lonlat(x + 1, y))
            if not w.intersects(town): continue
            raw = tile(x, y)
            if not raw: continue
            layer = mapbox_vector_tile.decode(raw, default_options={"y_coord_down": True}).get("BldA")
            for f in (layer or {}).get("features", []):
                k = f["properties"].get("vt_code")
                if k in parts:
                    e = layer["extent"]
                    s = transform(lambda X, Y: tuple(zip(*[lonlat(x + p / e, y + q / e) for p, q in zip(X, Y)])), shape(f["geometry"]))
                    parts[k].append(s.buffer(1e-6))
    feats, cnt = [], {}
    for k, ps in parts.items():
        u = unary_union(ps); gs = [] if u.is_empty else list(getattr(u, "geoms", [u]))
        gs = [s for s in gs if s.representative_point().within(town)]
        m2 = [s.area * 111320**2 * math.cos(math.radians(s.centroid.y)) for s in gs]
        cnt[k] = (len(gs), sum(1 for m in m2 if m >= 600))
        feats += [{"type": "Feature", "properties": {"code": k, "m2": round(m)}, "geometry": mapping(s)} for s, m in zip(gs, m2)]
    (CACHE / "buildings" / f"{name}.geojson").write_text(json.dumps({"type": "FeatureCollection", "features": feats}))
    rows.append([name, pop, hh, cnt[3102][0], cnt[3102][1], cnt[3103][0]]); print(rows[-1], flush=True)
with open(HERE.parent / "research/gsi-buildings.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow(["町", "人口2020", "世帯2020", "堅ろう建物", "うち600m2以上", "高層建物60m以上"]); w.writerows(rows)
