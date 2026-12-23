"""代表の街の地下の歩道を、同じ縮尺で並べる。

手順 (全国の OSM の抽出から街区だけを切り出し、GeoJSON の行にする):
  osmium extract -s complete_ways -p all.geojson -o all.osm.pbf japan.osm.pbf
  osmium export all.osm.pbf -f geojsonseq -x print_record_separator=false -u type_id -o all.geojsonseq
  python3 trial/04_shapes.py all.geojsonseq
  all.geojson は、下の P の窓を含む四角を 1 つの MultiPolygon にまとめた物

描き方: 線は、歩く道 (footway、pedestrian、corridor、steps、path) のうち、layer か level が負か、
tunnel=yes か、location=underground の物。店の区画の面は OSM にほとんど無いので描けない。
駅の改札の中や、店の無い地下の歩道も混ざる。右下の四角は、窓の中の地下街の延べ面積の合計を同じ縮尺で描いた物。
"""
import sys, json, math, csv, pathlib
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
H = pathlib.Path(__file__).parent; plt.rcParams["font.family"] = "Noto Sans CJK JP"
W = 640
P = [("札幌", 141.3525, 43.0613), ("東京駅の八重洲口", 139.7680, 35.6800), ("新宿", 139.7000, 35.6915), ("名古屋駅", 136.8840, 35.1705), ("大阪の梅田", 135.4975, 34.7005), ("福岡の天神", 130.4000, 33.5898)]
M = [(r["name"], float(r["lon"]), float(r["lat"]), int(r["area_m2"])) for r in csv.DictReader(open(H / "malls.csv", encoding="utf8"))]
def neg(v):
    for x in str(v or "").split(";"):
        try:
            if float(x) < 0: return True
        except ValueError: pass
    return False
UG, RD, RW = [], [], []
for l in open(sys.argv[1], encoding="utf8"):
    f = json.loads(l); g = f["geometry"]; p = f["properties"]
    if g["type"] != "LineString": continue
    h = p.get("highway")
    under = neg(p.get("layer")) or neg(p.get("level")) or p.get("tunnel") == "yes" or p.get("location") == "underground"
    if h in ("footway", "pedestrian", "corridor", "steps", "path"):
        if under: UG.append(g["coordinates"])
    elif h in ("trunk", "primary", "secondary", "tertiary", "residential", "unclassified", "motorway") and not under: RD.append((h, g["coordinates"]))
    elif p.get("railway") == "rail" and not under: RW.append(g["coordinates"])
fig, axs = plt.subplots(2, 3, figsize=(16, 10.6), dpi=110)
for ax, (n, lo, la) in zip(axs.flat, P):
    kx = 111320 * math.cos(math.radians(la))
    def q(c): return [(x[0] - lo) * kx for x in c], [(x[1] - la) * 110940 for x in c]
    ax.set_facecolor("#fafaf9")
    for h, c in RD: 
        if abs(c[0][0] - lo) < .03 and abs(c[0][1] - la) < .03: ax.plot(*q(c), color="#d6d3d1", lw=4 if h in ("trunk", "primary", "secondary") else 1.3, zorder=1)
    for c in RW:
        if abs(c[0][0] - lo) < .03 and abs(c[0][1] - la) < .03: ax.plot(*q(c), color="#a8a29e", lw=.8, zorder=2)
    L = 0
    for c in UG:
        if abs(c[0][0] - lo) < .03 and abs(c[0][1] - la) < .03:
            X, Y = q(c); ax.plot(X, Y, color="#c2410c", lw=2.2, zorder=3)
            L += sum(math.dist(a, b) for a, b in zip(zip(X, Y), zip(X[1:], Y[1:])) if max(map(abs, a + b)) <= W)
    ms = [m for m in M if abs((m[1] - lo) * kx) <= W and abs((m[2] - la) * 110940) <= W]
    A = sum(m[3] for m in ms); s = math.sqrt(A)
    ax.add_patch(Rectangle((W - 25 - s, -W + 25), s, s, fc="#2563eb", alpha=.35, ec="#1e40af", zorder=4))
    ax.text(W - 25 - s / 2, -W + 25 + s / 2, f"{A/10000:.1f}\n万㎡", ha="center", va="center", fontsize=14, zorder=5)
    ax.set_xlim(-W, W); ax.set_ylim(-W, W); ax.set_aspect(1); ax.set_xticks([]); ax.set_yticks([])
    ax.set_title(n, fontsize=18)
    if L < 1500: ax.text(0, W - 90, "地下の歩道は OSM にほとんど無く、描けない", ha="center", fontsize=13, zorder=6, bbox=dict(fc="white", ec="none", alpha=.85))
    print(n, "地下の歩道の線", round(L), "m 地下街", [m[0] for m in ms], A)
axs[0][0].plot([-W + 40, -W + 240], [-W + 40] * 2, color="black", lw=4, zorder=6); axs[0][0].text(-W + 140, -W + 55, "200m", ha="center", fontsize=13, zorder=6)
fig.suptitle("同じ縮尺で見た地下の歩道 (赤い線) と、地下街の延べ面積 (青い四角)", fontsize=20)
fig.text(.01, .008, "地図のデータ © OpenStreetMap contributors (ODbL)。赤い線は店の無い地下の歩道と駅の通路も含む。延べ面積は駐車場を含み、上下の階を足した物", fontsize=11)
fig.tight_layout(rect=(0, .025, 1, .98)); fig.savefig(H / "out" / "same_scale.png")
