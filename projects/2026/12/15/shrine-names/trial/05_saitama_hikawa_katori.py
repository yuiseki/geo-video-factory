"""埼玉と東京の東部で、氷川・久伊豆・香取の神社が川を境にすみ分けるかを地図で見る (確認用 PNG)。

データ:
  - REPO/tmp/.cache/shrine-names/shrines_classified.parquet (02 の出力、名前で正規表現)
  - OSM の川 (planet_osm_line の waterway=river のうち、荒川、元荒川、綾瀬川、古利根川、中川、江戸川、利根川)
  - jp-admin-2026-09 prefectures.parquet

使い方:
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with 'duckdb>=1.5.5' --with geopandas --with matplotlib --with pyarrow \
    --with numexpr --with bottleneck python -I trial/05_saitama_hikawa_katori.py
出力: research/maps/saitama_hikawa_hisaizu_katori.png
"""
import os
import duckdb
import geopandas as gpd
import shapely
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "../../../.."))
F = os.path.join(REPO, "tmp/.cache/shrine-names/shrines_classified.parquet")
L = "/sata_hdd_24tb/hf_data/__published/osm-japan-src-2026-08/data/parquet/planet_osm_line.parquet"
D = "/sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/prefectures.parquet"
OUT = os.path.abspath(os.path.join(HERE, "../research/maps"))
font_manager.fontManager.addfont("/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc")
plt.rcParams["font.family"] = "Noto Sans CJK JP"
BB = (139.2, 35.55, 140.05, 36.3)

c = duckdb.connect()
c.execute("SET memory_limit='3GB'; SET threads=2; INSTALL spatial; LOAD spatial;")
sh = c.execute(f"""SELECT name, lon, lat FROM '{F}'
  WHERE lon BETWEEN {BB[0]} AND {BB[2]} AND lat BETWEEN {BB[1]} AND {BB[3]}""").df()
# bbox を 3857 に直して川を絞る
import math  # noqa: E402


def merc(lon, lat):
    return lon * 20037508.34 / 180, math.log(math.tan((90 + lat) * math.pi / 360)) * 6378137


x0, y0 = merc(BB[0], BB[1])
x1, y1 = merc(BB[2], BB[3])
riv = c.execute(f"""SELECT name, ST_AsWKB(ST_Transform(way,'EPSG:3857','EPSG:4326', always_xy:=true)) w
  FROM '{L}' WHERE waterway='river'
  AND name IN ('荒川','元荒川','綾瀬川','古利根川','中川','江戸川','利根川','見沼代用水','大落古利根川')
  AND bbox.xmin<{x1} AND bbox.xmax>{x0} AND bbox.ymin<{y1} AND bbox.ymax>{y0}""").fetchall()
rg = gpd.GeoDataFrame({"name": [r[0] for r in riv]},
                      geometry=[shapely.from_wkb(bytes(r[1])) for r in riv], crs=4326)
pref = gpd.read_parquet(D)

fig, ax = plt.subplots(figsize=(10, 9), dpi=110)
pref.plot(ax=ax, color="#f6f6f6", edgecolor="#999999", linewidth=0.6)
rg.plot(ax=ax, color="#6baed6", linewidth=1.2)
ax.scatter(sh.lon, sh.lat, s=2, color="#cccccc")
for rx, col, lab in [("氷川", "#17becf", "氷川"), ("久伊豆", "#d62728", "久伊豆"), ("香取", "#bcbd22", "香取")]:
    s = sh[sh.name.fillna("").str.contains(rx)]
    ax.scatter(s.lon, s.lat, s=22, color=col, edgecolor="black", linewidth=0.3, label=f"{lab} {len(s)}")
ax.set_xlim(BB[0], BB[2])
ax.set_ylim(BB[1], BB[3])
ax.legend(loc="lower left", fontsize=12)
ax.set_title("氷川・久伊豆・香取の神社と川 (OSM 2026-08)", fontsize=13)
ax.set_axis_off()
fig.savefig(f"{OUT}/saitama_hikawa_hisaizu_katori.png", bbox_inches="tight")
print(len(sh), len(rg))
