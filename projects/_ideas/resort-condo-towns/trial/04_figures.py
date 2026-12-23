"""確認用の図 6 枚を trial/out/ に出す。1 枚 1 MB 以下。先に 01、02、03 を実行しておく。

実行 (リポジトリの根で。DIR は jp-admin-2026-09 の data フォルダ):
    systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
      uv run --no-project --with matplotlib --with pillow --with shapely --with pyarrow python -I \
      projects/_ideas/resort-condo-towns/trial/04_figures.py DIR
空中写真と陰影起伏図は、地理院タイルを 1 枚ずつ順に取り、tmp/.cache に残す。
"""
import csv, io, json, math, sys, time, urllib.request
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pyarrow.parquet as pq
from PIL import Image, ImageDraw, ImageFont
from shapely import from_wkb
from shapely.geometry import shape

HERE = Path(__file__).resolve().parent
R, OUT, CACHE = HERE.parent / "research", HERE / "out", HERE.parents[3] / "tmp/.cache/resort-condo-towns"
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc"
matplotlib.font_manager.fontManager.addfont(FONT)
plt.rcParams.update({"font.family": "Noto Sans CJK JP", "font.size": 15, "axes.spines.top": False, "axes.spines.right": False})
RED, BLUE, GRAY = "#c8452f", "#2c6e9b", "#9aa3a8"
towns = list(csv.DictReader(open(R / "towns-1989.csv")))
yz = list(csv.DictReader(open(R / "yuzawa-1998.csv")))


def save(fig, name):
    fig.savefig(OUT / name, dpi=100, facecolor="white"); plt.close(fig)


def national():
    fig = plt.figure(figsize=(16, 9)); ax = fig.add_axes([0, 0, .64, .9]); ax.set_aspect(1.22); ax.axis("off")
    for g in pq.read_table(Path(sys.argv[1]) / "prefectures.parquet", columns=["geometry"])["geometry"].to_pylist():
        s = from_wkb(bytes(g)).simplify(.01)
        for p in getattr(s, "geoms", [s]):
            if p.area > .0008: ax.fill(*p.exterior.xy, fc="#e9ecea", ec="white", lw=.7)
    ax.set_xlim(134.4, 141.6); ax.set_ylim(33.1, 38.2)
    for t in towns:
        x, y, n = float(t["経度"]), float(t["緯度"]), int(t["戸数"])
        ax.scatter(x, y, s=n / 6, color=RED if t["町"] == "湯沢町" else BLUE, alpha=.7, lw=0)
    for t, dx, dy in ((towns[0], .3, .15), (towns[1], .35, -.12), (towns[2], -.25, -.04), (towns[4], .2, -.2)):
        ax.text(float(t["経度"]) + dx, float(t["緯度"]) + dy, t["町"], fontsize=19, ha="right" if dx < 0 else "left")
    b = fig.add_axes([.745, .1, .165, .76]); top = towns[:10][::-1]
    b.barh([t["町"] for t in top], [int(t["戸数"]) for t in top], color=[RED if t["町"] == "湯沢町" else BLUE for t in top])
    for i, t in enumerate(top): b.text(int(t["戸数"]) + 150, i, f'{int(t["戸数"]):,}戸 {t["棟数"]}棟', va="center", fontsize=13)
    b.set_xticks([]); b.spines["bottom"].set_visible(False); b.tick_params(axis="y", length=0, labelsize=12)
    fig.text(.03, .93, "リゾートマンションの戸数 (1989 年末、500 戸以上の 21 市町村)", fontsize=24)
    fig.text(.03, .03, "出典: 瀬口哲夫 (1995)「都市計画」199 号 表 1 (原資料は不動産経済研究所)。沖縄県の恩納村 520 戸は枠の外", fontsize=12, color="#555")
    save(fig, "national-map.png")


