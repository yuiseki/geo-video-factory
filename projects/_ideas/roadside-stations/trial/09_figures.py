"""全国の地図、年ごとの数、隣までの距離、5 km 以内の人口、昔と今の空中写真を PNG にする (1 枚 1 MB 以下)。
手順: リポジトリの根で 06 と同じ囲み、HF_DATA も同じ。空中写真は地理院タイルを 1 枚ずつ取り、tmp/.cache/roadside-stations/gsi に残す。
"""
import io, math, os, time, urllib.error, urllib.request
from pathlib import Path
import geopandas as gpd, matplotlib, numpy as np, pandas as pd
matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib import font_manager as fm
from PIL import Image
f = next(Path("/usr/share/fonts").rglob("NotoSansCJK-Bold.ttc")); fm.fontManager.addfont(str(f)); plt.rcParams.update({"font.family": fm.FontProperties(fname=str(f)).get_name(), "font.size": 17, "axes.spines.top": False, "axes.spines.right": False})
O = Path(__file__).parent / "out"; C = Path("tmp/.cache/roadside-stations"); G, B, N = "#c8c8c8", "#1f6fb2", "#d9480f"
SRC = "座標: © OpenStreetMap contributors (ODbL)。駅の一覧: 国土交通省 (2026年9月4日)。作図は計算による"
s = pd.read_parquet(C / "data/places.parquet"); r = pd.read_parquet(C / "data/rand.parquet"); d = pd.read_csv(C / "data/growth.csv")
def save(fig, n):
    fig.savefig(O / n, dpi=110, facecolor="white"); plt.close(fig)
    if (O / n).stat().st_size > 9.5e5: Image.open(O / n).convert("P", palette=Image.ADAPTIVE, colors=128).save(O / n, optimize=True)
    print(n, (O / n).stat().st_size)
p = gpd.read_parquet(Path(os.environ["HF_DATA"]) / "jp-admin-2026-09/data/prefectures.parquet"); from shapely import MultiPolygon, Polygon
def clean(g):  # 県の中に残る細い区画線を消す: 少し太らせてつなぎ、穴を捨てる
    g = g.buffer(.004).buffer(-.003).simplify(.004); return MultiPolygon([Polygon(q.exterior) for q in (g.geoms if hasattr(g, "geoms") else [g]) if q.area > 2e-4])
p["geometry"] = p.geometry.apply(clean)
fig = plt.figure(figsize=(14.5, 12)); ax = fig.add_axes([.02, .05, .96, .86]); ax2 = fig.add_axes([.06, .6, .3, .26])
for a in (ax, ax2):
    p.plot(ax=a, color="#ececec", edgecolor="#aaaaaa", lw=.5); a.scatter(s.lon, s.lat, s=13, color=B, lw=0); a.set_aspect(1.22); a.set_xticks([]); a.set_yticks([])
    for q in a.spines.values(): q.set_visible(a is ax2)
