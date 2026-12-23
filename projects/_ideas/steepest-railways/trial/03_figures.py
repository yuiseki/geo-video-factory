"""確認用の図を trial/out/ に PNG で出す。02_places.py を先に流しておく。

  $RUN $PY projects/_ideas/steepest-railways/trial/03_figures.py <県の面の parquet>     (RUN と PY は 01_measure.py の冒頭と同じ)

県の面は公開データ yuiseki/jp-admin-2026-09 (CC BY 4.0) の prefectures.parquet。勾配は research/grades.csv。
  angles.png   坂の角度の比べ。縦と横は同じ縮尺 (強調なし)
  profiles.png 地面の標高から描いた断面と東京タワー。縦と横は同じ縮尺 (強調なし)
  japan.png    全国の地図
  photo.png    代表の 3 か所の空中写真
"""
import sys, csv, json, math, time, pathlib, urllib.request
import numpy as np, geopandas as gpd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from PIL import Image
for f in fm.findSystemFonts():
    if "NotoSansCJK-Regular" in f: fm.fontManager.addfont(f)
plt.rcParams["font.family"] = "Noto Sans CJK JP"
H = pathlib.Path(__file__).parent; O = H / "out"; C = pathlib.Path("tmp/.cache/steepest-railways")
R = list(csv.DictReader(open(H.parent / "research/grades.csv"))); PL = json.load(open(C / "places.json"))
RED, ORG, BLU, GRY = "#c0392b", "#e08e0b", "#1f6fb2", "#777777"

fig, ax = plt.subplots(figsize=(15, 9.6), dpi=110)
A = [(833, "ビルの階段の上限 20 cm 上がり 24 cm 進む (建築基準法施行令)", GRY), (608, "高尾山のケーブルカー 608‰", RED), (125, "建物の中の坂の上限 1/8 = 125‰ (建築基準法施行令)", GRY), (90, "大井川鐵道井川線 90‰ (歯車)", ORG),
     (83.3, "車いすの坂の上限 1/12 = 83‰ (バリアフリー法施行令)", GRY), (80, "箱根登山電車 80‰", BLU), (66.9, "都電荒川線 66.9‰", BLU), (40, "JR 飯田線 40‰", BLU), (35, "九州新幹線、大阪の JR 桜島線 35‰", BLU)]
LY = {125: 24, 90: 20, 83.3: 16, 80: 12, 66.9: 8, 40: 4, 35: 0}
for g, n, c in A:
    x = 100 if g < 200 else 84; ax.plot([0, x], [0, x * g / 1000], color=c, lw=3 if c != GRY else 2, ls="--" if c == GRY else "-")
    if g > 200: ax.text(x + 1, x * g / 1000, n, fontsize=14, va="center", color=c)
    else: ax.plot([100, 104], [g / 10, LY[g]], color="#bbb", lw=.8); ax.text(104.5, LY[g], n, fontsize=14, va="center", color=c)
ax.plot([0, 100], [0, 0], color="#333", lw=1.5); ax.set_aspect("equal"); ax.set_xlim(0, 178); ax.set_ylim(-3, 74); ax.set_xticks([0, 50, 100]); ax.set_xlabel("水平に進む長さ (m)", loc="left", fontsize=13); ax.set_ylabel("登る高さ (m)", fontsize=13)
ax.spines[["top", "right"]].set_visible(False); ax.set_title("100 m 進む間に何 m 登るか (縦と横は同じ縮尺)", fontsize=20, loc="left"); fig.savefig(O / "angles.png", bbox_inches="tight"); plt.close()

def get(n): return [p for p in PL if p["name"].startswith(n)]
fig, ax = plt.subplots(figsize=(17, 4.2), dpi=110); x0 = 0
def draw(x0, d, h, ok, name, c):
    d, h = np.array(d, float), np.array(h, float)
    if np.nanmean(h[:5]) > np.nanmean(h[-5:]): d, h, ok = d[-1] - d[::-1], h[::-1], ok[::-1]
    h = h - np.nanmin(h[:5]); ax.fill_between(x0 + d, 0, h, color=c, alpha=.16, lw=0); ax.plot(x0 + d, np.where(ok, h, np.nan), color=c, lw=3); ax.plot(x0 + d, np.where(ok, np.nan, h), color=c, lw=1.2, ls=":")
    ax.text(x0 + d[-1], h[-1] + 18, name, fontsize=13.5, ha="right" if d[-1] > 700 else "left", color=c); return d[-1]