def years():
    a, h = defaultdict(int), defaultdict(int)
    for r in yz: (a if r["種別"] == "分譲" else h)[int(r["完成年"])] += int(r["戸数"])
    xs = range(1975, 1994); fig, ax = plt.subplots(figsize=(16, 9)); fig.subplots_adjust(top=.86, bottom=.13, left=.07, right=.97)
    ax.bar(xs, [a[x] for x in xs], color=RED, label="分譲"); ax.bar(xs, [h[x] for x in xs], bottom=[a[x] for x in xs], color=GRAY, label="オーナーズホテル")
    for x, t, y in ((1982, "1982 年\n上越新幹線", 2700), (1985, "1985 年 10 月\n関越自動車道が全通", 3300), (1987, "1987 年 6 月\nリゾート法", 2300), (1988, "1988 年 12 月\n新潟県の構想を承認", 3900)):
        ax.annotate(t, (x, a[x] + h[x] + 40), (x, y), ha="right" if x > 1982 else "center", fontsize=15, arrowprops=dict(arrowstyle="-", color="#666"))
    ax.set_xticks(list(xs), [str(x) if x % 3 == 1 or x == 1993 else "" for x in xs]); ax.set_ylabel("完成した戸数"); ax.legend(frameon=False, loc="upper left"); ax.set_ylim(0, 4400)
    fig.text(.03, .93, "湯沢町のリゾートマンションは、いつ完成した？ (58 棟、14,695 戸)", fontsize=24)
    fig.text(.03, .03, "出典: 湯沢町「大好き湯沢」の建築状況図 (1998 年 4 月 1 日現在) から集計。売り出しの山は 1988 年で、完成より早い", fontsize=12, color="#555")
    save(fig, "yuzawa-years.png")


def compare():
    fig, axs = plt.subplots(1, 3, figsize=(16, 9)); fig.subplots_adjust(top=.76, bottom=.14, wspace=.45, left=.07, right=.96)
    for ax, t, names, v, note in (
        (axs[0], "建物の数", ["湯沢町", "熱海市"], [57, 158], "棟"),
        (axs[1], "部屋の数 (全部)", ["湯沢町", "熱海市"], [15000, 14906], "戸"),
        (axs[2], "住む人の登録が無い部屋", ["湯沢町", "熱海市"], [11959, 9707], "戸")):
        ax.bar(names, v, color=[RED, BLUE], width=.6); ax.set_title(t, fontsize=20, pad=26); ax.set_yticks([]); ax.spines["left"].set_visible(False); ax.tick_params(length=0, labelsize=18)
        for i, k in enumerate(v):
            pre = "約 " if k == 15000 else "少なくとも\n約 " if k == 11959 else ""
            ax.text(i, k, f"{pre}{12000 if k == 11959 else k:,}{note}", ha="center", va="bottom", fontsize=17)
        ax.set_ylim(0, max(v) * 1.15)
    fig.text(.03, .92, "湯沢町と熱海市は、何を数えるかで順番が変わる", fontsize=24)
    fig.text(.03, .03, "出典: 湯沢町 観光戦略会議 (2025 年)、建築状況図 (1998 年)、DX 推進計画 (2025 年) / 熱海市マンション管理適正化推進計画 (2023 年の数)。\n熱海市は住むためのマンションも含む。湯沢町の右の数は、ホテルの部屋と、住民 1,740 人を 1 人 1 戸とみなして引いた下限", fontsize=12, color="#555")
    save(fig, "yuzawa-atami.png")


