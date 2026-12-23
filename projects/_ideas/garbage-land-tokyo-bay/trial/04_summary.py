"""広さの合計と割合、年ごとの広がりの図、大阪湾との比べ、昔と今の空中写真の組。
先に 01_material_map.py を走らせる。空中写真は地理院タイルを間を空けて取り、
tmp/.cache/garbage-land-tokyo-bay/web/ph_<場所>_<層>.jpg に置いておく (範囲は PH を見る)。
systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- python3 この file
出力: 標準出力、trial/out/timeline.png osaka.png photos_*.jpg
"""
from pathlib import Path
import csv, geopandas as gpd, shapely, matplotlib
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from PIL import Image, ImageDraw, ImageFont
from shapely.geometry import box
plt.rcParams["font.family"] = "Noto Sans CJK JP"
H = Path(__file__).resolve(); REPO = H.parents[4]; C = REPO / "tmp/.cache/garbage-land-tokyo-bay"; O = H.parent / "out"
B = REPO / "tmp/.cache/edo-coastline-population/out/reclaimed.gpkg"
g = gpd.read_file(C / "out/material.gpkg").set_index("name"); geo = g.geometry; A = geo.area / 1e4
rd = lambda l: gpd.read_file(B, layer=l).to_crs(6677).union_all()
land, after, before = rd("land_now"), rd("after1909"), rd("before1909")
PUB = {"8号地 潮見": 36.4, "14号地 夢の島": 45.1, "15号地 若洲": 71.2, "中央防波堤内側": 78.0, "中央防波堤外側 その2": 199.0}  # 公表の広さ
AB = A["新海面 A"] + A["新海面 B"]; early = A["昭和初期まで 塩浜西 枝川 豊洲東"]; hnd = A["羽田沖"]
pub = sum(PUB.values()) + AB + hnd; fig_ = sum(A[k] for k in PUB) + AB + hnd
edo = A["江戸時代 図B"]; etchu = 113.0   # 越中島は 01 の出力から
mu = gpd.read_file(C / "osm/muni.gpkg").to_crs(6677); tokyo = box(-12000, -53000, 6500, -30000).difference(mu[mu.pref_code.astype(str) != "13"].union_all().buffer(30))
den = shapely.union_all([after.intersection(land).intersection(tokyo), geo["中央防波堤外側 その2"], geo["新海面 A"], geo["新海面 B"], geo["新海面 G"]]).area / 1e4
den0 = before.intersection(land).intersection(tokyo).area / 1e4
print(f"昭和2年から後のごみの処分場: 公表を使う {pub:.0f} ha、図の形 {fig_:.0f} ha (終わった所は {sum(list(PUB.values())[:4])+hnd:.0f} / {fig_-AB-A['中央防波堤外側 その2']:.0f})")
print(f"昭和初期まで {early:.0f} ha を足すと {pub+early:.0f} から {fig_+early:.0f} ha")
print(f"江戸時代 {edo-etchu:.0f} から {edo:.0f} ha も足すと {pub+early+edo-etchu:.0f} から {fig_+early+edo:.0f} ha")
print(f"分母 明治の地図のあとの東京都の埋立地 (いま埋めている所も入れる) {den:.0f} ha、江戸から明治 {den0:.0f} ha")
print(f"割合 明治の地図のあと: {(pub+early)/den:.3f} から {(fig_+early)/den:.3f}。江戸から全部: {(pub+early+edo-etchu)/(den+den0):.3f} から {(fig_+early+edo)/(den+den0):.3f}、江戸の分母を 2,784 ha にすると {(pub+early+edo-etchu)/(den+2784):.3f} から {(fig_+early+edo)/(den+2784):.3f}")
soil = A["浚渫土 砂が主"] + A["浚渫土 粘土が主"] + A["浚渫土など 砂と粘土がまじる"] + A["新海面 G"]
print(f"おもに浚渫土など {soil:.0f} ha = {soil/den:.3f}。分からない {A['分からない 明治の地図のあと']+A['図A だけがごみとする所']:.0f} ha = {(A['分からない 明治の地図のあと']+A['図A だけがごみとする所'])/den:.3f}")
print("比べ ha 台東区 1009、中央区 1094、狛江市 637 (jp-admin-2026-09 の形で測った値)")

