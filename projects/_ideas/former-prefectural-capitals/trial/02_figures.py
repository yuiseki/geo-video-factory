"""府県の数の推移を数え直し、全国の地図と一緒に PNG にする。01_towns.py の後に、同じやり方で実行する (HF_DATA が要る)。

out/map_former_capitals.png   元の県庁の街 45 と、次の県庁の街を結ぶ線
out/prefecture_count.png      府県の数。1871 年末の 75 から、廃止と再置を 1 件ずつ足し引きする
out/count_events.csv          その 1 件ずつ

検算: 内閣統計局『府県及北海道境域沿革一覧』第 1 編 (1910 年、https://dl.ndl.go.jp/pid/762898) の緒言が書く
3 府 72 県 (明治 4 年)、3 府 59 県 (9 年の初め)、3 府 35 県 (9 年の末)、3 府 44 県 (16 年) と合わなければ止まる。
琉球藩と開拓使、1886 年からの北海道庁は府県に数えない。最後の線だけ、北海道を足した 47 と書く。東京が都になっても数は同じ。
"""
import os
from datetime import date
from pathlib import Path

import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from shapely.geometry import MultiPolygon, Polygon

HERE = Path(__file__).parent
OUT = HERE / "out"
HF = Path(os.environ.get("HF_DATA", "."))
plt.rcParams.update({"font.family": "Noto Sans CJK JP", "font.size": 15, "axes.spines.top": False, "axes.spines.right": False})
OLD, NEW, ACC = "#d9731a", "#1f4e79", "#1f6fb4"
EV = [("1872-10-27", -1, "七尾"), ("1872-10-30", -1, "犬上"), ("1872-12-27", -1, "額田"), ("1873-01-14", -1, "足羽"),
      ("1873-01-15", -1, "八代"), ("1873-01-15", -1, "美々津と都城を宮崎に"), ("1873-02-20", -1, "香川"), ("1873-02-20", -1, "石鉄と神山を愛媛に"),
      ("1873-06-10", -1, "柏崎"), ("1873-06-15", -1, "入間と群馬を熊谷に"), ("1873-06-15", -1, "宇都宮"), ("1873-06-15", -1, "印旛と木更津を千葉に"),
      ("1875-05-07", -1, "新治"), ("1875-09-05", 1, "香川を再置"), ("1875-12-10", -1, "小田"),
      *[("1876-04-18", -1, x) for x in "足柄 相川 度会 磐井 新川 浜田 北条 小倉 佐賀 奈良".split()],
      *[("1876-08-21", -1, x) for x in "豊岡 飾磨 筑摩 浜松 磐前 若松 鶴岡 置賜 敦賀 名東 香川 鳥取 三潴 宮崎".split()],
      ("1879-04-04", 1, "沖縄"), ("1880-03-02", 1, "徳島"), ("1881-02-07", 1, "福井"), ("1881-02-07", -1, "堺"), ("1881-09-12", 1, "鳥取"),
      *[("1882-02-08", 1, x) for x in "函館 札幌 根室".split()], *[("1883-05-09", 1, x) for x in "富山 佐賀 宮崎".split()],
      *[("1886-01-26", -1, x) for x in "函館 札幌 根室".split()], ("1887-11-04", 1, "奈良"), ("1888-12-03", 1, "香川")]
CAP = {"さいたま市": (35.861, 139.646), "札幌市": (43.064, 141.347), "盛岡市": (39.704, 141.153), "福島市": (37.750, 140.468), "山形市": (38.240, 140.363),
       "水戸市": (36.366, 140.471), "宇都宮市": (36.566, 139.884), "前橋市": (36.391, 139.061), "千葉市": (35.605, 140.123),
       "横浜市": (35.448, 139.643), "新潟市": (37.902, 139.023), "富山市": (36.695, 137.211), "金沢市": (36.565, 136.656),
       "長野市": (36.651, 138.181), "岐阜市": (35.423, 136.760), "静岡市": (34.977, 138.383), "名古屋市": (35.180, 136.907),
       "津市": (34.730, 136.509), "大津市": (35.004, 135.868), "神戸市": (34.691, 135.183), "大阪市": (34.686, 135.520),
       "松江市": (35.472, 133.051), "岡山市": (34.662, 133.935), "松山市": (33.842, 132.766), "福岡市": (33.606, 130.418),
       "佐賀市": (33.249, 130.299), "熊本市": (32.790, 130.742), "宮崎市": (31.911, 131.424)}


def count():
    e = pd.DataFrame(EV, columns=["day", "step", "what"])
    e["n"] = 75 + e.step.cumsum()
    at = lambda d: int(e.n[e.day <= d].iloc[-1])
    assert (at("1876-01-31"), at("1876-12-31"), at("1883-12-31"), at("1888-12-31")) == (62, 38, 47, 46)
    e.to_csv(OUT / "count_events.csv", index=False)
    x = [date(1871, 12, 31), *[date.fromisoformat(d) for d in e.day], date(1890, 1, 1)]
    y = [75, *e.n, 46]
    f, ax = plt.subplots(figsize=(16, 9))
    ax.step(x, y, where="post", color=ACC, lw=4)
    ax.fill_between(x, y, step="post", color=ACC, alpha=.12)
    for d, v, s, dx, dy in [(date(1871, 12, 31), 75, "1871 年末 75", 12, 6), (date(1873, 6, 15), 63, "1873 年 6 月 63", 12, 10),
                            (date(1876, 8, 21), 38, "1876 年 8 月 38 (最少)", -40, -34), (date(1883, 5, 9), 47, "1883 年 5 月 47", -30, 14),
                            (date(1888, 12, 3), 46, "1888 年 12 月 46\n北海道を足すと 47", -60, 16)]:
        ax.annotate(s, (d, v), (dx, dy), textcoords="offset points", fontsize=20, color="#222")
    ax.set(ylim=(0, 84), xlim=(date(1871, 7, 1), date(1890, 1, 1)), ylabel="府と県の数")
    ax.set_title("府と県の数は、5 年で 75 から 38 に減り、7 年で今の数の近くへ戻った", loc="left", fontsize=23, pad=16)
    f.text(.01, .01, "明治 4 年 11 月の整理の後から。琉球藩、開拓使、北海道庁は数えない。数の検算: 内閣統計局『府県及北海道境域沿革一覧』(1910 年)", fontsize=12, color="#666")
    f.tight_layout(rect=(0, .03, 1, 1))
    f.savefig(OUT / "prefecture_count.png", dpi=110)


