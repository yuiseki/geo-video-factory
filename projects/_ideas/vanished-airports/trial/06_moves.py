"""移った空港の、古い滑走路といまの空港を比べる。research/moves.csv と trial/out/lengths.png、overview.png を出す。

- 年と滑走路の長さは TABLE に出典の種類つきで書いた (出典の URL は research/findings.md)。
- 大分は開港のとき 1,080 m、空港レビューと写真の読みでは最後は約 1,200 m。
- 動いた距離は、昔の滑走路の中ほどと、いまの空港の中ほどの直線。いまの空港の中ほどは OSM の飛行場の範囲。
- 標高は国土地理院の標高 API に 1 点ずつ、間を空けて聞き、控えを取る。
"""
import csv
import json
import math
import time
import urllib.request
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
CACHE = ROOT / "tmp/.cache/vanished-airports/elev.json"
plt.rcParams["font.family"] = "Noto Sans CJK JP"
# 名前: 始まり、終わり、昔の滑走路の最後の長さ、いまの空港の長さ、いまの空港の中ほど、昔の場所の役目
TABLE = {
    "女満別": (1963, 1985, 1200, 2500, 144.1652, 43.8802, "消えた"),
    "紋別": (1966, 1999, 1200, 2000, 143.4089, 44.3016, "消えた"),
    "帯広": (1964, 1981, 1500, 2500, 143.2127, 42.7323, "飛行場のまま"),
    "秋田": (1961, 1981, 1500, 2500, 140.2202, 39.6119, "消えた"),
    "広島": (1961, 1993, 1800, 3000, 132.919, 34.4398, "消えた"),
    "高松": (1958, 1989, 1200, 2500, 134.0185, 34.2186, "消えた"),
    "岡山": (1962, 1988, 1200, 3000, 133.8534, 34.7602, "飛行場のまま"),
    "南紀白浜": (1968, 1996, 1200, 2000, 135.3616, 33.6634, "消えた"),
    "北九州": (1961, 2006, 1600, 2500, 131.0317, 33.8396, "消えた"),
    "大分": (1957, 1971, 1200, 3000, 131.7326, 33.4767, "消えた"),
    "熊本": (1960, 1971, 1200, 3000, 130.861, 32.8355, "消えた"),
    "鹿児島": (1957, 1972, 1600, 3000, 130.716, 31.8012, "消えた"),
    "長崎": (1955, 1975, 1200, 3000, 129.9227, 32.914, "飛行場のまま"),
    "種子島": (1962, 2006, 1500, 2000, 130.9918, 30.6051, "消えた"),
    "奄美": (1964, 1988, 1240, 2000, 129.7106, 28.4302, "消えた"),
    "南大東": (1963, 1997, 1200, 1500, 131.2641, 25.8456, "消えた"),
    "多良間": (1971, 2003, 800, 1500, 124.6759, 24.6544, "消えた"),
    "石垣": (1956, 2013, 1500, 2000, 124.2469, 24.3955, "消えた"),
}


def elev(lon, lat, memo):
    k = f"{lon:.4f},{lat:.4f}"
    if k not in memo:
        u = f"https://cyberjapandata2.gsi.go.jp/general/dem/scripts/getelevation.php?lon={lon:.5f}&lat={lat:.5f}&outtype=JSON"
        memo[k] = json.load(urllib.request.urlopen(u, timeout=30))["elevation"]
        time.sleep(1)
    return memo[k]


