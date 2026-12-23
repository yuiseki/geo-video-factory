"""確認用の図を 4 枚作る。03_main_use.py の後に実行する。

再現の手順 (リポジトリの根で):
  ESTAT=<令和2年国勢調査 小地域境界の parquet フォルダ> systemd-run --user --scope -q -p MemoryMax=5G \
    -p MemorySwapMax=0 -p CPUQuota=250% -- python3 projects/_ideas/former-rail-yards/trial/04_figures.py [map shapes pairs system]
出る物: out/map.png (いまの使い道の地図)、out/shapes.png (同じ縮尺の 6 か所)、out/pairs.png (昔と今の空中写真)、out/system.png (運び方の図)
空中写真は国土地理院の地理院タイル (gazo1、gazo2、seamlessphoto) を切り出して加工した。
"""
import csv
import json
import math
import os
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from matplotlib import font_manager
from matplotlib.lines import Line2D
from PIL import Image

from tiles import crop

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
CACHE = HERE.parents[3] / "tmp/.cache/former-rail-yards"
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc"
font_manager.fontManager.addfont(FONT)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT).get_name()
BG, LAND, INK, SUB = "#10141c", "#2b3342", "#e8ebf0", "#aab4c4"
COL = {"線路": "#4fc3f7", "街": "#ff9f43", "工場と倉庫": "#ba8cff", "空き地と草木": "#7ddc6f"}
Y = json.loads((CACHE / "yards.json").read_text())
ROWS = {r["name"]: r for r in csv.DictReader(open(HERE.parent / "research/main_use.csv"))}


def centre(n):
    r = Y[n]["ring"]
    return (min(p[0] for p in r) + max(p[0] for p in r)) / 2, (min(p[1] for p in r) + max(p[1] for p in r)) / 2


def save(fig, name):
    p = OUT / name
    fig.savefig(p, facecolor=BG)
    plt.close(fig)
    im = Image.open(p).convert("RGB")
    if p.stat().st_size > 1_000_000:
        im.quantize(256, dither=Image.Dither.FLOYDSTEINBERG).save(p, optimize=True)
    while p.stat().st_size > 1_000_000:
        im = im.resize((int(im.width * .9), int(im.height * .9)), Image.LANCZOS)
        im.quantize(256, dither=Image.Dither.FLOYDSTEINBERG).save(p, optimize=True)
    print(name, Image.open(p).size, p.stat().st_size)


def pref():
    import geopandas as gpd
    import pandas as pd
    f = CACHE / "pref.parquet"
    if not f.exists():
        parts = []
        for p in sorted(Path(os.environ["ESTAT"]).glob("*.parquet")):
            d = pd.read_parquet(p, columns=["geometry", "HCODE"])
            d = d[d.HCODE != 8154]  # 水面の調査区を除く
            g = gpd.GeoDataFrame(geometry=gpd.GeoSeries.from_wkb(d.geometry), crs=4326)
            g = g.set_geometry(g.geometry.simplify(0.003).buffer(0.002))
            parts.append(gpd.GeoDataFrame(geometry=[g.geometry.union_all().simplify(0.006)], crs=g.crs))
        pd.concat(parts).to_parquet(f)
    return gpd.read_parquet(f)


AWAY = {"新小岩": (56, 2), "田端": (58, -22), "大宮": (-56, 26), "武蔵野": (50, 24), "新鶴見": (-34, 6), "塩浜": (34, -26), "沼津": (6, -34), "静岡": (4, -52),
        "高崎": (-30, 30), "竜華": (14, -56), "吹田": (-14, 46), "東灘": (-12, -50), "姫路": (-8, 34), "梅小路": (-8, 66), "米原": (10, 40), "稲沢": (22, -26), "亀山": (30, -40),
        "門司": (-34, 60), "東折尾": (-62, 32), "幡生": (16, 62), "香椎": (-54, 6), "鳥栖": (-46, -14), "熊本": (-34, -14), "新南陽": (6, -34), "東広島": (6, 38), "岡山": (-4, 62),
        "新津": (32, 14), "新潟": (-34, 10), "長岡": (30, -20), "直江津": (-40, 6), "富山": (-34, 14), "苫小牧": (24, -24), "東室蘭": (-46, 14), "五稜郭": (-40, 0), "酒田": (-32, 0)}


