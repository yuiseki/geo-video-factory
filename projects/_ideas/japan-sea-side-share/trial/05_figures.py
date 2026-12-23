"""確認用の図 3 枚。01 から 04 を先に実行する。matplotlib と pillow のある Python で、systemd-run の上限を付けて実行する。

出力 (trial/out/)
- map_sea.png: 雨が日本海へ出る土地とほかの土地の 2 色の地図に、2020 年の人口の点 (1 点が 3,000 人) を重ねる
- share_lines.png: 割合の推移。8 県、北海道、福岡、長野、長崎を足した 12 道県、参考の江戸時代
- cities.png: 2 つの側の大きな街を、2025 年の市の人口の円で並べる
"""
import csv
import sys

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image

from common import CACHE, OUT, ROOT

sys.path.insert(0, str(ROOT / "projects/_ideas/watershed-japan/trial"))
from lookup import load_all, region_of  # noqa: E402

plt.rcParams["font.family"] = "Noto Sans CJK JP"
BG, JS, OT, INK = "#f7f4ec", "#b5452c", "#2f6690", "#222222"


def save(fig, name, dpi=110):
    p = OUT / name
    fig.savefig(p, dpi=dpi, facecolor=fig.get_facecolor())
    plt.close(fig)
    Image.open(p).convert("RGB").quantize(96).save(p, optimize=True)
    print(name, round(p.stat().st_size / 1e6, 2), "MB")


def sea_map():
    reg = load_all()
    lons, lats = np.arange(128.3, 146.0, 0.012), np.arange(45.7, 30.8, -0.0098)
    lo, la = (a.ravel() for a in np.meshgrid(lons, lats))
    s, names = np.zeros(lo.size, np.uint8), region_of(lo, la)
    for n, r in reg.items():
        m = np.nonzero(names == n)[0]
        rr, cc = r.rc(lo[m], la[m])
        ok = (rr >= 0) & (rr < r.shape[0]) & (cc >= 0) & (cc < r.shape[1])
        s[m[ok]] = r.sea[rr[ok], cc[ok]]
    s = s.reshape(len(lats), len(lons))
    img = np.ones(s.shape + (3,)) * matplotlib.colors.to_rgb("#dfe7ea")
    img[s > 0] = matplotlib.colors.to_rgb("#b9cbd8")
    img[s == 2] = matplotlib.colors.to_rgb("#ecbfae")
    z = np.load(CACHE / "mesh.npz")
    rng = np.random.default_rng(1)
    k = rng.choice(len(z["pop"]), int(z["pop"].sum() / 3000), p=z["pop"] / z["pop"].sum())
    fig, ax = plt.subplots(figsize=(11, 11.4), facecolor=BG)
    ax.imshow(img, extent=(lons[0], lons[-1], lats[-1], lats[0]), aspect=1.24, interpolation="nearest")
    jp = z["sea"][k] == 2
    ax.scatter(z["lon"][k][~jp], z["lat"][k][~jp], s=1.6, color="#16405e", lw=0)
    ax.scatter(z["lon"][k][jp], z["lat"][k][jp], s=1.6, color="#8f1f0c", lw=0)
    ax.set_xlim(128.4, 145.9)
    ax.set_ylim(30.9, 45.6)
    ax.axis("off")
    ax.set_title("雨が日本海へ流れる土地に住む人は、いま日本の 1.6 割", fontsize=20, color=INK, pad=12)
    ax.text(128.7, 45.1, "赤: 雨が日本海へ出る土地　2,017 万人 (16.0%)", fontsize=15, color=JS, va="top")
    ax.text(128.7, 44.5, "青: ほかの海へ出る土地　1 億 598 万人 (84.0%)", fontsize=15, color=OT, va="top")
    ax.text(128.7, 43.9, "1 つの点が 3,000 人", fontsize=13, color=INK, va="top")
    ax.text(145.8, 31.0, "2020 年国勢調査 (250 m メッシュ) と地理院タイル (標高) を加工。沖縄などの南の島は図の外", fontsize=10.5, ha="right", color="#555555")
    fig.tight_layout()
    save(fig, "map_sea.png")