for key, nm in (("京福電気鉄道 鋼索線", "叡山ケーブル (京都)\n高低差 561 m"), ("高尾登山電鉄", "高尾山ケーブル\n高低差 271 m")):
    p = get(key)[0]; x0 += draw(x0, p["d"], p["h"], np.ones(len(p["d"]), bool), nm, RED) + 260
ax.fill_between([x0, x0 + 40, x0 + 80], 0, [0, 333, 0], color=GRY); ax.text(x0 + 40, 350, "東京タワー\n333 m", ha="center", fontsize=13.5, color="#444"); x0 += 330
p = max(get("箱根登山"), key=lambda q: q["km"]); d, h, st = map(np.array, (p["d"], p["h"], p["st"])); up = h if h[0] < h[-1] else h[::-1]; k = d <= 2000; o = (st == 0) if h[0] < h[-1] else (st == 0)[::-1]
x0 += draw(x0, d[k], up[k], o[k], "箱根登山電車\n大平台から上の約 2 km", BLU) + 200
p = get("都電")[0]; d, h = np.array(p["d"]), np.array(p["h"]); st = np.array(p["st"]); draw(x0, d, h, np.ones(len(d), bool), "都電 王子の坂", BLU)
ax.set_aspect("equal"); ax.set_ylim(0, 800); ax.set_xlabel("線路に沿った長さ (m)", fontsize=13); ax.set_ylabel("下の駅からの高さ (m)", fontsize=13); ax.spines[["top", "right"]].set_visible(False)
ax.set_title("坂を同じ縮尺で並べる (縦と横は同じ縮尺、高さの強調なし)", fontsize=18, loc="left")
fig.text(.13, .02, "線路の下の地面の高さ: 国土地理院の標高タイル。線路: 国土数値情報 鉄道 (N02-25)、OpenStreetMap。点線はトンネルと橋で、線路の高さではない", fontsize=11); fig.savefig(O / "profiles.png", bbox_inches="tight"); plt.close()

pref = gpd.read_parquet(sys.argv[1]); pref = pref.set_geometry(pref.geometry.simplify(.004))
fig, ax = plt.subplots(figsize=(14, 14), dpi=100); pref.plot(ax=ax, color="#eceee8", edgecolor="#d5d8cf", lw=.5)
K = {"ケーブルカー": (RED, "^"), "歯車": (ORG, "*"), "ふつうの車輪": (BLU, "o"), "リニア地下鉄": ("#7d3c98", "s")}
for k, (c, mk) in K.items():
    q = [r for r in R if r["分け方"] == k]; ax.scatter([float(r["経度"]) for r in q], [float(r["緯度"]) for r in q], c=c, marker=mk, s=230 if mk == "*" else 90, ec="white", lw=.8, zorder=5, label=f"{k} ({len(q)} か所)")
T = [("高尾登山電鉄", "ケーブルカー 1 位\n高尾山 608‰", (3.4, -1.35)), ("大井川鐵道 井川線", "歯車はここだけ\n大井川鐵道井川線 90‰", (-.6, -2.0)), ("箱根登山電車", "ふつうの車輪 1 位\n箱根登山電車 80‰", (1.6, -2.0)), ("都電荒川線", "2 位 東京・王子の都電 66.9‰", (2.2, .1)),
     ("京阪 京津線", "3 位 京阪京津線 61‰", (-1.6, 2.2)), ("宇都宮ライトレール", "4 位 宇都宮 60‰\n(2023 年開業)", (1.8, .8)), ("JR 飯田線", "JR 1 位 飯田線 40‰", (-1.4, 2.6)), ("JR 桜島線 (ゆめ咲線)", "JR 西日本 1 位\n大阪の平地 35‰", (-.6, -2.1)), ("九州新幹線", "新幹線 1 位\n九州新幹線 35‰", (-.2, 2.3)), ("横浜市営 グリーンライン", "地下鉄 1 位\n横浜 58‰ (リニア式)", (3.3, -.45))]
