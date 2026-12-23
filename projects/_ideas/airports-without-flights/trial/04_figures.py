"""図 5 枚を trial/out/ に PNG で書く (1 枚 1 MB 以下)。

入力: research/airports_all.csv (03 の出力)、research/ended.csv (最後の定期便の年。手で書いた表、出典は findings.md)、
  <pref> 行政区域 jp-admin の prefectures.parquet (国土数値情報 N03 から作った物、CC BY 4.0)
写真: 地理院タイル (国土地理院) の全国最新写真 seamlessphoto。1 枚ずつ順に取り、<cache>/tiles に置く。
使い方 (メモリと CPU の上限を付けて):
  uv run --no-project --with geopandas --with pyarrow --with matplotlib --with pillow python -I projects/_ideas/airports-without-flights/trial/04_figures.py <cache> <pref>
"""
import csv, io, math, sys, time, urllib.request
from pathlib import Path
import geopandas as gpd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
C = Path(sys.argv[1]); PREF = sys.argv[2]; H = Path(__file__).resolve().parent; O = H / "out"
plt.rcParams.update({"font.family": "Noto Sans CJK JP", "font.size": 16})
RED, BL, OR, GR, SEA, LAND = "#c8323c", "#1f6f9f", "#d98a1c", "#8a8f98", "#dcebf2", "#e6e0cd"
A = list(csv.DictReader(open(H.parent / "research/airports_all.csv")))
for a in A:
    a["runway_m"] = int(a["runway_m"]); a["lon"] = float(a["lon"]); a["lat"] = float(a["lat"])
COL = {"便あり": BL, "A": RED, "閉": RED, "境目": OR, "隣": GR}


