"""全国の地図、代表 3 か所の昔と今の空中写真、カーブの比べを描く。

手順: 01_measure.py を先に流してから
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- python3 trial/02_figures.py
入力: research/list.csv、tmp/.cache/abandoned-expressways/*_profile.csv、
      tmp/.cache/vanished-ski-resorts/pref.geojson (企画 vanished-ski-resorts の trial/pref.py が作る。国勢調査の小地域などを加工、CC BY 4.0)
出力: trial/out/*.png
"""
import csv
import math
import sys
from pathlib import Path

import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
from tiles import crop  # noqa: E402

P = Path(__file__).resolve().parents[1]
ROOT = P.parents[2]
C = ROOT / "tmp/.cache/abandoned-expressways"
OUT = P / "trial/out"
OUT.mkdir(exist_ok=True)
FONT = "/usr/share/fonts/opentype/noto/NotoSansCJK-Bold.ttc"
matplotlib.font_manager.fontManager.addfont(FONT)
plt.rcParams["font.family"] = "Noto Sans CJK JP"
OLD, NEW = "#e4572e", "#1f77b4"


def save(fig, name):
    fig.savefig(OUT / name, dpi=100, facecolor="white")
    plt.close(fig)
    im = Image.open(OUT / name).convert("RGB").quantize(128)
    im.save(OUT / name, optimize=True)


def overview():
    r = list(csv.DictReader(open(P / "research/list.csv")))
    g = gpd.read_file(ROOT / "tmp/.cache/vanished-ski-resorts/pref.geojson")
    g["geometry"] = g.simplify(0.01)
    fig, ax = plt.subplots(figsize=(16, 9))
    g.plot(ax=ax, color="#e9e6df", edgecolor="#e9e6df", linewidth=0.4)
    st = [("secondary", "o", "#9a9a9a", 40, "閉じた施設 (二次資料だけ。数えない)"),
          ("moved", "D", "#7b5ea7", 70, "隣へ移した施設"),
          ("yes_f", "o", "#f2a541", 90, "閉じた施設"),
          ("photo", "^", "#e4572e", 90, "写真だけで見つけた旧道 (数えない)"),
          ("yes_m", "*", "#c0392b", 420, "本線の旧道、廃止")]
    for k, m, c, s, lab in st:
        q = [x for x in r if (x["counted"] == k) or (k == "yes_m" and x["counted"] == "yes" and x["length_m"]) or (k == "yes_f" and x["counted"] == "yes" and not x["length_m"])]
        ax.scatter([float(x["lon"]) for x in q], [float(x["lat"]) for x in q], marker=m, c=c, s=s, edgecolor="white", linewidth=0.8, label=f"{lab}  {len(q)}", zorder=5)
    for t, x, y, tx, ty in (("名神 今須\n1964〜1978", 136.445, 35.35, 134.3, 37.3), ("中央道 談合坂\n〜2001", 139.08, 35.63, 137.0, 38.5), ("東京 KK線\n〜2025", 139.76, 35.67, 141.7, 35.3)):
        ax.annotate(t, (x, y), (tx, ty), fontsize=17, ha="center", arrowprops=dict(arrowstyle="-", color="#444"))
    ax.set_xlim(128.5, 146.2); ax.set_ylim(30.8, 45.7); ax.set_aspect(1.24); ax.axis("off")
    ax.legend(loc="upper left", fontsize=14, frameon=False)
    ax.set_title("使われなくなった高速道路と施設", fontsize=26)
    fig.text(0.99, 0.01, "場所は全国図用のおおよその位置。県の形は国勢調査の小地域などを加工 (CC BY 4.0)", ha="right", fontsize=10, color="#555")
    fig.tight_layout()
    save(fig, "overview.png")