def draw_map():
    fig = plt.figure(figsize=(19.2, 10.8), dpi=100, facecolor=BG)
    ax = fig.add_axes([0.22, 0, 0.78, 1], facecolor=BG)
    pref().plot(ax=ax, color=LAND, edgecolor="#3b465a", linewidth=.5)
    for n, r in ROWS.items():
        lo, la = centre(n)
        ax.plot(lo, la, "o", ms=6 + math.sqrt(float(r["area_ha"])) * 1.25, color=COL[r["main_use"]], mec=BG, mew=1.2, zorder=5)
        dx, dy = AWAY.get(n, (15, 0))
        ax.annotate(n, (lo, la), (dx, dy), textcoords="offset points", ha="right" if dx < 0 else "left", va="center", fontsize=16, color=INK, zorder=6,
                    arrowprops=dict(arrowstyle="-", color="#8b96aa", lw=.8) if n in AWAY else None)
    ax.set(xlim=(128.6, 145.9), ylim=(31.0, 45.6), aspect=1.24)
    ax.axis("off")
    fig.text(.025, .93, "国鉄の大きな操車場 42か所の、いまのいちばん広い使い道", fontsize=36, color=INK)
    y = .84
    for k, lab in (("線路", "線路や貨物の駅のまま"), ("街", "街 (家、店、病院、公園など)"), ("工場と倉庫", "工場と倉庫"), ("空き地と草木", "草木の土地")):
        c = sum(r["main_use"] == k for r in ROWS.values())
        fig.text(.025, y, "●", fontsize=30, color=COL[k], va="center")
        fig.text(.05, y, f"{lab}  {c}か所", fontsize=25, color=INK, va="center")
        y -= .058
    fig.text(.025, y - .005, "丸の大きさは 1970年代の構内の広さ", fontsize=18, color=SUB, va="center")
    fig.text(.025, .035, "構内は国土地理院の空中写真 (1974〜83年) から読み取り、\n使い道は OpenStreetMap (2026年8月) と空中写真の目視\n© OpenStreetMap contributors (ODbL)\n海岸線は令和2年国勢調査の境界データを加工", fontsize=14, color=SUB)
    save(fig, "map.png")


def strip(n, layer, metres, W=1500, hm=640, z=None):
    """構内の長い向きを横にして、metres (m) x hm (m) を切り出す。北や東が右になる向き。"""
    lo, la = centre(n)
    kx, ky = 111320 * math.cos(math.radians(la)), 110940
    xy = np.array([((x - lo) * kx, (y - la) * ky) for x, y in Y[n]["ring"]])
    u = np.linalg.svd(xy - xy.mean(0), full_matrices=False)[2][0]
    if u[0] < 0:
        u = -u
    v = np.array([-u[1], u[0]])
    t, q = xy @ u, xy @ v
    c = u * (t.max() + t.min()) / 2 + v * (q.max() + q.min()) / 2
    m = metres / W
    H = int(hm / m)
    X, V = np.meshgrid((np.arange(W) - W / 2) * m, (H / 2 - np.arange(H)) * m)
    P = X[..., None] * u + V[..., None] * v
    side = math.hypot(metres, hm) * 1.02
    N = min(3400, int(side / 1.2))
    im, _ = crop(layer, lo + c[0] / kx, la + c[1] / ky, side, N, z or (17 if side < 3300 and layer != "gazo1" else 16))
    a = np.array(im.convert("RGB"))
    A = a[((.5 - P[..., 1] / side) * N).astype(int).clip(0, N - 1), ((P[..., 0] / side + .5) * N).astype(int).clip(0, N - 1)]
    ring = [(((p - c) @ u) / m + W / 2, H / 2 - ((p - c) @ v) / m) for p in xy]
    return A, ring


def draw_shapes():
    names = [("武蔵野", "埼玉"), ("吹田", "大阪"), ("岩見沢", "北海道"), ("新鶴見", "神奈川"), ("大宮", "埼玉"), ("長町", "宮城")]
    fig = plt.figure(figsize=(19.2, 10.8), dpi=100, facecolor=BG)
    fig.text(.02, .945, "同じ縮尺で並べた、国鉄の操車場 6か所", fontsize=34, color=INK)
    for i, (n, p) in enumerate(names):
        ax = fig.add_axes([.17, .795 - i * .147, .81, .14])
        A, ring = strip(n, "gazo1", 4700, 1600, 456, 16)
        ax.imshow(A)
        x, y = zip(*(ring + ring[:1]))
        ax.plot(x, y, color="#ffe14d", lw=2)
        ax.set(xlim=(0, A.shape[1]), ylim=(A.shape[0], 0))
        ax.axis("off")
        fig.text(.02, .885 - i * .147, n, fontsize=28, color=INK, va="center")
        fig.text(.02, .84 - i * .147, f"{p}  長さ {Y[n]['length'] / 1000:.1f} km", fontsize=18, color=SUB, va="center")
    k = .81 / 4700
    fig.add_artist(Line2D([.17, .17 + 1000 * k], [.042, .042], color=INK, lw=5))
    fig.text(.17 + 1000 * k + .01, .042, "1 km", fontsize=20, color=INK, va="center")
    fig.text(.98, .025, "国土地理院 地理院タイル (空中写真 1974〜78年) を加工", fontsize=15, color=SUB, ha="right")
    save(fig, "shapes.png")


