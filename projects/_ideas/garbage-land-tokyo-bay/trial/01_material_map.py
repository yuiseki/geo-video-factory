"""東京都の埋立地を「何で造ったか」で色分けした多角形にし、広さを測る。

資料 (図そのものは映さない。区分だけを、国の調査の陸の形へ写す)
  図A 「埋立地盤種別区分図」(新版 東京港地盤図、東京都港湾局)。東京都地質調査業協会の PDF 2 ページ目
      https://tokyo-geo.or.jp/topics/pdf/col_tokyo_landfillground.pdf
  図B 遠藤 (2004) 地学雑誌 113(6) 図 11「埋立材料による埋立地区分」 https://doi.org/10.5026/jgeography.113.6_785
  図C 清掃一組の冊子「ごみれぽ」2025 年版 31 ページ「埋立時期と埋立量」。昭和からの処分場の線
      https://www.union.tokyo23-seisou.lg.jp/shiro/documents/p31-2025.pdf
  陸の形: 国土交通省国土調査 (土地履歴調査)。edo-coastline-population/trial/01 が作る reclaimed.gpkg
  新海面処分場などの区画: OpenStreetMap (2026-08-31、ODbL)

再現の手順 (リポジトリの根で)
  1. 図A の PDF を web/geo.pdf、図B の PDF を web/endo_ndl.pdf として tmp/.cache/garbage-land-tokyo-bay/ に置く
  2. pdftoppm -r 300 -f 2 -l 2 -png geo.pdf g2
  3. osmium で港の範囲を osm/f.geojson に書き出す (landuse=landfill と place=island を含める)
  4. systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- python3 この file
決め方は 00_rules.txt。図の位置合わせは、岸の角を目で合わせた点と薄板スプライン。
出力: tmp/.cache/garbage-land-tokyo-bay/out/material.gpkg と、標準出力に広さ (ha)
"""
from pathlib import Path
import numpy as np, geopandas as gpd, shapely, pandas as pd
from PIL import Image
from scipy.interpolate import RBFInterpolator
from scipy.ndimage import distance_transform_edt
from shapely.geometry import Polygon, box
from rasterio.features import rasterize, shapes
from rasterio.transform import from_origin

REPO = Path(__file__).resolve().parents[4]
C = REPO / "tmp/.cache/garbage-land-tokyo-bay"
OUT = C / "out"; OUT.mkdir(exist_ok=True)
CRS = 6677
BASE = REPO / "tmp/.cache/edo-coastline-population/out/reclaimed.gpkg"

# 図A の点 (300 dpi の画像から左上 330,330 を引いた画素) と、国の調査の陸の形の角 (m)
GA = [((955,418),(-2300,-38260)),((1110,415),(-1170,-38225)),((1175,430),(-705,-38320)),((1380,535),(730,-39060)),
((1367,755),(640,-40655)),((1128,787),(-1090,-40800)),((1175,812),(-675,-40980)),((1363,787),(615,-40825)),
((1308,1100),(200,-43000)),((1348,1073),(470,-42810)),((990,1090),(-2065,-42915)),((1098,1163),(-1290,-43405)),
((733,1367),(-3920,-44870)),((758,1401),(-3790,-45055)),((1110,1188),(-1180,-43560)),((1201,1345),(-350,-45165)),
((1028,1467),(-1510,-45930)),((775,1419),(-3610,-45165)),((930,1535),(-2500,-45980)),((692,1275),(-4200,-44140)),
((767,1155),(-3690,-43315)),((840,957),(-3130,-41955)),((558,1455),(-5120,-45465)),((290,1670),(-7030,-46910)),
((703,1618),(-4170,-46600)),((440,1672),(-6035,-46915)),((423,1867),(-6140,-48265)),((527,1710),(-5415,-47200)),
((678,1777),(-4340,-47650)),((797,2386),(-3490,-51895)),((587,2315),(-4960,-51365)),((258,1005),(-7240,-42260)),
((768,295),(-3620,-37380)),((905,455),(-2660,-38470)),((600,672),(-4900,-39975)),((887,273),(-2790,-37210)),
((1110,250),(-1150,-37060)),((890,343),(-2710,-37700)),((1110,312),(-1130,-37500)),((912,445),(-2590,-38420)),
((862,380),(-3000,-37920)),((1487,617),(1475,-39640)),((1757,677),(3390,-40065)),((1384,508),(750,-38890)),
((957,662),(-2290,-39850)),((930,460),(-2470,-38550))]
# 図B の点 (図の左上を 5 倍に拡大した画素)
GB = [((500,197),(-2140,-35015)),((718,188),(-1130,-34960)),((510,398),(-2030,-35945)),((712,395),(-1205,-35890)),
((360,403),(-2680,-35985)),((335,565),(-2860,-36730)),((470,567),(-2280,-36730)),((345,662),(-2800,-37190)),
((472,670),(-2240,-37180)),((700,660),(-1160,-37070)),((370,782),(-2720,-37710)),((578,785),(-1760,-37700)),
((375,950),(-2620,-38460)),((480,920),(-2230,-38350)),((703,900),(-1170,-38225)),((750,932),(-1010,-38360)),
((810,932),(-705,-38320)),((1135,1100),(730,-39060)),((1133,1065),(750,-38890)),((80,480),(-4080,-36270)),
((872,885),(-440,-38140)),((1230,180),(1170,-34780))]
EDO = [[(508,113),(715,106),(718,185),(506,195)],[(508,203),(716,196),(710,390),(520,392)],
[(722,272),(848,365),(1040,410),(1035,470),(735,390)],[(515,405),(707,400),(707,435),(505,465)],
[(505,480),(715,440),(735,402),(1030,480),(1050,485),(1060,615),(950,585),(850,565),(800,560),(480,560)],
[(362,410),(505,405),(470,558),(337,558)],[(243,345),(357,405),(345,465),(228,430),(220,405)],
[(78,400),(85,350),(115,330),(185,365),(222,435),(342,478),(335,555),(190,505),(130,512),(78,455)],
[(85,485),(130,520),(190,512),(332,570),(345,660),(225,745),(80,585),(78,510)],
[(337,578),(468,575),(468,665),(352,660)],[(480,575),(716,573),(716,655),(490,668)]]
MEIJI = [[(370,678),(470,680),(470,768),(380,775)],[(380,795),(575,775),(575,792),(445,893)],
[(315,845),(372,805),(440,897),(380,937)],[(150,808),(222,765),(370,953),(300,1010)]]

