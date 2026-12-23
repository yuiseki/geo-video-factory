"""東京湾の「昔は海だった、いまの陸地」を、年代 2 つに分けて多角形にする。

出典: 国土交通省国土調査 (土地分類基本調査、土地履歴調査) の GIS データ 8 図幅 (PDL1.0)
  https://nlftp.mlit.go.jp/kokjo/inspect/landclassification/download.html
  523964 横須賀・三崎、533904 横浜、533924 東京西南部、533926 東京東南部、
  533944 東京西北部、533946 東京東北部、534020 千葉、534040 佐倉
使う層:
  PL11 自然地形分類。52 = 旧水部 (いまは陸だが、もとは水面)、51 = 現水部 (いまの水面)
  PL21 土地利用分類 第 1 期 (明治 36 年から 42 年ごろの 5 万分の 1 地形図の読み取り)。12 = 水部

再現の手順 (リポジトリの根で):
  1. 上の zip を tmp/.cache/edo-coastline-population/rireki/x/<図幅>/ に展開する
  2. systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
       python3 projects/_ideas/edo-coastline-population/trial/01_reclaimed_land.py

出力 (tmp/.cache/edo-coastline-population/out/reclaimed.gpkg):
  after1909: 明治の地図で海だった、いまの陸地
  before1909: 旧水部のうち、明治の地図ではもう陸だった所 (1600 年頃から明治まで)
  water_now、sea1909、land_now も書く
"""
from pathlib import Path
import glob
import geopandas as gpd
import pandas as pd
import shapely
from shapely.geometry import box

REPO = Path(__file__).resolve().parents[4]
C = REPO / "tmp/.cache/edo-coastline-population"
OUT = C / "out"
OUT.mkdir(exist_ok=True)
CRS = "EPSG:6677"  # 平面直角座標 9 系 (m)
SHEETS = ["5239-64", "5339-04", "5339-24", "5339-26", "5339-44", "5339-46", "5340-20", "5340-40"]
AREA = gpd.GeoSeries([box(139.55, 35.18, 140.25, 35.80)], crs=4612).to_crs(CRS).iloc[0]


def load(layer):
    parts = []
    for s in SHEETS:
        f = glob.glob(str(C / f"rireki/x/**/{layer}_{s}.shp"), recursive=True)
        assert len(f) == 1, (layer, s, f)
        g = gpd.read_file(f[0], encoding="cp932").to_crs(CRS)
        g["sheet"] = s
        parts.append(g[["code", "sheet", "geometry"]])
    g = pd.concat(parts, ignore_index=True)
    g["geometry"] = g.geometry.make_valid()
    return g[g.intersects(AREA)]


def biggest_part(geom):
    return max(shapely.get_parts(geom), key=lambda p: p.area)


nat = load("PL11")
use1 = load("PL21")
old = nat[nat.code == "52"].union_all()
now = nat[nat.code == "51"].union_all()
land = nat[nat.code != "51"].union_all()
# 図幅の境の細い隙間を閉じてから、いちばん大きい水面を海とする。
# 幅 200 m より狭い水面 (川、運河) は海に数えない。防波堤や鉄道の土手で切れた港の中の水面
# (0.2 km2 以上で海から 1 km 以内) は海に足す。横浜港の内側がこれにあたる。
w = use1[use1.code == "12"].union_all().buffer(15).buffer(-15)
parts = shapely.get_parts(w.buffer(-100))
main_sea = max(parts, key=lambda p: p.area)
sea = shapely.union_all([p for p in parts if p is main_sea or (p.area > 2e5 and p.distance(main_sea) < 1000)]).buffer(100)
# 東京東南部図幅の PL21 は北緯 35.50 度より南の扇島の沖を含まない。明治の地図の範囲の外なので海として足す。
sea = sea.union(gpd.GeoSeries([box(139.7455, 35.478, 139.868, 35.5045)], crs=4612).to_crs(CRS).iloc[0])
# 旧水部のうち、運河 (幅 120 m まで) を飛び越えて海までつながる塊だけを残す。内陸の池と旧河川を除く。
blob = [p for p in shapely.get_parts(old.buffer(60)) if p.intersects(sea)]
coastal = old.intersection(shapely.union_all(blob))
after = coastal.intersection(sea)
before = coastal.difference(sea)
for name, geom in dict(after1909=after, before1909=before, water_now=now, sea1909=sea, land_now=land).items():
    gpd.GeoDataFrame(geometry=[geom], crs=CRS).explode().to_file(OUT / "reclaimed.gpkg", layer=name)
    print(name, round(geom.area / 1e6, 2), "km2")