def save(f, name, dpi=80):
    f.savefig(O / name, dpi=dpi); plt.close(f)
    im = Image.open(O / name).convert("RGB").quantize(200); im.save(O / name, optimize=True)
    print(name, im.size, (O / name).stat().st_size // 1024, "KB")


# 1 地図
g = gpd.read_parquet(PREF, columns=["geometry"]); g["geometry"] = g.simplify(.006)
f = plt.figure(figsize=(19.2, 10.8)); f.patch.set_facecolor("white")
OFF = {"礼文": (-.3, .25, "right"), "佐渡": (-.35, .15, "right"), "福井": (-.35, .3, "right"), "岡南": (-.2, .95, "right"), "八尾": (.35, -1.0, "left"), "大分県央": (.5, -.75, "left"), "小値賀": (-.35, .45, "right"), "上五島": (-.45, -.75, "right"),
       "伊江島": (.1, .45, "left"), "慶良間": (.1, -.45, "right"), "粟国": (-.2, .3, "right"), "波照間": (.2, -.3, "left")}
def panel(box, x0, x1, y0, y1, names):
    ax = f.add_axes(box); g.plot(ax=ax, color=LAND, edgecolor=LAND, lw=.3); ax.set_facecolor(SEA)
    ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.set_aspect(1 / math.cos(math.radians((y0 + y1) / 2))); ax.set_xticks([]); ax.set_yticks([]); ax.set_xlabel(""); ax.set_ylabel("")
    for a in sorted(A, key=lambda a: a["group"] != "便あり"):
        if x0 < a["lon"] < x1 and y0 < a["lat"] < y1 and a["group"] != "隣":
            hot = a["group"] != "便あり"
            ax.plot(a["lon"], a["lat"], "o", ms=15 if hot else 7, color=COL[a["group"]], mec="white", zorder=6 if hot else 4)
            if a["short"] in names:
                dx, dy, ha = OFF[a["short"]]
                ax.annotate(a["short"], (a["lon"], a["lat"]), (a["lon"] + dx, a["lat"] + dy), ha=ha, va="center", fontsize=23, weight="bold", color=COL[a["group"]], zorder=8,
                            arrowprops=dict(arrowstyle="-", color=COL[a["group"]]), bbox=dict(fc="white", ec="none", alpha=.85, pad=1.5))
panel([.36, .03, .63, .94], 127.2, 146.3, 30.0, 45.8, {k for k in OFF} - {"伊江島", "慶良間", "粟国", "波照間"})
panel([.02, .06, .32, .40], 123.2, 131.6, 23.8, 28.6, {"伊江島", "慶良間", "粟国", "波照間"})
f.text(.02, .90, "空港なのに、定期の旅客便が無い", fontsize=36, weight="bold")
f.text(.02, .815, "全国 97 の空港のうち 10", fontsize=40, weight="bold", color=RED)
for i, (c, t) in enumerate([(RED, "定期便が無い 10 (礼文は空港そのものが休止中)"), (OR, "決まった曜日の便はあるが、不定期で飛ぶ 2"), (BL, "定期便がある 84")]):
    f.text(.025, .74 - i * .05, "●", color=c, fontsize=24); f.text(.05, .74 - i * .05, t, fontsize=20)
f.text(.02, .55, "ほかに、新千歳空港の隣の千歳飛行場も一覧に載る。\n2026年12月24日に確認。", fontsize=17, color="#444")
f.text(.02, .012, "国土交通省 空港一覧、空港管理状況調書 (令和7年度) を加工。位置 © OpenStreetMap contributors。行政区域 jp-admin (CC BY 4.0)", fontsize=12.5)
save(f, "map.png")

# 2 便が消えた年
E = list(csv.DictReader(open(H.parent / "research/ended.csv")))
f, ax = plt.subplots(figsize=(19.2, 10.8)); n = len(E)
for i, e in enumerate(E):
    y = n - i; s, t = float(e["open"]), e["ended"]
    if t:
        t = float(t); un = e["sure"] == "0"
        ax.plot([s, t], [y, y], lw=15, color=BL, alpha=.35 if un else .85, solid_capstyle="butt")
        ax.plot([t, 2027], [y, y], lw=5, color=RED, alpha=.55); ax.plot(t, y, "o", ms=17, color=RED, mec="white", zorder=5)
    else:
        ax.plot([s, 2027], [y, y], lw=5, color=GR, alpha=.7)
    ax.text(1953.3, y, e["name"], ha="right", va="center", fontsize=24, weight="bold"); ax.text(2028, y, e["note"], va="center", fontsize=17)
ax.set_xlim(1954, 2027); ax.set_ylim(.3, n + .9); ax.set_yticks([]); ax.set_xticks(range(1960, 2027, 10)); ax.set_xticklabels([f"{y}年" for y in range(1960, 2027, 10)], fontsize=18)
for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
ax.grid(axis="x", alpha=.3); ax.set_title("定期便は、いつ消えた？", fontsize=36, weight="bold", loc="left", pad=16)
f.text(.10, .035, "青: 空港の供用から定期便があった年まで (途中の運休を含む)。薄い青: 年が公的な資料で未確認。灰: 定期便を公的な資料で確かめられない。出典は findings.md", fontsize=14.5)
f.subplots_adjust(left=.10, right=.74, top=.91, bottom=.11); save(f, "vanish_years.png")

# 3 滑走路の比べ
S = sorted([a for a in A if a["runway_m"] <= 1500 and a["group"] != "隣"], key=lambda a: (a["runway_m"], a["group"] != "便あり", a["group"]))
f, ax = plt.subplots(figsize=(19.2, 12))
for i, a in enumerate(S):
    y = len(S) - i; ax.barh(y, a["runway_m"], color=COL[a["group"]], height=.72); ax.text(-15, y, a["short"], ha="right", va="center", fontsize=17); ax.text(a["runway_m"] + 10, y, f"{a['runway_m']:,} m", va="center", fontsize=15)
for x, t in [(366, "DHC-6 (19人乗り)\n短い離陸 366 m"), (1107, "ATR42-600 (48人乗り)\nいちばん重い時の離陸 1,107 m")]:
    ax.axvline(x, color="#222", ls="--", lw=2); ax.text(x + 8, len(S) + 1.75, t, fontsize=16, va="center")
ax.set_xlim(0, 1650); ax.set_ylim(.3, len(S) + 2.9); ax.set_yticks([]); ax.set_xlabel("滑走路の長さ (m)")
for s in ("top", "right", "left"): ax.spines[s].set_visible(False)
ax.set_title("1,500 m 以下の滑走路を持つ 28 の空港", fontsize=32, weight="bold", loc="left", pad=12)
for i, (c, t) in enumerate([(BL, "定期便がある"), (RED, "定期便が無い"), (OR, "不定期で飛ぶ")]): ax.text(1390, len(S) - .5 - i * 1.3, "■ " + t, color=c, fontsize=21, weight="bold")
f.text(.02, .012, "国土交通省 空港一覧 (令和8年9月1日)、De Havilland Canada と ATR の仕様書 (標準の気温、海面の高さ)。八尾は長いほうの滑走路", fontsize=14)
f.subplots_adjust(left=.09, right=.98, top=.93, bottom=.08); print("短い空港", len(S)); save(f, "runways.png", 75)

# 4 佐渡と神津島 (着陸でなく人口と便)
P = [("佐渡島", 51492, 0, 890), ("礼文島", 2509, 0, 800), ("神津島", 1855, 25431, 800), ("新島", 1967, 34004, 800), ("奥尻島", 2410, 15785, 1500), ("北大東島", None, 21333, 1500)]
P = [p for p in P if p[1]]
f, ax = plt.subplots(1, 2, figsize=(19.2, 8.6))
for k, (t, u) in enumerate([("島に住む人 (2020年)", "人"), ("空港の乗り降り (2025年度)", "人")]):
    for i, p in enumerate(P):
        v = p[1 + k]; ax[k].barh(len(P) - i, v, color=RED if p[2] == 0 else BL, height=.65); ax[k].text(v + 600, len(P) - i, f"{v:,} {u}", va="center", fontsize=22)
        if k == 0: ax[k].text(-900, len(P) - i, f"{p[0]}\n滑走路 {p[3]:,} m", ha="right", va="center", fontsize=20)
    ax[k].set_title(t, fontsize=27, weight="bold", loc="left"); ax[k].set_xlim(0, 64000 if k == 0 else 43000); ax[k].set_yticks([]); ax[k].set_xticks([])
    for s in ax[k].spines.values(): s.set_visible(False)
f.text(.02, .02, "令和2年国勢調査 (250 m 人口メッシュを島ごとに合計)、国土交通省 空港管理状況調書 (令和7年度) を加工", fontsize=15); f.subplots_adjust(left=.11, right=.99, top=.9, bottom=.08, wspace=.05); save(f, "islands.png", 75)


# 5 空中写真
def tile(z, x, y):
    p = C / "tiles" / f"{z}_{x}_{y}.jpg"
    if not p.exists():
        time.sleep(.15); q = urllib.request.Request(f"https://cyberjapandata.gsi.go.jp/xyz/seamlessphoto/{z}/{x}/{y}.jpg", headers={"User-Agent": "geo-research/1.0"}); p.write_bytes(urllib.request.urlopen(q, timeout=30).read())
    return Image.open(io.BytesIO(p.read_bytes())).convert("RGB")
def crop(lo, la, w, size=620, z=16):
    n = 2 ** z * 256; m = 40075017 * math.cos(math.radians(la)) / n; px, py = (lo + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(la))) / math.pi) / 2 * n; h = w / m / 2
    x0, y0 = int((px - h) // 256), int((py - h) // 256); x1, y1 = int((px + h) // 256), int((py + h) // 256)
    im = Image.new("RGB", ((x1 - x0 + 1) * 256, (y1 - y0 + 1) * 256))
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1): im.paste(tile(z, x, y), ((x - x0) * 256, (y - y0) * 256))
    ox, oy = px - h - x0 * 256, py - h - y0 * 256
    return im.crop((int(ox), int(oy), int(ox + 2 * h), int(oy + 2 * h))).resize((size, size), Image.LANCZOS)
T = [("礼文", "800 m。空港は休止中"), ("佐渡", "890 m。片方の端は加茂湖"), ("上五島", "800 m。医師や急病の人を運ぶヘリ"), ("福井", "1,200 m。グライダーと防災ヘリ"), ("岡南", "1,200 m。小型機の訓練と撮影"), ("大分県央", "800 m。防災ヘリの基地")]
B = {a["short"]: a for a in A}; W = 1900
f, ax = plt.subplots(2, 3, figsize=(15, 11.2))
for a, (n, t) in zip(ax.flat, T):
    a.imshow(crop(B[n]["lon"], B[n]["lat"], W)); a.set_title(f"{n}　{t}", fontsize=17, weight="bold"); a.axis("off")
    a.plot([30, 30 + 500 / W * 620], [590, 590], color="white", lw=6); a.text(30, 575, "500 m", color="white", fontsize=16, weight="bold")
f.text(.01, .012, "出典: 地理院タイル 全国最新写真 (国土地理院) を加工して作成。どの写真も幅 1.9 km、上が北", fontsize=15); f.subplots_adjust(left=.01, right=.99, top=.95, bottom=.045, wspace=.03, hspace=.09); save(f, "photos.png", 68)