# 図C の点 (330 dpi の画像を切り出して 1375x1430 に縮めた画素) と、処分場の線
GC = [((738,550),(-2065,-42915)),((812,597),(-1290,-43405)),((961,560),(200,-43000)),((1005,343),(615,-40825)),
((532,670),(-4200,-44140)),((440,797),(-5120,-45465)),((826,618),(-1180,-43560)),((878,1320),(-665,-50860)),((474,1368),(-4960,-51365)),
((536,906),(-4170,-46600))]
SITE = {"8号地 潮見": [(716,97),(763,51),(783,70),(806,68),(808,96),(724,102)],
"14号地 夢の島": [(832,107),(872,97),(878,131),(951,124),(976,143),(953,173),(843,185)],
"15号地 若洲": [(969,350),(1005,343),(990,543),(962,560),(938,523),(958,500)],
"中央防波堤内側": [(738,550),(812,597),(690,680),(641,617)],
"羽田沖": [(695,1305),(720,1346),(680,1389),(655,1365),(656,1340)]}

def affine(gcp):
    p, q = map(np.array, zip(*gcp)); A = np.c_[p, np.ones(len(p))]; M, *_ = np.linalg.lstsq(A, q, rcond=None)
    print("図C のずれ m", np.hypot(*(A @ M - q).T).round().astype(int))
    return lambda x: np.c_[x, np.ones(len(x))] @ M

def warp(gcp):
    p, q = map(np.array, zip(*gcp)); p = p.astype(float); q = q.astype(float)
    err = []
    for i in range(len(p)):  # 1 点ずつ抜いて、ずれを見る
        k = np.arange(len(p)) != i
        err.append(np.hypot(*(RBFInterpolator(p[k], q[k], kernel="thin_plate_spline", smoothing=0)(p[i:i+1])[0] - q[i])))
    print("位置合わせ 1 点抜きのずれ m 中央値", round(np.median(err)), "最大", round(max(err)))
    return RBFInterpolator(p, q, kernel="thin_plate_spline"), RBFInterpolator(q, p, kernel="thin_plate_spline")

def ha(g): return g.area / 1e4
rd = lambda l: gpd.read_file(BASE, layer=l).to_crs(CRS).union_all()
after, before, land = rd("after1909"), rd("before1909"), rd("land_now")
osm = gpd.read_file(C / "osm/f.geojson").to_crs(CRS); osm = osm[osm.geom_type.str.contains("Polygon")]
name = lambda s: osm[osm.name == s].union_all()
blk = {k: name(f"新海面処分場{k}ブロック") for k in "ABCG"}
soto2 = name("中央防波堤外側埋立処分場（2）")

# 東京都の範囲 (旧江戸川より西、多摩川より北)
mu = gpd.read_file(C / "osm/muni.gpkg").to_crs(CRS)   # jp-admin-2026-09 (CC BY 4.0) から 3 都県を切り出した物
other = mu[mu.pref_code.astype(str) != "13"].union_all()
tokyo = box(-12000, -53000, 6500, -30000).difference(other.buffer(30))

