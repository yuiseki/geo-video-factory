"""島ごとに、人口 (2020 年と 2025 年)、広さ、家並みの広さ、いちばん人の多い 250 m の升を出し、3 つの物差しで並べる。

入力 (どれも手元の物と、国土地理院のタイル):
  <bridged_cache>  bridged-islands の trial/01 から 04 の出力 (islands、natural、alloc の parquet)。島の形は OpenStreetMap (ODbL)、人口は令和2年国勢調査 250 m メッシュ
  <terrain>        islands-now-uninhabited の trial/02_terrain.py の出力 terrain.parquet (標高タイル)
  <pub>            estat-boundary-2020 と estat-census-mesh-250m-2020 の置き場 (CC BY 4.0)
  <census25>       令和7年国勢調査 小地域集計 第1-1表 (基本単位区) の県ごとの CSV
  建物             国土地理院 最適化ベクトルタイル optimal_bvmap-v1 の BldA (ズーム 16、1 枚ずつ順に取る。広さ 25 km2 以下の島だけ)
方法:
  2020 年の人口は、町丁の境界の中心が島に入り、重なりが 9 割以上の町丁だけで島の全部を説明できるときは町丁の合計、
  そうでないときは 250 m メッシュの按分の値。2025 年は、島にかかる町丁の 2025/2020 の比を掛ける。
  家並みは、建物を 20 m 太らせてつなぎ、20 m 細らせ、島の面で切り、1 ha 未満を捨てた面。
使い方 (リポジトリの根で):
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
    uv run --no-project --with mapbox-vector-tile --with shapely --with 'numpy<2' --with pandas --with pyarrow --with duckdb \
    python -I projects/_ideas/most-crowded-islands/trial/01_density.py <bridged_cache> <terrain> <pub> <census25> <cache_dir>
出力: <cache_dir>/rank.parquet、<cache_dir>/built.parquet (家並みの面)
"""
import csv, gzip, sys, time, urllib.error, urllib.request
from pathlib import Path
import duckdb, mapbox_vector_tile, numpy as np, pandas as pd, shapely

BR, TER, PUB, C25, CACHE = map(Path, sys.argv[1:6])
R = 20037508.342789244
Z = 16  # 14 と 15 では大きな建物しか入っていない
W = 2 * R / 2 ** Z


def tile(x, y):
    p = CACHE / f"bv/{x}_{y}.pbf"
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        for i in range(6):
            try:
                b = urllib.request.urlopen(f"https://cyberjapandata.gsi.go.jp/xyz/optimal_bvmap-v1/{Z}/{x}/{y}.pbf", timeout=30).read()
                break
            except urllib.error.HTTPError as e:
                if e.code != 404:
                    raise
                b = b""
                break
            except OSError:  # 接続が切れたら、間を空けてやり直す
                if i == 5:
                    raise
                time.sleep(10 * (i + 1))
        p.write_bytes(b)
        time.sleep(.1)
    b = p.read_bytes()
    if b[:2] == b"\x1f\x8b":
        b = gzip.decompress(b)
    if not b:
        return []
    lay = mapbox_vector_tile.decode(b, default_options={"y_coord_down": True}).get("BldA")
    if not lay:
        return []
    k = W / lay["extent"]
    out = []
    for f in lay["features"]:
        g = shapely.geometry.shape(f["geometry"])
        out.append(shapely.transform(g, lambda c: np.c_[x * W - R + c[:, 0] * k, R - y * W - c[:, 1] * k]))
    return out


