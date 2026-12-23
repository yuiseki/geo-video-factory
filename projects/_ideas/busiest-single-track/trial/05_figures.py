"""全国の単線の地図、3 つの順位、湘南モノレールのすれ違いの模式図を描く。

手順: 02_sections.py、04_key_lines.py のあと、リポジトリの根で (systemd-run で囲む)
  ADMIN=<jp-admin-2026-09 の municipalities.parquet> python3 05_figures.py
本数は research/trains_per_day.csv (公式の時刻表を数えた合計)。乗る人は各社の公表値。
"""
import os
from pathlib import Path
import numpy as np, pandas as pd, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, geopandas as gpd
plt.rcParams["font.family"] = "Noto Sans CJK JP"
H = Path(__file__).resolve().parents[1]; O = H / "trial/out"; O.mkdir(exist_ok=True)
C = "tmp/.cache/busiest-single-track/"; S = pd.read_parquet(C + "samples2.parquet"); S = S[(S.kind != "新幹線") & (S.n > 0)]
BG, FG, RED, GR = "#f7f5ef", "#22262b", "#d1432f", "#9aa3ab"
def save(f, n): f.savefig(O / n, dpi=100, facecolor=BG); plt.close(f); print(n, os.path.getsize(O / n) // 1024, "KB")
# 1 地図
a = gpd.read_parquet(os.environ["ADMIN"]); a = a.set_crs(4326, allow_override=True) if a.crs is None else a.to_crs(4326); a = a.geometry.simplify(.01)
f = plt.figure(figsize=(19.2, 10.8), facecolor=BG)
def panel(rect, x, y, s):
    ax = f.add_axes(rect); ax.set_facecolor(BG); a.plot(ax=ax, color="#e6e2d6", edgecolor="none")
    for v, c, z, k in ((False, GR, 2, .8), (True, RED, 3, 1)): d = S[S.single == v]; ax.scatter(d.lon, d.lat, s=s * k, c=c, lw=0, zorder=z)
    ax.set_xlim(*x); ax.set_ylim(*y); ax.set_aspect(1 / np.cos(np.radians(np.mean(y)))); ax.set_xticks([]); ax.set_yticks([]); return ax
A = panel([.30, .02, .69, .96], (128.5, 146.2), (30.8, 45.7), 1.6); [q.set_visible(False) for q in A.spines.values()]
panel([.015, .05, .33, .47], (139.05, 140.35), (35.2, 36.05), 5)
km, sk = S.len.sum() / 1000, S.len[S.single].sum() / 1000
f.text(.015, .93, "線路が 1 本しかない所 (赤)", fontsize=38, color=FG, weight="bold"); f.text(.015, .865, f"新幹線を除く {km:,.0f} km のうち {sk:,.0f} km、{100 * sk / km:.0f} %", fontsize=27, color=FG)
f.text(.015, .80, "灰色は 2 本以上。沖縄県は単線が 0 km (図の外)", fontsize=22, color=FG); f.text(.015, .54, "東京のまわり", fontsize=24, color=FG)
f.text(.015, .015, "国土数値情報 鉄道データ N02-25 (国土交通省、CC BY 4.0) と © OpenStreetMap contributors (ODbL) から計算", fontsize=14, color=FG); save(f, "map_single_track.png")
# 2 順位
K = pd.read_csv(H / "research/key_lines.csv"); K["n"] = K.a + "〜" + K.b
U = K[(K.a.isin(["練馬", "西新井", "柴又", "夙川", "馬橋"])) | ((K.a == "新津田沼")) | ((K.a == "国分寺") & (K.b != "東村山"))].nlargest(7, "den1000")
nm = {"豊島線": "西武豊島線", "大師線": "東武大師線", "松戸線": "京成松戸線", "金町線": "京成金町線", "国分寺線": "西武国分寺線", "多摩湖線": "西武多摩湖線", "甲陽線": "阪急甲陽線", "流山線": "流鉄流山線"}
T = pd.read_csv(H / "research/trains_per_day.csv").nlargest(7, "total")
P = [("JR川越線 大宮〜川越 (日進から単線)", 83567), ("西武新宿線 本川越の手前", 49743), ("千歳線 新千歳空港の手前", 41570), ("宇野線 岡山〜茶屋町 (一部複線)", 40457), ("篠栗線 吉塚〜篠栗", 34787), ("八高線 八王子〜拝島", 28801), ("相模線 茅ケ崎〜橋本", 28484)]
f, x = plt.subplots(1, 3, figsize=(19.2, 10.8), facecolor=BG); f.subplots_adjust(.02, .09, .985, .80, .10)
for ax, t, L, u in ((x[0], "まわりに住む人 (1 km² あたり)", [(nm[r.line] + " " + r.n, r.den1000) for r in U.itertuples()], "人"), (x[1], "1 日に乗る人", P, "人"), (x[2], "平日 1 日の列車 (上下の合計)", [(r.line + " " + r.section, r.total) for r in T.itertuples()], "本")):
    m = L[0][1]; ax.set_facecolor(BG)
    for i, (n, v) in enumerate(L):
        ax.barh(i, v / m, .42, color=RED if i == 0 else GR); ax.text(0, i - .33, n, fontsize=19, color=FG, va="center"); ax.text(max(v / m - .02, .1), i, f"{v:,}{u}", fontsize=20, color="white", va="center", ha="right", weight="bold")
    ax.set_xlim(0, 1.02); ax.set_ylim(len(L) - .5, -.7); ax.axis("off"); ax.set_title(t, fontsize=26, color=FG, loc="left", pad=14, weight="bold")
f.text(.02, .92, "物差しを変えると、1 位の単線が入れ替わる", fontsize=40, color=FG, weight="bold")
f.text(.02, .02, "左: 2020 年国勢調査 250 m メッシュから計算、南武支線は扱いが割れるため除く。中: 各社の公表値、本川越と新千歳空港は終点の駅の乗り降り。右: 各社の時刻表を数えた数、一部は片道の 2 倍", fontsize=15, color=FG); save(f, "ranking.png")
# 3 すれ違い
ST = [("大船", 0), ("富士見町", .9), ("湘南町屋", 2.0), ("湘南深沢", 2.6), ("西鎌倉", 4.7), ("片瀬山", 5.5), ("目白山下", 6.2), ("湘南江の島", 6.6)]
f = plt.figure(figsize=(19.2, 10.8), facecolor=BG); ax = f.add_axes([.12, .13, .86, .66], facecolor=BG); X = [0, 3.75, 7.5, 11.25, 15]; Y = [0, .9, 2.6, 4.7, 6.2]
# 7.5 分おきなら、すれ違いは 3.75 分ごと。4 つのすれ違い駅を順に通る
tm = [0, 1.9, 5.6, 9.4, 13.1, 14.0]; yy = [0, .9, 2.6, 4.7, 6.2, 6.6]
for s in np.arange(-15, 45, 7.5):
    ax.plot(np.array(tm) + s, yy, color=RED, lw=4); ax.plot(3.8 + s - np.array(tm), yy, color="#2f6db5", lw=4)
for n, y in ST: k = n in ("富士見町", "湘南深沢", "西鎌倉", "目白山下"); ax.axhline(y, color=FG, lw=2.2 if k else .6, alpha=.55 if k else .3); ax.text(-.4, y, n, ha="right", va="center", fontsize=22 if k else 17, color=FG, weight="bold" if k else "normal")
for s in np.arange(-15, 45, 3.75):
    for i, y in enumerate((.9, 2.6, 4.7, 6.2)):
        t = tm[i + 1] + 7.5 * round((s) / 7.5)
        if 0 <= t <= 30: ax.scatter(t, y, s=230, color="white", edgecolor=FG, lw=3, zorder=5)
ax.set_xlim(0, 30); ax.set_ylim(6.75, -.15); ax.set_yticks([]); ax.set_xticks(range(0, 31, 5)); ax.set_xticklabels([f"{v} 分" for v in range(0, 31, 5)], fontsize=20, color=FG); [q.set_visible(False) for q in ax.spines.values()]
f.text(.02, .915, "線路 1 本で、上り下りあわせて 1 時間に 16 本", fontsize=40, color=FG, weight="bold"); f.text(.02, .845, "湘南モノレール。赤と青が、白い丸の 4 つの駅でだけすれ違う", fontsize=27, color=FG)
f.text(.02, .02, "模式図。運転間隔 (7 分 30 秒) は会社の時刻表、すれ違いの駅は会社のサイト。駅の間の細かい時刻は説明用に置いた値", fontsize=16, color=FG); save(f, "crossing_diagram.png")
