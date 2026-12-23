"""確認用の地図を trial/out/ に出す。再現: 01 と 02 のあとに python3 で実行する (メモリの上限で囲む)。"""
from pathlib import Path
import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from shapely.geometry import Point

HERE = Path(__file__).resolve().parent
OUT = Path(__file__).resolve().parents[4] / "tmp/.cache/edo-coastline-population/out"
plt.rcParams["font.family"] = "Noto Sans CJK JP"
L = {n: gpd.read_file(OUT / "reclaimed.gpkg", layer=n) for n in ("land_now", "sea1909", "after1909", "before1909")}
X = gpd.read_file(OUT / "extra.gpkg")
PLACES = [("日比谷", 139.7595, 35.6745), ("佃島", 139.7830, 35.6680), ("錦糸町", 139.8140, 35.6967), ("葛西", 139.8725, 35.6636),
          ("品川駅", 139.7388, 35.6285), ("豊洲", 139.7960, 35.6550), ("羽田空港", 139.7850, 35.5500), ("浦安", 139.9100, 35.6450), ("行徳", 139.9140, 35.6830),
          ("船橋", 139.9850, 35.6950), ("幕張", 140.0420, 35.6480), ("横浜駅", 139.6225, 35.4657), ("吉田新田", 139.6300, 35.4410), ("金沢", 139.6400, 35.3700)]


def draw(name, bounds, size, fs):
    fig, a = plt.subplots(figsize=size, dpi=100)
    a.set_facecolor("#bcdcf0")
    L["land_now"].plot(ax=a, color="#e9e6df", lw=0)
    L["after1909"].plot(ax=a, color="#f2b05e", lw=0)
    L["before1909"].plot(ax=a, color="#c8443a", lw=0)
    X[X.name == "north_onagi"].plot(ax=a, color="#e58f88", lw=0)
    X[X.name == "yoshida"].plot(ax=a, color="#c8443a", lw=0)
    b = gpd.GeoSeries([Point(bounds[0], bounds[1]), Point(bounds[2], bounds[3])], crs=4612).to_crs(6677)
    a.set_xlim(b[0].x, b[1].x); a.set_ylim(b[0].y, b[1].y)
    for t, lon, lat in PLACES:
        if bounds[0] < lon < bounds[2] and bounds[1] < lat < bounds[3]:
            p = gpd.GeoSeries([Point(lon, lat)], crs=4612).to_crs(6677)[0]
            a.plot(p.x, p.y, "ko", ms=5)
            a.annotate(t, (p.x, p.y), xytext=(6, 6), textcoords="offset points", fontsize=fs, bbox=dict(fc="white", ec="none", alpha=.75, pad=1))
    a.set_xticks([]); a.set_yticks([])
    a.set_title("濃い赤: 1600年頃は海、明治までに陸。薄い赤: 海か湿地かで資料が分かれる所。橙: 明治の地図のあとに陸", fontsize=fs)
    a.text(.01, .01, "出典: 国土交通省国土調査 (土地履歴調査) を加工して作成", transform=a.transAxes, fontsize=fs - 2)
    fig.tight_layout(); fig.savefig(HERE / "out" / name); plt.close(fig)


draw("tokyo_bay_reclaimed.png", (139.58, 35.25, 140.16, 35.74), (13, 14), 13)
draw("tokyo_core_reclaimed.png", (139.72, 35.60, 139.96, 35.72), (16, 10.5), 14)
