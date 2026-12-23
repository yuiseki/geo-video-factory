"""確認用の図 3 枚を trial/out/ に書く。

  japan.png    全国の地図。昔の口といまの口を線で結ぶ
  rank.png     口が動いた距離の順
  before_after.png  代表 6 本の昔の流れ (橙) といまの流れ (青)
背景は国土地理院の淡色地図、海岸線と川の線は OpenStreetMap (ODbL)。
再現: judge.py と同じ囲いで、lines.py の後に実行。
"""
import json
import pickle
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import gsi
from judge import DIST, MOVED

plt.rcParams["font.family"] = "Noto Sans CJK JP"
OUT = gsi.Path(__file__).parent / "out"
OLD, NEW = "#d95f02", "#1f5fbf"
rank = sorted(DIST, key=lambda k: -DIST[k])


def japan():
    c, _ = pickle.load(open(gsi.CACHE / "ww.pkl", "rb"))
    c = c[(c[:, 0] > 128.5) & (c[:, 0] < 146) & (c[:, 1] > 30.8)][::12]
    fig, ax = plt.subplots(figsize=(14, 13))
    ax.scatter(c[:, 0], c[:, 1], s=.15, c="#8a8f98", lw=0)
    side = {"大和川": (-60, -52), "淀川": (-70, 28), "吉野川": (-30, -50), "天神川": (-60, 40), "太田川": (-60, 45),
            "菊池川": (-80, 10), "荒川": (-95, -30), "利根川": (35, -30), "矢作川": (-30, -55), "信濃川": (-110, 5),
            "阿賀野川": (-60, 45), "赤川": (-80, 25), "雄物川": (-90, 5), "北上川": (50, -25), "高瀬川": (50, 0),
            "釧路川": (30, -45), "十勝川": (0, -55)}
    for k, (y, a, b, w, h) in MOVED.items():
        ax.plot([a[0], b[0]], [a[1], b[1]], c="#222", lw=1.6, zorder=3)
        ax.scatter(*a, s=34, c=OLD, zorder=4)
        ax.scatter(*b, s=34, c=NEW, zorder=5)
        ax.annotate(f"{k} {DIST[k]:.0f} km", b, xytext=side[k], textcoords="offset points", fontsize=15, ha="center",
                    arrowprops=dict(arrowstyle="-", color="#777", lw=.8), zorder=6)
    ax.scatter([], [], c=OLD, label="昔の口")
    ax.scatter([], [], c=NEW, label="いまの主な口")
    ax.legend(fontsize=16, loc="upper left")
    ax.set_title("工事で口が 2 km 以上動いた一級水系の本川 17 本 (109 本中)", fontsize=20)
    ax.set_aspect(1.27); ax.axis("off")
    fig.text(.5, .02, "海岸線 © OpenStreetMap contributors。口の場所はいまの川の端で読んだ、およその位置", ha="center", fontsize=11)
    fig.savefig(OUT / "japan.png", dpi=110, bbox_inches="tight"); plt.close(fig)


def bars():
    fig, ax = plt.subplots(figsize=(12, 9))
    ax.barh(rank[::-1], [DIST[k] for k in rank[::-1]], color=NEW, height=.65)
    for i, k in enumerate(rank[::-1]):
        ax.text(DIST[k] + 1, i, f"{DIST[k]:.0f} km  ({MOVED[k][0]})", va="center", fontsize=13)
    ax.set_xlim(0, 125); ax.tick_params(axis="y", labelsize=15, length=0); ax.xaxis.set_visible(False)
    ax.spines[:].set_visible(False)
    ax.set_title("川の口が動いた距離 (昔の口といまの主な口の直線距離)", fontsize=18)
    fig.savefig(OUT / "rank.png", dpi=110, bbox_inches="tight"); plt.close(fig)


L = json.load(open(gsi.CACHE / "lines.json"))
CASES = [("大和川 1704 年", "yamato", (135.40, 34.55, 135.66, 34.72), 12, "長瀬川 玉串川 第二寝屋川 大川 安治川", "大和川"),
         ("阿賀野川 1731 年", "agano", (139.03, 37.88, 139.16, 37.98), 13, "通船川", "阿賀野川"),
         ("矢作川 1605 年", "yahagi", (136.94, 34.76, 137.10, 34.90), 13, "矢作古川", "矢作川"),
         ("雄物川 1938 年", "omono", (140.01, 39.66, 140.13, 39.78), 13, "旧雄物川", "雄物川"),
         ("十勝川 1963 年", "tokachi", (143.53, 42.67, 143.73, 42.79), 12, "浦幌十勝川", "十勝川"),
         ("北上川 1934 年", "kitakami", (141.22, 38.40, 141.49, 38.62), 12, "旧北上川", "北上川")]


def before_after():
    fig, axs = plt.subplots(2, 3, figsize=(21, 14.5))
    for ax, (t, area, b, z, old, new) in zip(axs.flat, CASES):
        im, (x0, y0) = gsi.mosaic("pale", b, z)
        ax.imshow(im, alpha=.75)
        for names, col in ((old, OLD), (new, NEW)):
            for n in names.split():
                for g in L[area]["lines"].get(n, []):
                    p = np.array([gsi.px(*q, z) for q in g]) - (x0, y0)
                    ax.plot(p[:, 0], p[:, 1], c=col, lw=5, alpha=.85, solid_capstyle="round")
        ax.set_xlim(0, im.width); ax.set_ylim(im.height, 0); ax.axis("off"); ax.set_title(t, fontsize=22)
    fig.suptitle("昔の流れのなごり (橙) と、いまの流れ (青)", fontsize=26, y=.97)
    fig.text(.5, .05, "背景: 国土地理院 淡色地図、線: © OpenStreetMap contributors", ha="center", fontsize=13)
    fig.savefig(OUT / "before_after.png", dpi=75, bbox_inches="tight"); plt.close(fig)


japan(); bars(); before_after()