fa, ia = warp(GA); fb, _ = warp(GB)
# 図A の色を 10 m の升へ
x0, y1, res, W, H = -10500, -33500, 10, 1500, 1900
T = from_origin(x0, y1, res, res)
gx, gy = np.meshgrid(x0 + res * (np.arange(W) + .5), y1 - res * (np.arange(H) + .5))
img = np.asarray(Image.open(C / "web/g2-2.png").convert("RGB")).astype(int)
px = ia(np.c_[gx.ravel(), gy.ravel()]) + 330
xi = np.clip(px[:, 0].round().astype(int), 0, img.shape[1]-1); yi = np.clip(px[:, 1].round().astype(int), 0, img.shape[0]-1)
rgb = img[yi, xi]
PAL = {1: (0,132,216), 2: (250,235,0), 3: (0,155,65), 4: (222,0,30), 5: (240,105,15)}
d = np.stack([np.abs(rgb - np.array(c)).sum(1) for c in PAL.values()], 1)
cls = np.where(d.min(1) < 130, d.argmin(1) + 1, 0).reshape(H, W)
legend = (px[:, 0] > 1290) & (px[:, 1] > 2200)      # 凡例の四角を外す
cls[legend.reshape(H, W)] = 0
base = after.union(before).intersection(land).union(soto2).intersection(tokyo)
m = rasterize([(base, 1)], (H, W), transform=T).astype(bool)
dist, (iy, ix) = distance_transform_edt(cls == 0, return_indices=True)
full = np.where(m & (dist < 12), cls[iy, ix], 0).astype("uint8")   # 文字と線の隙間は 120 m まで近い色で埋める
geo = {k: shapely.union_all([shapely.geometry.shape(s) for s, v in shapes(full, transform=T) if v == k]).buffer(6).buffer(-6).intersection(base) for k in PAL}
poly = lambda L: shapely.union_all([Polygon(fb(np.array(p, float))).buffer(0) for p in L]).intersection(land)
edo, meiji = poly(EDO), poly(MEIJI)
cent = lambda g, x: g.intersection(x)
R = {}
yel = geo[2]
area = lambda x0,x1,y0,y1: box(x0,y0,x1,y1)
fc = affine(GC)
for k, v in SITE.items(): R[k] = (Polygon(fc(np.array(v, float))).buffer(15).intersection(land), "ごみ 昭和の処分場")
R["中央防波堤外側 その2"] = (soto2, "ごみ いまの処分場")
R["新海面 A"] = (blk["A"], "ごみ いまの処分場"); R["新海面 B"] = (blk["B"], "ごみ いまの処分場")
R["昭和初期まで 塩浜西 枝川 豊洲東"] = (geo[1], "ごみ 昭和初期まで")
modern = shapely.union_all([v[0] for v in R.values()])
R["江戸時代 図B"] = (edo.difference(modern), "ごみ 江戸時代 (図B)")
tr = shapely.union_all([modern, edo])
ND = {3: "浚渫土 砂が主", 4: "浚渫土 粘土が主", 5: "浚渫土など 砂と粘土がまじる"}
ylw = geo[2].difference(tr.buffer(8)).buffer(-15).buffer(15)
R["図A だけがごみとする所"] = (ylw, "分からない")
for k, n in ND.items(): R[n] = (geo[k].difference(tr), n)
R["新海面 G"] = (blk["G"], "工事の土と浚渫土 (いま埋立中)")
R["新海面 C"] = (blk["C"], "廃棄物の予定地 (いま水面)")
known = shapely.union_all([v[0] for v in R.values()])
R["分からない 明治の地図のあと"] = (after.intersection(land).intersection(tokyo).difference(known.buffer(8)).buffer(-5).buffer(5), "分からない")
R["分からない 明治より前"] = (before.intersection(land).intersection(tokyo).difference(known.buffer(8)).buffer(-5).buffer(5), "分からない (明治より前)")
df = gpd.GeoDataFrame([dict(name=k, kind=v[1], ha=round(ha(v[0]), 1), geometry=v[0]) for k, v in R.items()], crs=CRS)
df.to_file(OUT / "material.gpkg", layer="material")
print(df[["name", "kind", "ha"]].to_string())
ov = edo.intersection(geo[3].union(geo[1]))
print("図B 江戸時代 全体", round(ha(edo)), "うち越中島 (図A は砂の浚渫土)", round(ha(edo.intersection(geo[3]))), "| 明治大正", round(ha(meiji)), "図A の黄", round(ha(yel)), "図A の青と重なり", round(ha(meiji.intersection(geo[1]))))
print("分母: 東京都 明治の地図のあとの埋立地", round(ha(after.intersection(land).intersection(tokyo))), " 江戸から明治", round(ha(before.intersection(land).intersection(tokyo))))