def lines():
    r = [x for x in csv.DictReader(open(OUT / "share.csv")) if x["source"] != "推計など"]
    e = list(csv.DictReader(open(OUT / "edo.csv")))[:-1]
    y = np.array([int(x["year"]) for x in r])
    c, w = (np.array([float(x[k]) * 100 for x in r]) for k in ("core8_share", "wide12_share"))
    ok = y != 1945
    fig, ax = plt.subplots(figsize=(14, 7.9), facecolor=BG)
    ax.set_facecolor(BG)
    ax.axvspan(1955, 1970, color="#eadfc8", lw=0)
    ax.plot([int(x["year"]) for x in e], [float(x["share"]) * 100 for x in e], "--o", color="#c98b77", ms=4, lw=2)
    for m in (y <= 1918, (y >= 1920) & ok):
        ax.plot(y[m], c[m], "-o", color=JS, ms=5, lw=3.2)
        ax.plot(y[m], w[m], "-o", color="#7a7a7a", ms=4, lw=2.2)
    ax.plot([1945], c[~ok], "o", mfc=BG, mec=JS, ms=8)
    ax.annotate("1945 年 疎開などで 12.4%", (1945, c[~ok][0]), (1949, 14.6), fontsize=13, color=JS, arrowprops={"arrowstyle": "-", "color": JS})
    ax.text(1723, 12.9, "江戸時代の参考値\n(武士などを除く調べ)", fontsize=13, color="#a8674f", va="top")
    ax.text(1884, 17.0, "1884 年 16.0%", fontsize=15, color=JS)
    ax.text(2027, c[-1], f"8 県\n{c[-1]:.1f}%", fontsize=16, color=JS, va="center")
    ax.text(2027, w[-1], f"12 道県\n{w[-1]:.1f}%", fontsize=14, color="#555555", va="center")
    ax.text(1950, 26.2, "8 県に北海道、長野、福岡、長崎を足した線", fontsize=13, color="#555555", ha="center")
    ax.text(1962.5, 1.0, "減り方が\nいちばん急", fontsize=13, ha="center", color="#7a6230")
    ax.set_ylim(0, 28)
    ax.set_xlim(1715, 2050)
    ax.set_yticks(range(0, 26, 5), [f"{v}%" for v in range(0, 26, 5)], fontsize=12)
    ax.set_xticks([1721, 1750, 1800, 1850, 1884, 1920, 1950, 1975, 2000, 2025], [1721, 1750, 1800, 1850, 1884, 1920, 1950, 1975, 2000, 2025], fontsize=12)
    ax.grid(axis="y", color="#dcd5c4", lw=0.8)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.set_title("日本海側の 8 県に住む人は、6 人に 1 人から 16 人に 1 人へ", fontsize=20, color=INK, loc="left", pad=14)
    fig.text(0.01, 0.012, "8 県: 秋田、山形、新潟、富山、石川、福井、鳥取、島根。1918 年までは戸籍と届け出の人口、1920 年からは国勢調査。間はつながない", fontsize=11, color="#555555")
    fig.tight_layout(rect=(0, 0.03, 1, 1))
    save(fig, "share_lines.png")


def cities():
    rows = [r for r in csv.DictReader(open(OUT / "city_side.csv")) if r["pop2025"]]
    for r in rows:
        r["n"] = int(float(r["pop2025"]))
    rows.sort(key=lambda r: -r["n"])
    fig, ax = plt.subplots(figsize=(14, 6.9), facecolor=BG)
    ax.set_facecolor(BG)
    for j, (nm, col, f) in enumerate((("日本海へ流れる側", JS, lambda r: r["main_sea"] == "日本海"), ("ほかの海へ流れる側", OT, lambda r: r["main_sea"] != "日本海"))):
        top = [r for r in rows if f(r)][:13]
        x = 0.0
        yy = 2.75 if j == 0 else 0.0
        for i, r in enumerate(top):
            rad = np.sqrt(r["n"] / 1e6) * 0.36
            x += rad + (0.18 if i else 0)
            hon = r["pref"] in ("北海道", "福岡県", "長崎県")
            ax.add_patch(plt.Circle((x, yy), rad, fc=BG if hon else col, ec=col, lw=2.4))
            ax.text(x, yy - rad - 0.1, f"{r['name'].replace('市', '')}\n{r['n'] / 1e4:.0f}万", ha="center", va="top", fontsize=11.5, color=INK)
            x += rad
        ax.text(0, yy + (0.75 if j == 0 else 1.28), nm, fontsize=16, color=col)
    ax.set_xlim(-0.2, 15.4)
    ax.set_ylim(-1.9, 4.0)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title("日本海側でいちばん大きい街は、札幌か、福岡か、新潟か", fontsize=20, color=INK, loc="left")
    fig.text(0.02, 0.02, "2025 年国勢調査、市の人口 (東京は 23 区)。白い円は北海道と九州の市。新潟市 (76 万人) を下の列に置くと 14 番目", fontsize=12, color="#555555")
    fig.tight_layout(rect=(0, 0.04, 1, 1))
    save(fig, "cities.png")


if __name__ == "__main__":
    sea_map()
    lines()
    cities()
