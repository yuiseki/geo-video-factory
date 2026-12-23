"""全国の地図 out/map.png と、昔と今の空中写真 out/pair-*.png を作る。02_count.py の後に、リポジトリの根で実行する。

環境変数 PREF に、手元の都道府県界の parquet の場所を入れる。確かさ C の 9 つは地図に置かない。
自衛隊や米軍が使っている所は、点だけを街の位置に置き、写真は作らない。
"""
import csv
import importlib.util
import os
import sys
from collections import Counter
from pathlib import Path

import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.lines import Line2D
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from tiles import crop
OUT = HERE / "out"
F = "/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc"
font_manager.fontManager.addfont(F)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=F).get_name()
BG, LAND, INK = "#10141c", "#2b3342", "#e8ebf0"
STY = {"公園": ("#66d17a", "o"), "大学": ("#4fc3f7", "s"), "学校": ("#b39ddb", "^"), "自衛隊や米軍": ("#ff9f43", "D"), "病院や福祉": ("#f06292", "P"), "そのほか": ("#c9ced8", "X")}

# 名前が重なる街だけ、線を引いて離す: (点からの横, 縦)。単位はポイント
AWAY = {"金沢": (-34, 14), "鯖江": (-34, 6), "松江": (-34, 6), "高田": (34, 6), "高知": (6, -20), "和歌山": (24, -22), "福知山": (-44, 78), "篠山": (-112, 104), "京都": (-62, 118), "大津": (28, -104), "大阪": (-34, -92), "奈良": (4, -96), "姫路": (-6, -62), "丸亀": (-112, 74), "善通寺": (-52, -56),
        "福岡": (-44, 16), "佐賀": (-62, -4), "久留米": (48, 4), "新発田": (-46, 14), "村松": (-52, 2), "東京": (-20, -34), "佐倉": (44, -10), "豊橋": (4, -58), "浜松": (40, -34),
        "山形": (-34, 4), "仙台": (52, 4), "弘前": (-34, 0), "青森": (40, 4), "名古屋": (36, -66), "岐阜": (26, 34), "津": (52, -92), "小倉": (-18, 26), "鹿児島": (-44, 0), "都城": (40, 0), "大村": (-36, 0), "熊本": (36, 0), "水戸": (36, 0)}
NUDGE = {"大津": (0.2, 0.12), "丸亀": (0.05, 0.12)}


def national(rows):
    fig = plt.figure(figsize=(19.2, 10.8), dpi=100, facecolor=BG)
    ax = fig.add_axes([0, 0.05, 1, 0.89])
    pref = gpd.read_parquet(os.environ["PREF"])
    pref["geometry"] = pref.geometry.simplify(0.01)
    pref.plot(ax=ax, color=LAND, edgecolor=LAND, linewidth=0.6)
    ab = [r for r in rows if r["grade"] != "C"]
    seen, named = {}, set()
    for r in ab:
        la, lo = float(r["lat"]), float(r["lon"])
        lo, la = lo + NUDGE.get(r["city"], (0, 0))[0], la + NUDGE.get(r["city"], (0, 0))[1]
        i = seen.get(r["city"], 0)
        seen[r["city"]] = i + 1
        c, k = STY[r["use"]]
        ax.plot(lo + 0.17 * i, la, k, ms=12, color=c, mec=BG, mew=1.2, zorder=5)
        if r["city"] not in named:
            named.add(r["city"])
            ax.annotate(r["city"], (lo, la), AWAY.get(r["city"], (0, 9)), textcoords="offset points", ha="center", va="center" if r["city"] in AWAY else "bottom", fontsize=14, color=INK, zorder=6,
                        arrowprops=dict(arrowstyle="-", color="#8b96aa", lw=0.8) if r["city"] in AWAY else None)
    ax.set(xlim=(124.6, 149.6), ylim=(30.7, 45.7), aspect=1.24)
    ax.axis("off")
    n = Counter(r["use"] for r in ab)
    fig.text(0.02, 0.94, "明治43年の歩兵連隊の兵営は、いま何になっている？", fontsize=34, color=INK)
    ax.legend(handles=[Line2D([], [], marker=STY[u][1], ls="", ms=16, color=STY[u][0], label=f"{u}  {n[u]}") for u in STY],
              loc="upper left", bbox_to_anchor=(0.01, 0.99), fontsize=22, frameon=False, labelcolor=INK)
    fig.text(0.02, 0.02, f"場所を確かめられた {len(ab)} の兵営 (全部で 76)。重なる点は少しずらした。区画のいちばん広い使い道。使い道の面: © OpenStreetMap contributors (ODbL)。名簿: 現行法令輯覧 明治43年上巻", fontsize=14, color="#aab2c0")
    fig.savefig(OUT / "map.png", facecolor=BG)


PICK = {"4": "仙台: 兵営の跡が、榴岡公園になった", "34": "静岡: 城の中の兵営の跡が、公園になった", "38": "京都: 兵営の跡が、京都教育大学になった", "54": "岡山: 兵営の跡が、岡山大学になった"}


def pairs():
    s = importlib.util.spec_from_file_location("s", HERE / "01_sites.py")
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    f = lambda n: ImageFont.truetype(F, n)
    for k, title in PICK.items():
        la, lo, pts = m.Q[k]
        g = m.geo(la, lo, pts)
        clo, cla = sum(a for a, _ in g) / len(g), sum(b for _, b in g) / len(g)
        W, S = (1100 if k == "54" else 800), 900
        for layer, era in (("ort_USA10", "1945-50年"), ("ort_old10", "1961-69年"), ("gazo1", "1974-78年")):
            old, got = crop(layer, clo, cla, W, S, 17)
            if got:
                break
        im = Image.new("RGB", (1840, 1060), (16, 20, 28))
        d = ImageDraw.Draw(im)
        d.text((14, 12), title, font=f(48), fill="white")
        import math
        kx = 111320 * math.cos(math.radians(cla))
        q = [((a - clo) * kx * S / W + S / 2, (cla - b) * 110950 * S / W + S / 2) for a, b in g]
        for i, (p, e) in enumerate(((old, era), (crop("seamlessphoto", clo, cla, W, S, 17)[0], "最近"))):
            p = p.convert("RGB")
            ImageDraw.Draw(p).line(q + q[:1], fill=(255, 225, 60), width=4)
            x = 14 + i * 912
            im.paste(p, (x, 90))
            d.rectangle((x, 90, x + 210, 142), fill=(16, 20, 28))
            d.text((x + 10, 94), e, font=f(34), fill="white")
            d.line((x + 20, 965, x + 20 + 100 * S / W, 965), fill="white", width=7)
            d.text((x + 20, 920), "100 m", font=f(28), fill="white", stroke_width=3, stroke_fill="black")
        d.text((14, 1008), "黄色: 兵舎と営庭の区画 (昔の写真からの読み取り)    写真: 国土地理院 地理院タイル (空中写真) を加工", font=f(26), fill=(190, 195, 205))
        n = 64
        im.quantize(n, dither=Image.Dither.NONE).save(OUT / f"pair-{k}.png", optimize=True)


if __name__ == "__main__":
    national(list(csv.DictReader(open(HERE.parent / "research/sites.csv"))))
    pairs()