def curves():
    fig, ax = plt.subplots(1, 2, figsize=(16, 9))
    for a, n, t, txt in ((ax[0], "imasu", "名神 今須", "いちばん急な所の半径\n昔 約240 m → 今 約500 m\n離れた区間の長さ\n昔 1,960 m → 今 1,540 m"),
                         (ax[1], "dango", "中央道 談合坂", "いちばん急な所の半径\n昔 約390 m → 今 約660 m\n離れた区間の長さ\n昔 1,310 m → 今 1,300 m")):
        r = list(csv.DictReader(open(C / f"{n}_profile.csv")))
        la0, lo0 = np.mean([float(x["lat"]) for x in r]), np.mean([float(x["lon"]) for x in r])
        for k, c, lab in (("old", OLD, "昔の道"), ("new", NEW, "今の道")):
            q = [x for x in r if x["line"] == k]
            a.plot([(float(x["lon"]) - lo0) * 111320 * math.cos(math.radians(la0)) for x in q], [(float(x["lat"]) - la0) * 110950 for x in q], color=c, lw=6, label=lab, solid_capstyle="round")
        a.set_xlim(-1250, 1250); a.set_ylim(-1000, 1000); a.set_aspect(1); a.axis("off")
        a.set_title(t, fontsize=26)
        a.plot([600, 1100], [-900, -900], color="#333", lw=3); a.text(850, -860, "500 m", ha="center", fontsize=15)
        a.text(-1200, 480 if n == "imasu" else 420, txt, fontsize=17, va="bottom" if n == "imasu" else "bottom")
    ax[0].legend(loc="lower left", fontsize=17, frameon=False)
    fig.suptitle("同じ縮尺で比べる、昔のカーブと今のカーブ", fontsize=28)
    fig.text(0.99, 0.01, "昔の道: 国土地理院の空中写真 (1974〜1978年) からなぞった。今の道: © OpenStreetMap contributors。半径は前後200 mの向きの変化から計算", ha="right", fontsize=11, color="#555")
    fig.tight_layout(rect=(0, 0.03, 1, 0.97))
    save(fig, "curves.png")


def pair(name, title, lon, lat, w, z, prof=None, seg=None):
    s = 900
    im = Image.new("RGB", (2 * s + 20, s + 130), "white")
    d = ImageDraw.Draw(im)
    f = lambda n: ImageFont.truetype(FONT, n, index=0)
    d.text((10, 8), title, font=f(40), fill="black")
    m = lambda lo, la: ((lo - lon) * 111320 * math.cos(math.radians(lat)) * s / w + s / 2, s / 2 - (la - lat) * 110950 * s / w)
    for i, (lay, lab) in enumerate((("gazo1", "1974〜1978年"), ("seamlessphoto", "最近の写真"))):
        a, _ = crop(lay, lon, lat, w, s, z)
        a = a.convert("RGB")
        e = ImageDraw.Draw(a)
        lines = []
        if prof:
            r = list(csv.DictReader(open(C / f"{prof}_profile.csv")))
            lines.append([m(float(x["lon"]), float(x["lat"])) for x in r if x["line"] == "old"])
        if seg:
            lines.append([m(*q) for q in seg])
        if i == 1:
            for L in lines:  # 点線で昔の道
                for q in L[::3] if prof else L:
                    e.ellipse((q[0] - 7, q[1] - 7, q[0] + 7, q[1] + 7), fill=(255, 255, 255))
                    e.ellipse((q[0] - 5, q[1] - 5, q[0] + 5, q[1] + 5), fill=(255, 90, 0))
        e.rectangle((0, 0, 250, 48), fill="black")
        e.text((10, 4), lab, font=f(28), fill="white")
        px = 200 * s / w
        e.line((s - 30 - px, s - 30, s - 30, s - 30), fill="white", width=6)
        e.text((s - 30 - px, s - 75), "200 m", font=f(26), fill="white", stroke_width=2, stroke_fill="black")
        im.paste(a, (i * (s + 20), 66))
    d.text((10, s + 76), "出典: 国土地理院 空中写真 (地理院タイル 1974〜1978年、シームレス空中写真) を加工。オレンジの点は昔の道筋", font=f(24), fill="#333")
    im = im.resize((1400, int(1400 * im.height / im.width)), Image.LANCZOS)
    im.quantize(200, method=Image.Quantize.MAXCOVERAGE).save(OUT / name, optimize=True)


def oyama():
    import json
    for l in open(C / "ab.geojsonl"):
        g = json.loads(l)["geometry"]
        if g["type"] == "LineString" and abs(g["coordinates"][0][0] - 138.9777) < 1e-3:
            c = g["coordinates"]
            return [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for a, b in zip(c, c[1:]) for t in np.linspace(0, 1, max(2, int(math.dist(a, b) * 1e5 / 15)))]


overview()
curves()
pair("pair-imasu.png", "名神高速道路 今須 (岐阜県関ケ原町)", 136.4435, 35.3482, 1700, 16, "imasu")
pair("pair-dangozaka.png", "中央自動車道 談合坂 (山梨県上野原市)", 139.0790, 35.6325, 1700, 16, "dango")
pair("pair-oyama.png", "東名高速道路 (静岡県小山町)", 138.9757, 35.3390, 800, 17, None, oyama())
for p in sorted(OUT.glob("*.png")):
    print(p.name, p.stat().st_size // 1024, "KB")