def main():
    memo = json.loads(CACHE.read_text()) if CACHE.exists() else {}
    rw = {r["name"]: r for r in csv.DictReader((HERE.parent / "research/runways.csv").open())}
    rows = []
    for n, (y1, y2, a, b, lon, lat, now) in TABLE.items():
        d = e0 = ""
        e1 = elev(lon, lat, memo)
        if n in rw:
            r = rw[n]
            x, y = (float(r["lon1"]) + float(r["lon2"])) / 2, (float(r["lat1"]) + float(r["lat2"])) / 2
            d = round(math.hypot((lon - x) * 111.32 * math.cos(math.radians(y)), (lat - y) * 110.95), 1)
            e0 = elev(x, y, memo)
        rows.append([n, y1, y2, y2 - y1, a, b, d, e0, e1, now])
    CACHE.write_text(json.dumps(memo))
    with (HERE.parent / "research/moves.csv").open("w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["name", "from", "to", "years", "old_m", "now_m", "moved_km", "old_elev_m", "new_elev_m", "old_site_now"])
        w.writerows(rows)
    for r in rows:
        print(*r)
    bg = "#10141c"
    rows.sort(key=lambda r: r[4])
    fig, ax = plt.subplots(figsize=(19.2, 10.8), facecolor=bg)
    ax.set_facecolor(bg)
    for i, r in enumerate(rows):
        ax.plot([r[4], r[5]], [i, i], color="#4a5568", lw=5, zorder=1)
    ax.scatter([r[4] for r in rows], range(len(rows)), s=230, color="#ffd83d", zorder=2)
    ax.scatter([r[5] for r in rows], range(len(rows)), s=230, color="#5ad1ff", zorder=2)
    for v, t in ((1200, "いまもプロペラ機が\n飛ぶ空港の長さ"), (1800, "E170\n(小型)"), (2000, "ボーイング\n737-800")):
        ax.axvline(v, color="white", ls="--", lw=2, alpha=.75)
        ax.text(v + (-12 if v == 1800 else 12), len(rows) + 1.9, f"{v:,} m\n{t}", color="white", fontsize=21, va="top", ha="right" if v == 1800 else "left")
    ax.set_yticks(range(len(rows)), [r[0] for r in rows], color="white", fontsize=23)
    ax.set_xticks([1000, 1500, 2000, 2500, 3000], ["1,000 m", "1,500 m", "2,000 m", "2,500 m", "3,000 m"], color="white", fontsize=22)
    ax.set_ylim(-.7, len(rows) + 2)
    ax.set_xlim(700, 3100)
    ax.scatter([], [], s=230, color="#ffd83d", label="移る前の空港")
    ax.scatter([], [], s=230, color="#5ad1ff", label="いまの空港")
    ax.legend(loc="upper right", bbox_to_anchor=(1, .8), fontsize=24, facecolor=bg, labelcolor="white", edgecolor=bg)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_title("移った空港の滑走路は、どれだけ短かった？", color="white", fontsize=36, loc="left", pad=16)
    fig.tight_layout()
    fig.savefig(HERE / "out/lengths.png", dpi=100, facecolor=bg)
    overview(rows, rw, bg)


def overview(rows, rw, bg):
    """全国の地図。JP_ADMIN_DIR に jp-admin の prefectures.parquet があるフォルダを渡したときだけ描く。"""
    import os
    if "JP_ADMIN_DIR" not in os.environ:
        return
    import geopandas as gpd
    import pandas as pd
    import shapely
    g = pd.read_parquet(Path(os.environ["JP_ADMIN_DIR"]) / "prefectures.parquet", columns=["geometry"])
    geo = gpd.GeoSeries(shapely.from_wkb(g.geometry)).simplify(.01)
    fig = plt.figure(figsize=(19.2, 10.8), facecolor=bg)
    main_ax = fig.add_axes([.12, 0, .88, 1])
    isl = fig.add_axes([.02, .40, .30, .42])
    for ax, (x0, x1, y0, y1) in ((main_ax, (126.5, 147.5, 30, 45.8)), (isl, (123.6, 132, 23.8, 29.2))):
        geo.plot(ax=ax, color="#2a3242", edgecolor="none")
        ax.set_facecolor(bg)
        ax.set_xlim(x0, x1)
        ax.set_ylim(y0, y1)
        ax.set_aspect(1.2)
        ax.set_xticks([])
        ax.set_yticks([])
        for s in ax.spines.values():
            s.set_color("#56657c" if ax is isl else bg)
    off = {"大分": (12, 6), "北九州": (-20, 16), "広島": (13, -4), "長崎": (-62, 12), "熊本": (12, -10), "鹿児島": (-84, -8), "高松": (12, -14), "岡山": (-56, 12), "石垣": (6, -24), "多良間": (6, 10), "女満別": (12, -14)}
    for r in rows:
        n = r[0]
        if n in rw:
            x, y = float(rw[n]["lon1"]), float(rw[n]["lat1"])
        else:
            x, y = TABLE[n][4], TABLE[n][5]
        ax = isl if y < 29.5 else main_ax
        c = "#5ad1ff" if r[9] == "飛行場のまま" else "#ffd83d"
        ax.plot(x, y, "o", ms=13, color=c, mec="white")
        ax.annotate(n, (x, y), xytext=off.get(n, (12, -8)), textcoords="offset points", color="white", fontsize=20)
    fig.text(.03, .91, "旅客機が飛んだ昔の空港は、どこにあった？", color="white", fontsize=36)
    main_ax.plot([], [], "o", ms=13, color="#ffd83d", label="いまは飛行場ではない")
    main_ax.plot([], [], "o", ms=13, color="#5ad1ff", label="いまも別の役目の飛行場")
    main_ax.legend(loc="lower right", fontsize=22, facecolor=bg, labelcolor="white", edgecolor=bg)
    fig.text(.03, .32, "確かめた 18 か所。\n地図: jp-admin-2026-09 (デジタル庁 アドレス・ベース・レジストリ、\n令和2年国勢調査 境界データを加工)", color="#bbbbbb", fontsize=15)
    fig.savefig(HERE / "out/overview.png", dpi=100, facecolor=bg)


if __name__ == "__main__":
    main()
