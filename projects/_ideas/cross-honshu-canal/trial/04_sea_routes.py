"""運河があった場合と、関門海峡、津軽海峡を回る場合の、航路の長さと時間を比べる。

海の道: Natural Earth 10m (パブリックドメイン) の陸地を約 1 km の格子に塗り、陸から約 3 km 離れた海を優先して、いちばん短い道を探す。
  見通せる点どうしは直線にまとめ直し、球面の距離で測る。関門、来島、明石の 3 つの海峡は狭いので、格子の陸を手で開ける。
  実際の航路の決まり (分離通航、水深、潮) は入れていない。参考値で、実務の航海距離ではない。
検算: 田邊朔郎 (1933) の 羅津から門司 508 海里、門司から大阪 250 海里、羅津から敦賀 482 海里。
運河の長さと時間:
  阪敦 (1933 年の計画): 155 km、田邊の計算の 11 から 12 時間 (閘門 13 か所で 4.5 時間を含む)
  中部 (1960 年代の計画): 揖斐川の河口から敦賀まで 108 km (二次資料)、片道は最短 13 時間 (滋賀県立公文書館)
船の速さ: 12 ノットと 17 ノット (田邊と同じ)。港の中の待ち時間は、どの道にも入れていない。
実行: systemd-run の囲みで、uv run --no-project --with scikit-image --with scipy --with pillow --with shapely --with pyarrow python -I .../04_sea_routes.py <natural-earth の ne_10m_land.parquet>
"""
import csv, json, math, sys
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import distance_transform_edt
from skimage.graph import MCP_Geometric
import shapely, pyarrow.parquet as pq

HERE = Path(__file__).resolve().parent
LAND = Path(sys.argv[1])  # natural-earth の ne_10m_land.parquet
LON0, LON1, LAT0, LAT1, D = 127.5, 143.5, 30.5, 43.8, 0.01
W, H = round((LON1 - LON0) / D), round((LAT1 - LAT0) / D)
px = lambda lon, lat: ((lon - LON0) / D, (LAT1 - lat) / D)
img = Image.new("1", (W, H)); dr = ImageDraw.Draw(img)
box = shapely.box(LON0 - 1, LAT0 - 1, LON1 + 1, LAT1 + 1)
for f in [LAND, LAND.with_name("ne_10m_minor_islands.parquet")]:
    t = pq.read_table(f)
    col = [c for c in t.column_names if c.startswith("geom")][0]
    for g in shapely.from_wkb(t[col].to_pylist()):
        g = shapely.intersection(shapely.make_valid(g), box)
        for p in getattr(g, "geoms", [g]):
            if p.geom_type == "Polygon" and not p.is_empty:
                dr.polygon([px(*c[:2]) for c in p.exterior.coords], fill=1)
                for h in p.interiors:
                    dr.polygon([px(*c[:2]) for c in h.coords], fill=0)
# 狭い海峡を開ける (関門、来島、明石。鳴門は開けない)
for line in ([(130.86, 33.99), (130.90, 33.935), (130.945, 33.945), (130.965, 33.965), (131.03, 33.98)], [(132.93, 34.16), (132.985, 34.12), (133.02, 34.10)], [(134.95, 34.60), (135.05, 34.62)]):
    dr.line([px(*c) for c in line], fill=0, width=3)
land = np.array(img)
lat = np.radians(LAT1 - (np.arange(H) + .5) * D)
away = distance_transform_edt(~land)
cost = np.where(land, -1, np.where(away < 3, 1.6, 1.0)).astype(float)
km = lambda a, b: 6371.0 * 2 * math.asin(math.sqrt(math.sin(math.radians(b[1] - a[1]) / 2) ** 2 + math.cos(math.radians(a[1])) * math.cos(math.radians(b[1])) * math.sin(math.radians(b[0] - a[0]) / 2) ** 2))
P = {"名古屋港の外": (136.80, 34.98), "大阪港の外": (135.38, 34.63), "敦賀港の外": (136.05, 35.69), "新潟港の外": (139.07, 37.97), "門司": (130.945, 33.945),
     "羅津の近く": (130.30, 42.17), "釜山": (129.08, 35.06), "津軽海峡": (140.45, 41.35), "揖斐川の河口": (136.74, 35.02), "秋田港の外": (140.02, 39.76), "東京湾の口": (139.75, 35.15)}
