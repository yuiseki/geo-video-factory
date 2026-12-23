"""動画で使う画の試し。01_compare.py の結果 (research/towns.csv) から地図と図を、地理院タイルから昔と今の空中写真を作る。

動かし方 (リポジトリの根で、01 と同じ上限を付ける): python projects/_ideas/shinkansen-towns-growth/trial/04_maps.py
必要な物: geopandas, matplotlib, pillow, Noto Sans CJK JP。タイルは tmp/.cache/shinkansen-towns-growth/tiles/ に置いて使い回す
出力: trial/out/*.png (1 枚 1 MB 以下)
"""
import math
import time
import urllib.request
from pathlib import Path

import geopandas as gpd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import TwoSlopeNorm
from PIL import Image, ImageDraw, ImageFont

P = Path("projects/_ideas/shinkansen-towns-growth")
C = Path("tmp/.cache/shinkansen-towns-growth")
OUT = P / "trial/out"
INK, SUB, BG, UP, DOWN = "#1f2933", "#5b6770", "#f7f5f0", "#c8641b", "#2f6fa8"
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc"
plt.rcParams.update({"font.family": "Noto Sans CJK JP", "font.size": 15, "text.color": INK, "axes.labelcolor": INK,
                     "xtick.color": SUB, "ytick.color": INK, "figure.facecolor": BG, "axes.facecolor": BG})
SRC = "人口: 国勢調査 (都道府県市区町村 uub.jp の 2020 年の区域への組み替え)"
# 名前と、名前を置く向き (度)
LABEL = {"西郷村": (70, -25), "東広島市": (-20, 75), "北上市": (75, 5), "軽井沢町": (-95, 45), "岡山市": (15, 65), "安城市": (-10, -85),
         "羽島市": (-75, 60), "掛川市": (55, -50), "尾道市": (-10, -75), "熱海市": (60, -50), "湯沢町": (-85, 35), "栗原市": (75, 20),
         "米原市": (-60, 85), "下関市": (-45, 55), "福岡市": (-70, 20), "筑後市": (-75, -20), "北斗市": (-80, -15)}