def pix(lat, lon, z):
    n = 2**z * 256; return (lon + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n


def mosaic(layer, ext, lat, lon, z, w, h):
    X, Y = (int(v) for v in pix(lat, lon, z)); im = Image.new("RGB", (w, h), "gray"); (CACHE / "photo").mkdir(exist_ok=True)
    for tx in range((X - w // 2) // 256, (X + w // 2) // 256 + 1):
        for ty in range((Y - h // 2) // 256, (Y + h // 2) // 256 + 1):
            p = CACHE / "photo" / f"{layer}-{z}-{tx}-{ty}.{ext}"
            if not p.exists(): p.write_bytes(urllib.request.urlopen(f"https://cyberjapandata.gsi.go.jp/xyz/{layer}/{z}/{tx}/{ty}.{ext}", timeout=60).read()); time.sleep(.05)
            im.paste(Image.open(io.BytesIO(p.read_bytes())).convert("RGB"), (tx * 256 - X + w // 2, ty * 256 - Y + h // 2))
    return im


def aerial(name, title, lat, lon):
    W, H = 795, 790; im = Image.new("RGB", (1600, 900), "white"); d = ImageDraw.Draw(im); f = lambda s: ImageFont.truetype(FONT, s)
    for i, (l, t) in enumerate((("gazo1", "1974〜1978 年"), ("seamlessphoto", "最近の写真"))):
        im.paste(mosaic(l, "jpg", lat, lon, 16, W, H), (i * 805, 60)); d.rectangle((i * 805, 60, i * 805 + 215, 105), fill="white"); d.text((i * 805 + 10, 63), t, font=f(26), fill="black")
    m = 500 / (156543.03 * math.cos(math.radians(lat)) / 2**16); d.rectangle((1570 - m, 822, 1570, 828), fill="white"); d.text((1570 - m, 785), "500 m", font=f(24), fill="white")
    d.text((15, 10), title, font=f(30), fill="black"); d.text((15, 860), "出典: 国土地理院 (地理院タイル 空中写真 1974〜1978 年、全国最新写真 (シームレス)) を加工して作成", font=f(20), fill="#444")
    q = im.quantize(200, method=Image.Quantize.MEDIANCUT, dither=Image.Dither.NONE); q.save(OUT / name, optimize=True)


def sites():
    lat, lon, z, W, H = 36.865, 138.815, 12, 900, 1000; im = mosaic("hillshademap", "png", lat, lon, z, W, H).point(lambda v: 120 + v * 135 // 255); d = ImageDraw.Draw(im); X, Y = pix(lat, lon, z)
    f = lambda s: ImageFont.truetype(FONT, s); n = 0
    for ft in json.loads((CACHE / "buildings/湯沢町.geojson").read_text())["features"]:
        c = shape(ft["geometry"]).centroid; x, y = pix(c.y, c.x, z); x, y = x - X + W / 2, y - Y + H / 2; d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=RED, outline="white"); n += 1
    s = {k: [r for r in yz if r["地区"] == k] for k in ("湯沢・神立", "岩原", "中里", "苗場")}
    for k, la, lo, dx, dy in (("湯沢・神立", 36.936, 138.800, -230, -60), ("岩原", 36.938, 138.850, 30, -70), ("中里", 36.900, 138.860, 30, -10), ("苗場", 36.795, 138.800, 35, -40)):
        x, y = pix(la, lo, z); x, y = x - X + W / 2 + dx, y - Y + H / 2 + dy; t = f"{k}\n{len(s[k])}棟 {sum(int(r['戸数']) for r in s[k]):,}戸"
        d.multiline_text((x, y), t, font=f(27), fill="black", stroke_width=4, stroke_fill="white")
    bg = Image.new("RGB", (W, H + 110), "white"); bg.paste(im, (0, 55)); e = ImageDraw.Draw(bg); e.text((12, 6), "湯沢町のリゾートマンションがある 4 つの地区", font=f(30), fill="black")
    e.text((12, H + 60), f"赤い点: 3 階以上のおもな建物 {n} 棟 (ホテルや学校も入る)。戸数は町の図 (1998 年)\n出典: 国土地理院 (陰影起伏図、最適化ベクトルタイル) を加工して作成", font=f(17), fill="#444")
    bg.quantize(160, method=Image.Quantize.FASTOCTREE).save(OUT / "yuzawa-sites.png", optimize=True)


national(); years(); compare(); sites()
aerial("aerial-iwappara.png", "湯沢町 岩原のふもと: 田んぼだった所に高い建物が並ぶ", 36.930, 138.842)
aerial("aerial-naeba.png", "湯沢町 苗場 (浅貝): 都市計画の区域の外にある山の街道の集落", 36.787, 138.793)
for p in OUT.glob("*.png"): print(p.name, p.stat().st_size // 1000, "KB")
