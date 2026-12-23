"""全国の地図 out/map.png と、駅からの距離の前と後の図 out/station.png を作る。01_sites.py の後に実行する。

都道府県の形は、手元の都道府県界の表 (環境変数 PREF にファイルの場所を入れる)。
"""
import csv
import os
from pathlib import Path

import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.lines import Line2D

HERE = Path(__file__).resolve().parent
OUT = HERE / "out"
F = "/usr/share/fonts/opentype/noto/NotoSansCJK-Medium.ttc"
font_manager.fontManager.addfont(F)
plt.rcParams["font.family"] = font_manager.FontProperties(fname=F).get_name()
BG, LAND, LINE, INK = "#10141c", "#2b3342", "#4a5468", "#e8ebf0"
COL = {"動いた": "#ff9f43", "同じ場所": "#4fc3f7", "無くなった": "#f06292", "決められない": "#9aa3b2"}
MARK = {"動いた": "o", "同じ場所": "s", "無くなった": "X", "決められない": "D"}
LEFT = {"静岡", "和歌山", "広島", "山口", "福岡", "佐賀", "三池", "松江", "鳥取", "福井", "函館", "青森", "秋田", "神戸", "松山", "新潟", "長崎", "甲府", "樺戸", "金沢", "鹿児島"}
# 名前が重なる所だけ、線を引いて離す: (点からの横, 縦)。単位はポイント
AWAY = {"京都": (-30, 62), "膳所": (18, 40), "大阪": (14, -95), "神戸": (-60, 70), "奈良": (22, -48), "安濃津": (34, -28), "和歌山": (-8, -75),
        "浦和": (74, 14), "小菅": (72, -4), "千葉": (44, -18), "水戸": (18, 2), "高知": (-16, -24), "横浜": (30, -30), "宇都宮": (30, 14), "山形": (-34, -4), "宮城": (24, 4),
        "三池": (-46, 2), "長崎": (-34, -14), "佐賀": (-34, 6), "熊本": (26, -4), "岡山": (-26, 26), "高松": (22, 14), "徳島": (-14, -46), "長野": (-34, 44), "前橋": (-22, 34), "名古屋": (28, -20)}


def national(rows):
    fig, ax = plt.subplots(figsize=(19.2, 10.8), dpi=100, facecolor=BG)
    inset = fig.add_axes([0.665, 0.06, 0.13, 0.20], facecolor=BG)
    pref = gpd.read_parquet(os.environ["PREF"])
    pref["geometry"] = pref.geometry.simplify(0.01)
    for a in (ax, inset):
        pref.plot(ax=a, color=LAND, edgecolor=LAND, linewidth=0.6)
    for r in rows:
        if r["name"] in ("東京", "市谷", "巣鴨", "堀川"):
            continue
        if r["lat"]:
            la, lo = float(r["lat"]), float(r["lon"])
        else:
            la, lo = 36.0618, 136.2231
        a = inset if r["name"] == "沖縄" else ax
        a.plot(lo, la, MARK[r["status"]], ms=11, color=COL[r["status"]], mec=BG, mew=1.2, zorder=5)
        name = {"小菅": "東京の4か所", "大阪": "大阪の2か所"}.get(r["name"], r["name"])
        left = r["name"] in LEFT
        dx, dy = AWAY.get(r["name"], (-9 if left else 9, 0))
        a.annotate(name, (lo, la), (dx, dy), textcoords="offset points", ha="right" if dx < 0 else "left", va="center", fontsize=13, color=INK, zorder=6,
                   arrowprops=dict(arrowstyle="-", color="#8b96aa", lw=0.8) if r["name"] in AWAY else None)
    ax.set(xlim=(124.6, 149.6), ylim=(30.7, 45.7), aspect=1.24)
    ax.axis("off")
    inset.set(xlim=(127.4, 128.5), ylim=(25.95, 26.95), aspect=1.1, xticks=[], yticks=[])
    for s in inset.spines.values():
        s.set_color(LINE)
    fig.text(0.02, 0.945, "明治43年の監獄 56か所は、その後どうなったか", fontsize=34, color=INK)
    n = {k: sum(r["status"] == k for r in rows) for k in COL}
    lab = {"動いた": "別の場所へ動いた", "同じ場所": "同じ場所に残る", "無くなった": "引っ越さずに終わった", "決められない": "資料で決められない"}
    ax.legend(handles=[Line2D([], [], marker=MARK[k], ls="", ms=16, color=COL[k], label=f"{lab[k]}  {n[k]}か所") for k in COL],
              loc="upper left", bbox_to_anchor=(0.0, 0.93), fontsize=21, frameon=False, labelcolor=INK)
    fig.text(0.02, 0.02, "名簿: 現行法令輯覧 明治43年上巻 (国立国会図書館)。分監は含まない。都道府県界: 国土数値情報 (行政区域データ) を加工", fontsize=14, color="#aab2c0")
    ax.set_position([0.0, 0.05, 1.0, 0.89])
    fig.savefig(OUT / "map.png", facecolor=BG)


def station(rows):
    d = [r for r in rows if r["status"] == "動いた" and r["station_km_before"] != "" and r["station_km_after"] != ""]
    d = [r for r in d if r["name"] not in ("小菅", "宇都宮", "鹿児島")]
    d.sort(key=lambda r: float(r["station_km_before"]))
    fig, ax = plt.subplots(figsize=(19.2, 10.8), dpi=100, facecolor=BG)
    ax.set_facecolor(BG)
    for i, r in enumerate(d):
        b, a = float(r["station_km_before"]), float(r["station_km_after"])
        ax.plot([i, i], [b, a], color="#5b6780", lw=3, zorder=1)
        ax.plot(i, b, "o", color="#ff9f43", ms=11, zorder=3)
        ax.plot(i, a, "s", color="#4fc3f7", ms=11, zorder=2)
    ax.set_xticks(range(len(d)), [r["name"] for r in d], rotation=90, fontsize=17, color=INK)
    ax.tick_params(axis="y", labelsize=17, colors=INK)
    ax.set_ylabel("いまの街の駅からの直線距離 (km)", fontsize=19, color=INK)
    ax.grid(axis="y", color="#2b3342")
    ax.set_axisbelow(True)
    for s in ax.spines.values():
        s.set_visible(False)
    ax.legend(handles=[Line2D([], [], marker="o", ls="", ms=14, color="#ff9f43", label="明治43年の監獄"),
                       Line2D([], [], marker="s", ls="", ms=14, color="#4fc3f7", label="最後の引っ越し先")], fontsize=21, frameon=False, labelcolor=INK, loc="upper left")
    fig.text(0.02, 0.945, f"監獄は、駅からどれだけ遠ざかったか ({len(d)}か所)", fontsize=34, color=INK)
    fig.text(0.02, 0.015, "図から外した所: 小菅と宇都宮 (栃木県黒羽へ)、鹿児島 (50 km)、福井 (前の場所が不明)。前の場所には町の代表点で置いた所がある", fontsize=14, color="#aab2c0")
    ax.set_position([0.055, 0.19, 0.93, 0.73])
    fig.savefig(OUT / "station.png", facecolor=BG)


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    rows = list(csv.DictReader((HERE.parent / "research/sites.csv").open()))
    national(rows)
    station(rows)