ax.set_xlim(128.2, 146); ax.set_ylim(30.8, 45.7); ax2.set_xlim(126.2, 130.4); ax2.set_ylim(25.9, 29.2)
fig.text(.03, .94, "全国の道の駅 1,234 か所のうち、場所が分かる 1,186 か所", fontsize=27); fig.text(.03, .02, SRC, fontsize=13); save(fig, "map.png")
fig, ax = plt.subplots(figsize=(14.5, 8)); fig.subplots_adjust(.07, .16, .97, .85)
ax.bar(d.fy, d["add"], color=[N if 1996 <= y <= 1999 else B for y in d.fy]); ax.bar(d.fy, -d.cut, color="#444444")
for y in (1993, 1999, 2007, 2015, 2025): v = int(d.set_index("fy")["add"][y]); ax.text(y, v + 2, v, ha="center")
ax.axvspan(2003.5, 2005.5, color="#eeeeee", zorder=0); ax.text(2004.5, 100, "市町村の合併が\nいちばん多い年度", ha="center", fontsize=15); ax.text(1997.5, 97, "4年度で 318 か所", ha="center", color=N)
ax.set_ylabel("登録した数 (下は取り消した数)"); ax.set_xlabel("年度 (2026年度は9月まで)"); fig.text(.03, .92, "道の駅が増えた年: いちばん多いのは始まりの年、山は 1996〜1999 年度", fontsize=24); fig.text(.03, .03, "出典: 国土交通省「道の駅」登録の経緯、総務省 市町村合併資料集 を集計", fontsize=13); save(fig, "years.png")
fig, ax = plt.subplots(figsize=(14.5, 8)); fig.subplots_adjust(.07, .16, .97, .85); ax.hist(s.next.clip(upper=39.9), bins=np.arange(0, 41, 2), color=B, rwidth=.92); m = s.next.median(); ax.axvline(m, color=N, lw=3); ax.text(m + .5, ax.get_ylim()[1] * .95, f"真ん中の値 {m:.1f} km", color=N)
ax.set_xlabel("いちばん近い、ほかの道の駅までの直線距離 (km)。右端は 38 km 以上"); ax.set_ylabel("道の駅の数"); fig.text(.03, .92, "となりの道の駅まで、半分は 10 km 以内", fontsize=26); fig.text(.03, .03, SRC, fontsize=13); save(fig, "distance.png")
e = [0, 1e3, 3e3, 1e4, 3e4, 1e5, 1e9]; L = ["1,000人未満", "1,000〜3,000", "3,000〜1万", "1万〜3万", "3万〜10万", "10万人以上"]
a = np.histogram(s.pop5, e)[0] / len(s) * 100; b = np.histogram(r.pop5, e, weights=r.w)[0] / r.w.sum() * 100
fig, ax = plt.subplots(figsize=(14.5, 8)); fig.subplots_adjust(.07, .2, .97, .85); x = np.arange(6); ax.bar(x - .2, a, .38, color=B, label="道の駅"); ax.bar(x + .2, b, .38, color=G, label="同じ種類の道の、無作為の場所")
for i in x: ax.text(i - .2, a[i] + .5, f"{a[i]:.0f}%", ha="center"); ax.text(i + .2, b[i] + .5, f"{b[i]:.0f}%", ha="center", color="#666666")
ax.set_xticks(x, L); ax.set_xlabel("半径 5 km に住む人の数"); ax.set_ylabel("割合 (%)"); ax.legend(frameon=False); fig.text(.03, .92, "道の駅は、人が多すぎる所にも、少なすぎる所にも少ない", fontsize=26); fig.text(.03, .03, SRC + "。人口: 2020年国勢調査", fontsize=12); save(fig, "people.png")
print("人口の区分", a.round(1), b.round(1))
def tile(l, z, x, y):
    q = C / f"gsi/{l}/{z}/{x}/{y}.jpg"; no = q.with_suffix(".404")
    if no.exists(): return None
    if not q.exists():
        q.parent.mkdir(parents=True, exist_ok=True)
        try: q.write_bytes(urllib.request.urlopen(f"https://cyberjapandata.gsi.go.jp/xyz/{l}/{z}/{x}/{y}.jpg", timeout=30).read()); time.sleep(.2)
        except urllib.error.HTTPError as err:
            if err.code == 404: no.touch(); return None
            raise
    return Image.open(q).convert("RGB")
def crop(l, lat, lon, size, z=17):
    n = 2 ** z * 256; px = (lon + 180) / 360 * n; py = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n; h = size / (156543.03 * math.cos(math.radians(lat)) / 2 ** z) / 2
    x0, y0, x1, y1 = [int(v // 256) for v in (px - h, py - h, px + h, py + h)]; im = Image.new("RGB", ((x1 - x0 + 1) * 256, (y1 - y0 + 1) * 256), "#777777"); k = 0
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            t = tile(l, z, x, y)
            if t: im.paste(t, ((x - x0) * 256, (y - y0) * 256)); k += 1
    return im.crop(tuple(int(v) for v in (px - h - x0 * 256, py - h - y0 * 256, px + h - x0 * 256, py + h - y0 * 256))).resize((760, 760)), k
q = s.set_index("name")
for nm, title, out, m in (("川場田園プラザ", "群馬県川場村 道の駅 川場田園プラザ", "photo-kawaba.png", 600), ("いちかわ", "千葉県市川市 道の駅 いちかわ", "photo-ichikawa.png", 500), ("掛合の里", "島根県雲南市 道の駅 掛合の里", "photo-kakeya.png", 500)):
    fig, ax = plt.subplots(1, 2, figsize=(14.5, 8.4)); fig.subplots_adjust(.02, .07, .98, .84, wspace=.03)
    for a, (l, t) in zip(ax, (("gazo1", "1970年代の後半"), ("seamlessphoto", "最近の写真"))):
        im, k = crop(l, q.lat[nm], q.lon[nm], m); a.imshow(im); a.set_title(t, fontsize=22); a.axis("off"); print(nm, l, "枚", k)
    fig.text(.02, .94, title, fontsize=26); fig.text(.02, .02, f"出典: 国土地理院 地理院タイル (国土画像情報 1974〜1978年、全国最新写真) を加工。写真の一辺は {m} m", fontsize=14); save(fig, out)