def save(fig, name):
    OUT.mkdir(parents=True, exist_ok=True)
    f = OUT / name
    fig.savefig(f, dpi=100)
    plt.close(fig)
    im = Image.open(f).convert("RGB")
    im.quantize(200).save(f, optimize=True)
    print(name, im.size, f.stat().st_size // 1000, "KB")


def base_map(ax, g):
    g.plot(ax=ax, color="#e4e0d6", edgecolor="#ffffff", linewidth=0.6)
    ax.set_xlim(128.8, 142.6)
    ax.set_ylim(30.9, 42.6)
    ax.set_aspect(1 / math.cos(math.radians(36.5)))
    ax.axis("off")


def maps(t, g, pt):
    pref = g[["pref", "geometry"]].copy()
    pref["geometry"] = pref.make_valid().buffer(0.0005)
    pref = pref.dissolve("pref")
    pref["geometry"] = pref.simplify(0.01).buffer(0)
    t = t.merge(pt, on="code")
    for col, name, title, note, lim in [
        ("g_now", "map_growth.png", "新幹線の駅がある街の人口は、開業の前から 2025 年までにどう変わった？",
         "101 街。円の色は人口の変わり方 (%)", 60),
        ("d_now", "map_gap.png", "駅の街の伸びは、駅の無い似た街とどれだけ違う？",
         "比べる相手がある街だけ。円の色は似た街 5 つの真ん中との差 (ポイント)", 60)]:
        d = t.dropna(subset=[col])
        fig = plt.figure(figsize=(19.2, 10.8))
        ax = fig.add_axes([0.24, 0.02, 0.74, 0.9])
        base_map(ax, pref)
        s = ax.scatter(d.x, d.y, c=d[col], cmap="PuOr_r", norm=TwoSlopeNorm(0, -lim, lim), s=190, edgecolor=INK, linewidth=0.9, zorder=3)
        for r in d.itertuples():
            if r.name in LABEL:
                ax.annotate(f"{r.name} {getattr(r, col):+.0f}", (r.x, r.y), xytext=LABEL[r.name], textcoords="offset points", ha="center",
                            fontsize=15, zorder=4, arrowprops={"arrowstyle": "-", "color": SUB, "lw": 0.9},
                            bbox={"boxstyle": "round,pad=0.15", "fc": BG, "ec": "none", "alpha": 0.85})
        fig.text(0.03, 0.93, title, fontsize=30, weight="bold")
        fig.text(0.03, 0.885, note, fontsize=19, color=SUB)
        up = int((d[col] > 0).sum())
        fig.text(0.03, 0.68, "増えた街" if col == "g_now" else "似た街より伸びた街", fontsize=20, color="#a34d0f")
        fig.text(0.03, 0.60, f"{up}", fontsize=58, weight="bold", color="#a34d0f")
        fig.text(0.03, 0.53, "減った街" if col == "g_now" else "似た街より伸びなかった街", fontsize=20, color="#54408a")
        fig.text(0.03, 0.45, f"{len(d) - up}", fontsize=58, weight="bold", color="#54408a")
        fig.text(0.03, 0.40, "2022 年と 2024 年に開いた駅も含む数", fontsize=15, color=SUB)
        cax = fig.add_axes([0.03, 0.2, 0.2, 0.022])
        fig.colorbar(s, cax=cax, orientation="horizontal", extend="both")
        fig.text(0.03, 0.035, SRC + "\n街の境: 国土数値情報 (行政区域)、駅: 国土数値情報 (鉄道)", fontsize=12, color=SUB)
        save(fig, name)


def bars(t):
    d = t[(t.opened <= 2016)].dropna(subset=["d_now"]).sort_values("d_now")
    fig = plt.figure(figsize=(19.2, 10.8))
    ax = fig.add_axes([0.06, 0.12, 0.92, 0.7])
    colors = np.where(d.d_now > 0, UP, DOWN)
    bar = ax.bar(range(len(d)), d.d_now, color=colors, width=0.78)
    for b, w in zip(bar, d.wide):
        b.set_alpha(0.45 if w else 1.0)
    ax.axhline(0, color=INK, lw=1.2)
    for i, r in enumerate(d.itertuples()):
        big = i < 8 or i >= len(d) - 10
        if big:
            ax.text(i, r.d_now + (4 if r.d_now > 0 else -4), r.name, rotation=90, ha="center", va="bottom" if r.d_now > 0 else "top", fontsize=15)
    ax.set_xlim(-1, len(d))
    ax.set_ylim(-165, 145)
    ax.set_xticks([])
    ax.set_ylabel("似た街との差 (ポイント)")
    ax.grid(axis="y", color="#ddd8cc", lw=0.8)
    ax.set_axisbelow(True)
    ax.spines[["top", "right", "bottom", "left"]].set_visible(False)
    up = int((d.d_now > 0).sum())
    fig.text(0.03, 0.93, f"似た街より伸びた駅の街は、{len(d)} のうち {up}", fontsize=32, weight="bold")
    fig.text(0.03, 0.88, "棒 1 本が 1 つの街。開業の前から 2025 年までの人口の伸びから、駅の無い似た街 5 つの真ん中を引いた差", fontsize=19, color=SUB)
    fig.text(0.03, 0.035, "薄い棒は、同じ地方に似た街が足りず、全国から相手を選んだ街 (比べ方が弱い)。" + SRC, fontsize=13, color=SUB)
    save(fig, "bars_gap.png")


def before_after(t):
    d = t[t.opened <= 2016].dropna(subset=["d_pre10", "d_now"])
    fig = plt.figure(figsize=(19.2, 10.8))
    ax = fig.add_axes([0.08, 0.12, 0.62, 0.7])
    x, y = d.d_pre10.clip(-45, 45), d.d_now.clip(-100, 115)
    ax.axhline(0, color=SUB, lw=1)
    ax.axvline(0, color=SUB, lw=1)
    ax.scatter(x, y, s=130, c=np.where(d.d_now > 0, UP, DOWN), edgecolor="white", linewidth=1, zorder=3)
    off = {"西郷村": (10, 4), "東広島市": (10, 4), "安城市": (10, 2), "北上市": (10, 4), "湯沢町": (10, -4), "尾道市": (-55, -16), "軽井沢町": (-75, 4)}
    for r, a, b in zip(d.itertuples(), x, y):
        if r.name in off:
            ax.annotate(r.name, (a, b), xytext=off[r.name], textcoords="offset points", fontsize=16)
    ax.set_xlabel("開業の前の 10 年の、似た街との差 (ポイント)")
    ax.set_ylabel("開業の前から 2025 年までの差 (ポイント)")
    ax.spines[["top", "right", "bottom", "left"]].set_visible(False)
    a, b = d[d.d_pre10 > 0], d[d.d_pre10 <= 0]
    fig.text(0.03, 0.93, "開業の前から似た街より伸びていた街ほど、開業の後も差が大きい", fontsize=32, weight="bold")
    fig.text(0.03, 0.88, f"点 1 つが 1 つの街 ({len(d)} 街)。はみ出す街は、端に寄せて描いた", fontsize=19, color=SUB)
    for h, s, lab, c in [(0.62, a, "前から似た街より\n伸びていた街", UP), (0.34, b, "前は似た街より\n伸びていなかった街", DOWN)]:
        k = int((s.d_now > 0).sum())
        fig.text(0.74, h + 0.09, lab, fontsize=19, color=SUB)
        fig.text(0.74, h, f"{len(s)} のうち {k} が後も上", fontsize=27, weight="bold", color=c)
    fig.text(0.03, 0.035, SRC, fontsize=13, color=SUB)
    save(fig, "before_after.png")


def hopes(p):
    """計画が見込んだ人口と、そのあとの国勢調査"""
    rows = [("黒部市", "2007 年の素案、2017 年に", 43000, p["黒部市", 2015], "2015 年"),
            ("筑後市", "2025 年に (2005 年の人口をもとに)", 50000, p["筑後市", 2025], "2025 年"),
            ("大村市", "2015 年の人口ビジョン、2025 年に", 100000, p["大村市", 2025], "2025 年")]
    fig = plt.figure(figsize=(19.2, 10.8))
    for i, (n, when, plan, now, yr) in enumerate(rows):
        ax = fig.add_axes([0.05 + i * 0.32, 0.2, 0.26, 0.52])
        ax.bar([0, 1], [plan, now], color=["#b9b2a3", UP], width=0.62)
        for k, v in enumerate([plan, now]):
            ax.text(k, v * 1.02, f"{v:,.0f}", ha="center", fontsize=21, weight="bold")
        ax.set_xticks([0, 1], ["目標", f"{yr}の国勢調査"], fontsize=16)
        ax.set_yticks([])
        ax.set_ylim(0, plan * 1.15)
        ax.spines[["top", "right", "left"]].set_visible(False)
        fig.text(0.05 + i * 0.32, 0.79, n, fontsize=28, weight="bold")
        fig.text(0.05 + i * 0.32, 0.75, when, fontsize=15, color=SUB)
        print("見込み", n, plan, now, f"{now / plan:.1%}")
    fig.text(0.03, 0.92, "3 つの市が立てた人口の目標と、その年に近い国勢調査", fontsize=32, weight="bold")
    fig.text(0.03, 0.07, "目標: 第 1 次黒部市総合振興計画 基本構想 (素案)、筑後市都市計画マスタープラン、大村市立地適正化計画 (大村市人口ビジョン)。\n" + SRC, fontsize=13, color=SUB)
    save(fig, "hopes.png")


def tile(layer, z, x, y):
    f = C / f"tiles/{layer}/{z}/{x}/{y}.jpg"
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        u = f"https://cyberjapandata.gsi.go.jp/xyz/{layer}/{z}/{x}/{y}.jpg"
        f.write_bytes(urllib.request.urlopen(u, timeout=30).read())
        time.sleep(0.2)
    return Image.open(f).convert("RGB")


def photo(layer, lon, lat, z=16, size=940):
    n = 2 ** z
    cx = (lon + 180) / 360 * n * 256
    cy = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n * 256
    x0, y0 = cx - size / 2, cy - size / 2
    im = Image.new("RGB", (size, size))
    for tx in range(int(x0 // 256), int((x0 + size) // 256) + 1):
        for ty in range(int(y0 // 256), int((y0 + size) // 256) + 1):
            im.paste(tile(layer, z, tx, ty), (round(tx * 256 - x0), round(ty * 256 - y0)))
    return im


def aerial(name, city, lon, lat, opened, line):
    big, mid, small = (ImageFont.truetype(FONT, s) for s in (40, 28, 20))
    im = Image.new("RGB", (1920, 1080), BG)
    d = ImageDraw.Draw(im)
    d.text((20, 10), f"{name}駅のまわり ({city}、{opened} 年に駅が開業) {line}", fill=INK, font=ImageFont.truetype(FONT, 34))
    for i, (layer, lab) in enumerate([("gazo1", "1974〜1978 年"), ("seamlessphoto", "いま (最新の写真)")]):
        a = photo(layer, lon, lat)
        x = 15 + i * 950
        im.paste(a, (x, 72))
        d.ellipse([x + 470 - 40, 72 + 470 - 40, x + 470 + 40, 72 + 470 + 40], outline="#ffd400", width=6)
        d.rectangle([x, 72, x + 330, 72 + 48], fill=INK)
        d.text((x + 12, 76), lab, fill="white", font=mid)
    m = 156543.034 * math.cos(math.radians(lat)) / 2 ** 16
    w = round(500 / m)
    d.rectangle([1905 - 40 - w, 945, 1905, 1008], fill=INK)
    d.line([(1905 - 20 - w, 996), (1905 - 20, 996)], fill="white", width=7)
    d.text((1905 - 20 - w, 948), "500 m", fill="white", font=mid)
    d.text((20, 1026), "出典: 国土地理院 地理院タイル (空中写真 1974〜1978 年、全国最新写真 (シームレス)) を加工。黄色い丸が駅の場所", fill=SUB, font=small)
    f = OUT / f"aerial_{city}.png"
    im.resize((1280, 720), Image.LANCZOS).quantize(256, method=Image.Quantize.MEDIANCUT).save(f, optimize=True)
    print(f.name, f.stat().st_size // 1000, "KB")


def main():
    t = pd.read_csv(P / "research/towns.csv", dtype={"code": str})
    st = pd.read_csv("projects/_ideas/shinkansen-station-offset/research/distances.csv").set_index("station")
    t["wide"] = t.wide.astype(bool)
    g = gpd.read_parquet("tmp/.cache/lost-rail-cities/muni.parquet")
    pt = t[["code"]].assign(x=t.station.map(st.x), y=t.station.map(st.y))
    import importlib.util
    spec = importlib.util.spec_from_file_location("c", P / "trial/01_compare.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    a = m.towns(m.load_population()).set_index("name")
    maps(t, g, pt)
    bars(t)
    before_after(t)
    hopes({(n, y): float(a.at[n, y]) for n in ("黒部市", "筑後市", "大村市") for y in (2015, 2020, 2025)})
    for n in ("黒部市", "筑後市", "大村市"):
        print(n, a.loc[n, [2005, 2010, 2015, 2020, 2025]].tolist())
    for s, city in [("三河安城", "安城市"), ("東広島", "東広島市"), ("新白河", "西郷村"), ("岐阜羽島", "羽島市")]:
        r = t[t["name"] == city].iloc[0]
        aerial(s, city, st.at[s, "x"], st.at[s, "y"], st.at[s, "opened"], f"市の人口 {r.pop0:,.0f} → {r.pop2025:,.0f} 人" if city != "西郷村" else f"村の人口 {r.pop0:,.0f} → {r.pop2025:,.0f} 人")


if __name__ == "__main__":
    main()