for n, t, (dx, dy) in T:
    r = next(r for r in R if r["会社と線"] == n); x, y = float(r["経度"]), float(r["緯度"]); ax.annotate(t, (x, y), (x + dx, y + dy), fontsize=13, va="center", ha="right" if n.startswith("大井川") else "left" if dx > 0 else "center", arrowprops=dict(arrowstyle="-", color="#666", lw=.9), zorder=7)
ax.set_xlim(129.2, 146); ax.set_ylim(31, 45.7); ax.set_aspect(1.25); ax.set_axis_off(); ax.legend(loc="upper left", fontsize=14); ax.set_title("日本の急な坂の線路 (点は集めた坂、全部の線ではない)", fontsize=19)
fig.text(.14, .1, "勾配は会社、国、自治体、学会の資料 (research/grades.csv)。県の面は jp-admin-2026-09。点の位置はおよそ", fontsize=11); fig.savefig(O / "japan.png", bbox_inches="tight"); plt.close()

def photo(z, x, y):
    p = C / f"seamlessphoto/{z}/{x}/{y}.jpg"
    if not p.exists(): p.parent.mkdir(parents=True, exist_ok=True); urllib.request.urlretrieve(f"https://cyberjapandata.gsi.go.jp/xyz/seamlessphoto/{z}/{x}/{y}.jpg", p); time.sleep(.25)
    return np.array(Image.open(p).convert("RGB"))
F = json.load(open("tmp/.cache/lost-rail-cities/n02/N02-25_GML/UTF-8/N02-25_RailroadSection.geojson"))["features"]
fig, axs = plt.subplots(1, 3, figsize=(18, 6.6), dpi=90)
for ax, (t, op, z, c) in zip(axs, (("井川線 アプトいちしろ〜長島ダム", "大井川鐵道", 16, (138.1510, 35.1680)), ("箱根登山電車 大平台のあたり", "小田急箱根", 16, (139.0735, 35.2380)), ("都電 王子駅前〜飛鳥山", "東京都", 17, (139.7372, 35.7510)))):
    n = 2 ** z; tx = lambda lo: (lo + 180) / 360 * n; ty = lambda la: (1 - math.asinh(math.tan(math.radians(la))) / math.pi) / 2 * n
    i, j = int(tx(c[0]) - 1), int(ty(c[1]) - 1); im = np.vstack([np.hstack([photo(z, i + a, j + b) for a in range(3)]) for b in range(3)]); ax.imshow(im)
    for f in F:
        if f["properties"]["N02_004"] != op: continue
        q = [((tx(a[0]) - i) * 256, (ty(a[1]) - j) * 256) for a in f["geometry"]["coordinates"]]; ax.plot(*zip(*q), color="#ffdd00", lw=2.5, alpha=.85)
    m100 = 100 / (156543.034 * math.cos(math.radians(c[1])) / n); ax.plot([30, 30 + m100 * 2], [735, 735], color="white", lw=4); ax.text(30, 718, "200 m", color="white", fontsize=13)
    ax.set_xlim(0, 767); ax.set_ylim(767, 0); ax.set_axis_off(); ax.set_title(t, fontsize=16)
    ax.text(757, 757, "空中写真: 国土地理院 (地理院タイル seamlessphoto)", color="white", fontsize=9.5, ha="right", va="bottom", bbox=dict(fc="black", alpha=.5, lw=0))
fig.text(.5, .1, "黄色は国土数値情報 鉄道 (N02-25) の線路。撮影の年は場所で違う", ha="center", fontsize=12); fig.savefig(O / "photo.jpg.png", bbox_inches="tight"); plt.close()
Image.open(O / "photo.jpg.png").convert("RGB").quantize(200).save(O / "photo.png", optimize=True); (O / "photo.jpg.png").unlink()
