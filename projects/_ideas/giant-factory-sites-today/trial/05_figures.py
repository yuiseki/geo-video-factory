"""確認用の図を trial/out/ に出す。map.png (全国の地図)、uses.png (使い道)、photos_1〜3.jpg (昔といまの空中写真。「最新」の撮影年は場所で違う)。

再現手順: 02 の後に、リポジトリの根で、メモリに上限を付けて python3 projects/_ideas/giant-factory-sites-today/trial/05_figures.py
県の形は jp-admin-2026-09 の municipalities.parquet (環境変数 JP_ADMIN で場所を渡す)。写真は国土地理院の地理院タイル。
"""
import csv
import os
from pathlib import Path

import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from PIL import Image, ImageDraw, ImageFont

from tiles import crop

OUT = Path(__file__).resolve().parent / "out"
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
font_manager.fontManager.addfont(FONT)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=FONT).get_name()
COL = {"油の基地": "#5b4a8a", "更地か片付け中": "#c98a1b", "工場と発電所": "#5f6b75", "太陽光": "#1f6fb2", "店": "#d0457a", "仕事場とデータセンター": "#1b998b",
       "学校や病院や道": "#8d6e4f", "道と小さな公園": "#b9a48c", "公園と運動場": "#4c9a2a", "遊ぶ所": "#e4572e", "倉庫": "#9aa5ad", "住宅": "#e59bb0", "確かめられず": "#c9c9c9",
       "店と会社と住宅と大学の街 (分けて測れず)": "#b58ad6", "混ざった街": "#b58ad6"}
R = list(csv.DictReader(open(OUT / "sites.csv")))
U = list(csv.DictReader(open(OUT / "uses.csv")))


OFF = {"日本軽金属 苫小牧": (14, -22), "日本製鉄 呉": (-60, 20), "西部石油 山口": (-100, -70), "日本製紙 釧路": (-70, 16)}


def fmap():
    g = gpd.read_parquet(os.environ["JP_ADMIN"], columns=["geometry"])
    g["geometry"] = g.geometry.simplify(0.01)
    fig, ax = plt.subplots(figsize=(12, 12), dpi=100)
    g.plot(ax=ax, color="#e9e6df", edgecolor="none")
    for r in sorted(R, key=lambda r: -float(r["ha"])):
        ax.scatter(float(r["lon"]), float(r["lat"]), s=float(r["ha"]) * 2.2, color=COL[r["main"]], edgecolor="white", lw=1.2, zorder=3)
    for r in R:
        if r["name"] in ("JFE 京浜 扇島", "西部石油 山口", "日本製鉄 呉", "住軽アルミ 酒田", "日本製紙 釧路", "シャープ 堺", "日本軽金属 苫小牧", "沖縄石油精製 平安座", "IHI 愛知", "日本海石油 富山"):
            ax.annotate(f'{r["name"]} {float(r["ha"]):.0f} ha', (float(r["lon"]), float(r["lat"])), xytext=OFF.get(r["name"], (12, -16)), textcoords="offset points", fontsize=11, zorder=4,
                        bbox=dict(fc="white", ec="none", alpha=.75, pad=1))
    for m in sorted({r["main"] for r in R}, key=lambda m: -sum(r["main"] == m for r in R)):
        ax.scatter([], [], s=130, color=COL[m], label=f'{m} {sum(r["main"] == m for r in R)} か所')
    ax.legend(loc="upper left", fontsize=13, title="いちばん広い使い道", title_fontsize=13, frameon=False)
    ax.set_xlim(126.5, 146.5)
    ax.set_ylim(25.5, 46)
    ax.set_aspect(1.23)
    ax.axis("off")
    ax.set_title(f"東京ドーム 10 個分を超える工場の跡地 {len(R)} か所 (円の大きさは面積)", fontsize=17)
    fig.savefig(OUT / "map.png", bbox_inches="tight")


def fuse():
    oil = {r["name"] for r in R if r["kind"] == "石油"}
    fig, ax = plt.subplots(figsize=(13, 5), dpi=100)
    for y, (t, sel) in enumerate(((f"石油の {len(oil)} か所", lambda n: n in oil), (f"石油のほかの {len(R) - len(oil)} か所", lambda n: n not in oil))):
        a = {}
        for u in U:
            if sel(u["name"]):
                a[u["use"]] = a.get(u["use"], 0) + float(u["ha"])
        s, x = sum(a.values()), 0
        for k, v in sorted(a.items(), key=lambda z: -z[1]):
            ax.barh(y, v / s * 100, left=x, color=COL[k], edgecolor="white", height=.55)
            if v / s > .035:
                ax.text(x + v / s * 50, y, f"{v / s:.0%}", ha="center", va="center", color="white", fontsize=13)
            x += v / s * 100
        ax.text(0, y + .34, f"{t} {s:,.0f} ha", fontsize=14)
    keys = []
    for u in sorted(U, key=lambda u: -float(u["ha"])):
        if u["use"] not in keys:
            keys.append(u["use"])
    ax.legend([plt.Rectangle((0, 0), 1, 1, color=COL[k]) for k in keys], keys, ncol=4, loc="upper center", bbox_to_anchor=(.5, -.02), frameon=False, fontsize=11)
    ax.set_ylim(-.4, 1.6)
    ax.axis("off")
    ax.set_title("大きな工場の跡地の、いまの使い道 (面積の割合)", fontsize=17, loc="left")
    fig.savefig(OUT / "uses.png", bbox_inches="tight")


def photos():
    P = [("住軽アルミ 酒田", 38.9630, 139.8290, 2400, "アルミの工場 → 太陽光"), ("川崎製鉄 千葉 (蘇我)", 35.5765, 140.1215, 1800, "製鉄所 → 競技場と店"),
         ("川崎製鉄と神戸製鋼 (HAT 神戸)", 34.6990, 135.2150, 2200, "製鉄所 → 住宅と病院と美術館"), ("石川島播磨 豊洲", 35.6570, 139.7935, 1500, "造船所 → 店と会社と住宅"),
         ("JFE 京浜 扇島", 35.4830, 139.7290, 4200, "製鉄所 → 片付け中"), ("住友アルミ 東予", 33.9410, 133.1100, 2200, "アルミの工場 → 太陽光と工場")]
    f, s = ImageFont.truetype(FONT, 30), 700
    for k in range(3):
        im = Image.new("RGB", (s * 2 + 10, (s + 60) * 2), "white")
        d = ImageDraw.Draw(im)
        for i, (n, la, lo, w, t) in enumerate(P[k * 2:k * 2 + 2]):
            y = i * (s + 60)
            d.text((8, y + 8), f"{n}  左 1974〜78 年、右 最新  {t}", font=f, fill="black")
            for j, l in enumerate(("gazo1", "seamlessphoto")):
                im.paste(crop(l, lo, la, w, s, 15 if w > 3000 else 16)[0].convert("RGB").resize((s, s)), (j * (s + 10), y + 52))
            b = 500 / w * s
            d.rectangle((20, y + s + 24, 20 + b, y + s + 32), fill="white")
            d.text((20, y + s - 14), "500 m", font=f, fill="white", stroke_width=2, stroke_fill="black")
            d.text((s * 2 - 330, y + s + 10), "出典: 国土地理院", font=f, fill="white", stroke_width=2, stroke_fill="black")
        q = 85
        while True:
            im.save(OUT / f"photos_{k + 1}.jpg", quality=q)
            if (OUT / f"photos_{k + 1}.jpg").stat().st_size < 1_000_000:
                break
            q -= 6


if __name__ == "__main__":
    fmap()
    fuse()
    photos()