pts = {}
sea = np.argwhere(cost > 0)
for k, c in P.items():
    x, y = px(*c)
    i = np.argmin((sea[:, 1] + .5 - x) ** 2 + (sea[:, 0] + .5 - y) ** 2)
    pts[k] = tuple(int(v) for v in sea[i])
ll = lambda rc: (LON0 + (rc[1] + .5) * D, LAT1 - (rc[0] + .5) * D)


def clear(a, b):
    n = int(max(abs(a[0] - b[0]), abs(a[1] - b[1])) * 2) + 1
    r = np.linspace(a[0], b[0], n).round().astype(int); c = np.linspace(a[1], b[1], n).round().astype(int)
    return bool((cost[r, c] == 1).all())


memo = {}
def leg(a, b):
    if (a, b) in memo: return memo[a, b]
    # 東西の 1 目盛りは南北より短いので、中央の緯度の cos を掛ける
    m = MCP_Geometric(cost, sampling=(1.0, math.cos(math.radians(36.5))))
    m.find_costs([pts[a]], [pts[b]])
    p = m.traceback(pts[b])
    out = [p[0]]; i = 0
    while i < len(p) - 1:
        lo, j = i + 1, len(p) - 1
        while j > lo and not clear(p[i], p[j]): j -= max(1, (j - lo) // 12)
        out.append(p[j]); i = j
    q = [ll(v) for v in out]
    memo[a, b] = (sum(km(u, v) for u, v in zip(q, q[1:])), q)
    return memo[a, b]


route = lambda *s: (sum(leg(a, b)[0] for a, b in zip(s, s[1:])), [leg(a, b)[1] for a, b in zip(s, s[1:])])
print("検算 (海里)")
for a, b, want in (("羅津の近く", "門司", 508), ("門司", "大阪港の外", 250), ("羅津の近く", "敦賀港の外", 482)):
    print(f"  {a} から {b}: {leg(a, b)[0]/1.852:.0f} (田邊 {want})")
HAN, CHU = ("阪敦", 155, 11.5), ("中部", 108, 13)
rows, lines = [], {}
for a, b, canal, near in (("名古屋港の外", "敦賀港の外", CHU, "揖斐川の河口"), ("大阪港の外", "敦賀港の外", HAN, "大阪港の外"), ("大阪港の外", "新潟港の外", HAN, "大阪港の外"),
                          ("名古屋港の外", "新潟港の外", CHU, "揖斐川の河口"), ("大阪港の外", "秋田港の外", HAN, "大阪港の外"), ("大阪港の外", "羅津の近く", HAN, "大阪港の外"), ("大阪港の外", "釜山", HAN, "大阪港の外"), ("名古屋港の外", "釜山", CHU, "揖斐川の河口"), ("東京湾の口", "新潟港の外", CHU, "揖斐川の河口")):
    w = route(a, "門司", b); e = route(a, "津軽海峡", b)
    s1 = leg(a, near)[0] if a != near else 0; s2 = leg("敦賀港の外", b)[0] if b != "敦賀港の外" else 0
    r = dict(出発=a, 到着=b, 関門まわりkm=round(w[0]), 津軽まわりkm=round(e[0]), 運河=canal[0], 運河経由km=round(s1 + s2 + canal[1]))
    best = min(w[0], e[0]); r["短くなるkm"] = round(best - s1 - s2 - canal[1])
    for kn in (12, 17):
        v = kn * 1.852; r[f"海まわり{kn}ノットh"] = round(best / v, 1); r[f"運河経由{kn}ノットh"] = round((s1 + s2) / v + canal[2], 1)
    rows.append(r); lines[a + "|" + b] = dict(関門=w[1], 津軽=e[1], 運河の後=leg("敦賀港の外", b)[1] if b != "敦賀港の外" else [])
    print(r)
with open(HERE / "out/sea_routes.csv", "w") as f:
    o = csv.DictWriter(f, rows[0]); o.writeheader(); o.writerows(rows)
json.dump(lines, open(HERE / "out/sea_routes.json", "w"), ensure_ascii=False)