def buildings(g):
    x0, y0, x1, y1 = g.bounds
    b = []
    for x in range(int((x0 + R) // W), int((x1 + R) // W) + 1):
        for y in range(int((R - y1) // W), int((R - y0) // W) + 1):
            if shapely.intersects(g, shapely.box(x * W - R, R - (y + 1) * W, (x + 1) * W - R, R - y * W)):
                b += tile(x, y)
    b = np.array([shapely.make_valid(q) for q in b], dtype=object)
    return b[shapely.intersects(b, g)] if len(b) else b


def built(g, lat):
    """家並みの面、家並みの km2、建物が覆う km2。Web メルカトルの長さは 1/cos(緯度) 倍なので直す。"""
    s = 1 / np.cos(np.radians(lat))
    b = buildings(g)
    if not len(b):
        return None, 0., 0., 0
    u = shapely.intersection(shapely.union_all(b), g)
    h = shapely.intersection(shapely.buffer(shapely.buffer(u, 20 * s), -20 * s), g)
    q = [a for a in shapely.get_parts(h) if a.area / s ** 2 >= 1e4]
    h = shapely.union_all(q) if q else shapely.Polygon()
    return h, h.area / s ** 2 / 1e6, u.area / s ** 2 / 1e6, len(b)


if __name__ == "__main__":
    n = pd.read_parquet(BR / "natural.parquet").merge(pd.read_parquet(TER)[["poly", "top_m", "flat_share", "flat_km2"]], on="poly", how="left")
    n = n[n["pop"] >= 80].copy()
    n["g"] = shapely.from_wkb(pd.read_parquet(BR / "islands.parquet", columns=["wkb"]).wkb.loc[n.poly].values)
    # 町丁
    con = duckdb.connect()
    t = con.execute(f"select KEY_CODE k, any_value(CITY_NAME||coalesce(S_NAME,'')) nm, max(try_cast(JINKO as int)) j, list(geometry) g from read_parquet('{PUB}/estat-boundary-2020/data/parquet/r2ka*.parquet') where HCODE='8101' group by 1").df()
    p25 = {}
    for f in sorted(C25.glob("*.csv")):
        for r in csv.reader(open(f, encoding="cp932", errors="replace")):
            if len(r) > 12 and len(r[1]) == 5 and r[1].isdigit() and r[2] != "-":
                v = 0 if r[10] in ("-", "", "X") else int(r[10].replace(",", ""))
                for m in (4, 6):
                    p25[r[1] + r[2][:m]] = p25.get(r[1] + r[2][:m], 0) + v
    def m3857(a):
        return shapely.transform(a, lambda c: np.c_[c[:, 0] * R / 180, np.log(np.tan(np.pi / 4 + np.radians(c[:, 1]) / 2)) * R / np.pi])
    t["g"] = [shapely.make_valid(m3857(shapely.union_all(shapely.from_wkb([bytes(b) for b in a])))) for a in t.g]
    t["ar"] = shapely.area(t.g.values)
    tree = shapely.STRtree(t.g.values)
    al = pd.read_parquet(BR / "alloc.parquet")
    top = al.sort_values("p", ascending=False).groupby("poly").first()
    rows, polys = [], []
    for r in n.itertuples():
        q = t.iloc[tree.query(r.g, predicate="intersects")].copy()
        q["sh"] = shapely.area(shapely.intersection(q.g.values, r.g)) / q.ar
        q = q[q.sh > .02]
        full = (q[q.j > 0].sh > .9).all() and len(q)
        a = float(q.j.fillna(0).sum()) if full else np.nan
        k25 = q.k.map(p25)
        w = q.sh * q.j.fillna(0)
        w25 = q.sh * k25
        ratio = w25.sum() / w.sum() if w.sum() and not k25[q.j > 0].isna().any() else np.nan
        h, hk, bk, nb = built(r.g, r.lat) if r.area_km2 <= 25 else (None, np.nan, np.nan, 0)
        rows.append(dict(poly=r.poly, name=r.name, muni=r.muni, lon=r.lon, lat=r.lat, area_km2=r.area_km2, bridged=r.car, mesh2020=r.pop, town2020=a, ratio25=ratio, pop2000=r.pop2000,
                         built_km2=hk, roof_km2=bk, nb=nb, max250=top.p.get(r.poly, np.nan), max250_k=top.k.get(r.poly), gap_km=r.gap_km, hop_km=r.hop_km, flat_share=r.flat_share, flat_km2=r.flat_km2, top_m=r.top_m, towns=" ".join(q.nm)[:60]))
        polys.append(shapely.to_wkb(h) if h is not None else None)
        print(r.name, r.muni, round(r.pop), a, hk, nb, flush=True)
    d = pd.DataFrame(rows)
    d.to_parquet(CACHE / "rank.parquet")
    pd.DataFrame(dict(poly=d.poly, wkb=polys)).to_parquet(CACHE / "built.parquet")