def draw(ax, t, pref, box, size, off):
    pref.plot(ax=ax, color="#ececec", edgecolor="#b5b5b5", lw=.7)
    for _, r in t.iterrows():
        a = CAP.get(r.to) or tuple(t.loc[t.now == r.to, ["lat", "lon"]].iloc[0])
        ax.annotate("", (a[1], a[0]), (r.lon, r.lat), arrowprops=dict(arrowstyle="-|>", color=OLD, lw=1.6, alpha=.8, shrinkA=3, shrinkB=2))
    used = {r.to for r in t.itertuples()} & set(CAP)
    for u in used:
        la, lo = CAP[u]
        ax.plot(lo, la, "s", color=NEW, ms=7, zorder=5)
        if box[0] < lo < box[1] and box[2] < la < box[3]:
            ax.annotate(u[:-1], (lo, la), off.get(u, (6, 4)), textcoords="offset points", fontsize=size - 2, color=NEW, zorder=6)
    ax.plot(t.lon, t.lat, "o", color=OLD, ms=9, mec="white", zorder=6)
    for r in t.itertuples():
        if box[0] < r.lon < box[1] and box[2] < r.lat < box[3]:
            n = r.town.split(" ")[0].replace("榎津と若津", "大川")
            ax.annotate(n, (r.lon, r.lat), off.get(n, (6, -14)), textcoords="offset points", fontsize=size, color="#9a4a05", weight="bold", zorder=7)
    ax.set(xlim=box[:2], ylim=box[2:], xticks=[], yticks=[])
    ax.set_aspect(1.22)
    for s in ax.spines.values():
        s.set_visible(False)


def maps():
    t = pd.read_csv(HERE / "towns.csv").fillna("")
    pref = gpd.read_parquet(HF / "jp-admin-2026-09/data/prefectures.parquet")
    # 市町村をつないだ跡の細かいすき間を、少しふくらませて埋めてから戻す
    solid = lambda g: MultiPolygon([Polygon(q.exterior) for q in getattr(g, "geoms", [g]) if q.area > 1e-4])
    pref["geometry"] = pref.geometry.simplify(.002).buffer(.006).buffer(-.006).map(solid).simplify(.003)
    f = plt.figure(figsize=(19.2, 16))
    off = {"津市": (-22, -4), "山田": (6, -12), "四日市": (8, 2), "大津市": (-34, -14), "神戸市": (-10, -20), "大阪市": (8, 2), "堺": (8, -10), "彦根": (-34, 6),
           "千葉市": (8, 0), "行徳": (-34, -10), "流山": (8, 4), "川越": (-40, -8), "熊谷": (8, 2), "さいたま市": (-34, -20), "高崎": (-38, -10), "前橋市": (-34, 6), "酒田": (-38, 4),
           "鶴岡": (-40, -8), "登米": (8, -8), "一関": (8, 2), "小田原": (-20, -20), "岐阜市": (-34, 4), "笠松": (-36, -10), "美川": (-36, -8), "魚津": (8, 0),
           "栃木": (6, -16), "米沢": (-6, -20), "若松": (-10, -20), "磐城平": (-6, -20), "大川": (-10, -18), "久留米": (8, -4), "佐賀市": (-34, 8), "伊万里": (-16, -20),
           "小倉": (8, 2), "福岡市": (-30, 8), "姫路": (-14, 10), "笠岡": (-20, -18), "富山市": (-12, -18)}
    a = f.add_axes([.0, .37, .5, .55]); draw(a, t, pref, (137.55, 142.2, 35.05, 39.95), 15, off)
    a = f.add_axes([.5, .37, .5, .55]); draw(a, t, pref, (134.3, 138.65, 33.4, 37.6), 15, off)
    a = f.add_axes([.0, .03, .33, .34]); draw(a, t, pref, (129.2, 132.3, 31.0, 34.3), 14, off)
    a = f.add_axes([.34, .03, .35, .34]); draw(a, t, pref, (131.6, 134.4, 32.9, 35.9), 14, off)
    a = f.add_axes([.70, .03, .30, .34]); draw(a, t, pref, (139.3, 146.6, 41.2, 45.7), 14, off)
    f.text(.015, .955, "昔は県庁があって、いまは県庁が無い 45 の街", fontsize=32, weight="bold")
    f.text(.015, .93, "橙の丸が元の県庁の街。矢印の先が、県庁が次に移った街、または県が入った先の県庁の街 (紺の四角)。県が分かれた時は、街が入った側", fontsize=15, color="#444")
    f.text(.015, .008, "1871 年末の整理の後。仮の県庁を含む。境界は今の都道府県。治所: 『地方沿革略譜』(1882 年)、県史、市史。地図の範囲は一部が重なる", fontsize=13, color="#666")
    f.savefig(OUT / "map_former_capitals.png", dpi=100, facecolor="white")


OUT.mkdir(exist_ok=True)
count()
maps()