# 年ごとの広がり
order = ["江戸時代 図B", "昭和初期まで 塩浜西 枝川 豊洲東", "8号地 潮見", "14号地 夢の島", "15号地 若洲", "中央防波堤内側", "中央防波堤外側 その2", "羽田沖", "新海面 A", "新海面 B"]
P = [("江戸時代 (1655年から)", 1), ("昭和の初めまで", 2), ("1950年代まで", 4), ("1960年代まで", 5), ("1970年代まで", 7), ("いま", 10)]
f, ax = plt.subplots(2, 3, figsize=(16, 15.5)); L = gpd.GeoSeries([land], crs=6677)
for a, (t, n) in zip(ax.flat, P):
    a.set_facecolor("#d5e6ef"); L.plot(ax=a, color="#e9e9e4")
    old = P[[p[1] for p in P].index(n)-1][1] if n > 1 else 0
    if old: gpd.GeoSeries([geo[k] for k in order[:old]], crs=6677).plot(ax=a, color="#e0938b")
    gpd.GeoSeries([geo[k] for k in order[old:n]], crs=6677).plot(ax=a, color="#b3261e")
    a.set_xlim(-6200, 2200); a.set_ylim(-51800, -34200); a.set_xticks([]); a.set_yticks([]); a.set_title(t, fontsize=24, weight="bold")
f.suptitle("ごみで造った土地の広がり (濃い赤がその時代の新しい分)", fontsize=28, weight="bold")
f.text(.01, .005, "下の灰色はいまの陸の形。出典: 国土交通省国土調査、東京都港湾局、東京二十三区清掃一部事務組合、遠藤 (2004) の資料、© OpenStreetMap contributors を加工して作成", fontsize=11)
f.tight_layout(rect=(0, .02, 1, .97)); f.savefig(O / "timeline.png", dpi=70); plt.close(f)

# 大阪湾との比べ
D = [("東京 中央防波堤外側", 199, 0), ("東京 新海面 A から E (計画)", 319, 0), ("東京 中央防波堤内側", 78, 117), ("東京 若洲", 71.2, 0), ("東京 夢の島", 45.1, 0), ("東京 潮見", 36.4, 0),
     ("大阪 夢洲", 73.1, 390-73.1), ("大阪湾 泉大津沖", 67, 136), ("大阪湾 尼崎沖", 33, 80), ("大阪湾 大阪沖", 95, 0), ("大阪湾 神戸沖", 88, 0), ("大阪 舞洲 (内訳は未確認)", 0, 220)]
f, a = plt.subplots(figsize=(14, 9.5)); y = range(len(D))[::-1]
a.barh(y, [d[1] for d in D], color=["#b3261e" if d[0].startswith("東京") else "#1f5fa8" for d in D]); a.barh(y, [d[2] for d in D], left=[d[1] for d in D], color="#d3cdb8")
for i, d in zip(y, D): a.text(d[1]+d[2]+5, i, f"{d[1]+d[2]:.0f} ha" + (f" (うちごみの区画 {d[1]:.0f})" if d[1] and d[2] else ""), va="center", fontsize=16)
a.set_yticks(list(y), [d[0] for d in D], fontsize=17); a.set_xlim(0, 520); a.tick_params(axis="x", labelsize=14); a.spines[["top", "right"]].set_visible(False)
a.set_title("ごみの島の広さ。濃い色がごみの区画、薄い色はそのほかの区画", fontsize=21, weight="bold", loc="left"); a.set_xlabel("ha", fontsize=15)
f.text(.01, .005, "出典: 東京都環境局、東京都港湾局、大阪市、大阪広域環境施設組合、大阪湾フェニックスプロジェクト (建設コンサルタンツ協会)。泉大津沖と尼崎沖の\n濃い色は管理型の区画。薄い色の安定型の区画にも、がれきなどの廃棄物が入る。東京の羽田沖と昭和の初めまでの土地は入れていない", fontsize=11)
f.tight_layout(rect=(0, .05, 1, 1)); f.savefig(O / "osaka.png", dpi=80); plt.close(f)

# 昔と今の写真
CR = "国土地理院 空中写真を加工して作成"
PH = {"yume": ("夢の島", [("ort_USA10", "1945〜50年"), ("ort_old10", "1961〜69年"), ("seamlessphoto", "近年")]),
      "waka": ("若洲", [("ort_old10", "1961〜69年"), ("gazo1", "1974〜78年"), ("seamlessphoto", "近年")]),
      "chubo": ("中央防波堤", [("gazo1", "1974〜78年"), ("gazo4", "1987〜90年"), ("seamlessphoto", "近年")])}
FT = lambda s: ImageFont.truetype(next(str(p) for p in Path("/usr/share/fonts").rglob("NotoSansCJK-Bold.ttc")), s)
for k, (t, L_) in PH.items():
    im = [Image.open(C / f"web/ph_{k}_{l}.jpg") for l, _ in L_]; h = {"yume": 520, "waka": 900, "chubo": 520}[k]; im = [i.resize((int(i.width*h/i.height), h)) for i in im]
    W = Image.new("RGB", (sum(i.width for i in im)+20, h+110), "white"); d = ImageDraw.Draw(W); x = 0
    for i, (_, y_) in zip(im, L_): W.paste(i, (x, 62)); d.text((x+6, 8), f"{t} {y_}", fill="black", font=FT(34)); x += i.width+10
    d.text((6, h+70), "出典: " + CR + "。黒と白の所は写真なし", fill="black", font=FT(22)); W.save(O / f"photos_{k}.jpg", quality=84)