def draw_pairs():
    names = [("武蔵野", "店と街", 4500), ("鳥栖", "サッカーの競技場", 2500), ("五稜郭", "住宅地", 1400), ("岡山", "貨物の駅と公園", 2700)]
    fig = plt.figure(figsize=(19.2, 14.4), dpi=80, facecolor=BG)
    fig.text(.02, .962, "操車場の昔と今", fontsize=36, color=INK)
    fig.text(.335, .935, "1974〜83年", fontsize=22, color=SUB, ha="center")
    fig.text(.785, .935, "最近", fontsize=22, color=SUB, ha="center")
    for i, (n, use, m) in enumerate(names):
        for j, layer in enumerate(("gazo2" if n == "岡山" else "gazo1", "seamlessphoto")):
            ax = fig.add_axes([.112 + j * .445, .712 - i * .227, .438, .215])
            A, _ = strip(n, layer, m, 900, m * .368, 16 if m > 2000 else 17)
            ax.imshow(A, aspect="auto")
            ax.axis("off")
        fig.text(.01, .84 - i * .227, n, fontsize=28, color=INK, va="center")
        fig.text(.01, .805 - i * .227, "\n".join(use[k:k + 6] for k in range(0, len(use), 6)), fontsize=17, color=COL["街"] if n != "岡山" else COL["線路"], va="top")
    fig.text(.99, .008, "国土地理院 地理院タイル (空中写真) を加工。横の長さは場所ごとに違う", fontsize=15, color=SUB, ha="right")
    save(fig, "pairs.png")


def draw_system():
    fig = plt.figure(figsize=(19.2, 10.8), dpi=100, facecolor=BG)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set(xlim=(0, 192), ylim=(0, 108))
    ax.axis("off")
    ax.text(5, 99, "貨車の運び方は、1984年2月に変わった", fontsize=36, color=INK, va="center")
    c = ["#ff9f43", "#4fc3f7", "#7ddc6f"]

    def car(x, y, col, w=4.2):
        ax.add_patch(plt.Rectangle((x, y - 1.5), w, 3, color=col))

    def node(x, y, t, big=False):
        ax.add_patch(plt.Circle((x, y), 4.6 if big else 2.6, color="#e8ebf0" if big else "#8b96aa"))
        ax.text(x, y - (9 if big else 6), t, fontsize=19 if big else 16, color=INK, ha="center", va="center")
    ax.text(5, 87, "それまで: 操車場で何度も並べ替えて、駅から駅へ送る", fontsize=25, color=INK, va="center")
    for i in range(3):
        ax.plot([12, 48], [76 - i * 12, 64], color="#55607a", lw=3)
        ax.plot([144, 180], [64, 76 - i * 12], color="#55607a", lw=3)
        node(12, 76 - i * 12, "")
        node(180, 76 - i * 12, "")
        car(24, 76 - i * 12 + (-1 + i) * 4.6, c[i])
        car(163, 76 - i * 12 + (-1 + i) * 4.6, c[i])
    ax.plot([48, 144], [64, 64], color="#55607a", lw=3)
    for x in (48, 96, 144):
        node(x, 64, "操車場", True)
    for s, o in ((60, (0, 1, 2)), (108, (2, 0, 1))):
        for k, i in enumerate(o):
            car(s + k * 5.2, 68, c[i])
    ax.text(96, 77, "ばらして、行き先ごとにつなぎ直す", fontsize=19, color="#ffe14d", ha="center")
    ax.text(12, 45, "近くの駅", fontsize=16, color=SUB, ha="center")
    ax.text(180, 45, "近くの駅", fontsize=16, color=SUB, ha="center")
    ax.text(5, 33, "それから: 大きな貨物の駅どうしを、途中で並べ替えずに直行する", fontsize=25, color=INK, va="center")
    ax.plot([20, 172], [19, 19], color="#4fc3f7", lw=5)
    node(20, 19, "貨物の駅", True)
    node(172, 19, "貨物の駅", True)
    for k in range(9):
        car(74 + k * 5.2, 23, c[0])
    ax.text(187, 3.5, "国会の会議録 (1983年10月、1984年4月) と昭和58年 運輸白書をもとに作図", fontsize=15, color=SUB, ha="right", va="center")
    save(fig, "system.png")


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    for k in sys.argv[1:] or ["map", "shapes", "pairs", "system"]:
        {"map": draw_map, "shapes": draw_shapes, "pairs": draw_pairs, "system": draw_system}[k]()
