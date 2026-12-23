"""確認用の図 5 枚を trial/out/ に書く。

再現の手順: 01、02、03、04 を先に実行し、JP_PREF = jp-admin-2026-09 の prefectures.parquet を指して、リポジトリの根で
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
    env JP_PREF=... python3 projects/_ideas/prefectures-without-private-railways/trial/06_figures.py
沖縄は左上の枠に移して描く。小笠原などの遠い島は描かない。
"""
import os
from pathlib import Path

import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
import shapely
from matplotlib import font_manager as fm
from shapely.geometry import MultiPolygon, Polygon

for f in fm.findSystemFonts():
    if "NotoSansCJK-Regular" in f:
        fm.fontManager.addfont(f)
plt.rcParams.update({"font.family": "Noto Sans CJK JP", "font.size": 17, "figure.facecolor": "white"})
ROOT = Path.cwd()
CACHE = ROOT / "tmp/.cache/prefectures-without-private-railways"
IDEA = ROOT / "projects/_ideas/prefectures-without-private-railways"
R, OUT = IDEA / "research", IDEA / "trial/out"
SRC = "出典: 国土数値情報 鉄道 (2025年12月31日時点、国土交通省)、行政区域 (jp-admin-2026-09) を加工"
ORANGE, BLUE, GREY, INK = "#D55E00", "#0072B2", "#D9DDE1", "#222222"

now = pd.read_csv(R / "now.csv", dtype={"pc": str})
old = pd.read_csv(R / "private-1935-by-pref.csv")
pref = gpd.read_parquet(os.environ["JP_PREF"], columns=["pref_code", "pref", "geometry"]).to_crs(4326)
# 県の面には小さな穴が数千個あり、白い縁が付くと抜けて見えるので、外側の輪だけで描く (図のためだけ。計算には使わない)
pref["geometry"] = [MultiPolygon([Polygon(q.exterior) for q in shapely.get_parts(g)]).simplify(0.004) for g in pref.geometry]


def frame(title, sub):
    fig = plt.figure(figsize=(16, 9), dpi=100)
    fig.text(.03, .93, title, fontsize=34, weight="bold", color=INK)
    fig.text(.03, .885, sub, fontsize=18, color="#555555")
    return fig


def maps(fig, draw):
    ax = fig.add_axes([.24, .02, .75, .86]); ax.set_xlim(128.4, 146.0); ax.set_ylim(30.9, 45.6)
    ok = fig.add_axes([.31, .60, .2, .2]); ok.set_xlim(127.5, 128.4); ok.set_ylim(26.0, 26.95)
    for a in (ax, ok):
        a.set_aspect(1.24 if a is ax else 1.12); a.set_xticks([]); a.set_yticks([]); draw(a)
    for s in ax.spines.values():
        s.set_visible(False)


def save(fig, name):
    fig.savefig(OUT / name); plt.close(fig); print(name, (OUT / name).stat().st_size // 1000, "KB")


zero = list(now[now.A_km < .05].pref)
assert len(zero) == 15
cut = gpd.read_parquet(CACHE / "cut.parquet").to_crs(4326)
priv = cut[(cut.kind == "private") & ~cut.cable]

fig = frame("私鉄が1本も走らない県は、15道県", "民間の会社が人を乗せて走らせる鉄道と路面電車。第三セクター、公営、ケーブルカーを除く")
def d1(a):
    pref.plot(ax=a, color=[ORANGE if p in zero else GREY for p in pref.pref], edgecolor="white", lw=.6)
    priv.plot(ax=a, color=BLUE, lw=1.6)
maps(fig, d1)
fig.text(.03, .80, "オレンジ: 私鉄が無い", color=ORANGE, weight="bold"); fig.text(.03, .76, "青い線: 私鉄", color=BLUE, weight="bold")
fig.text(.03, .24, "\n".join("、".join(zero[i:i + 2]) for i in range(0, 15, 2)), fontsize=19, linespacing=1.6)
fig.text(.03, .02, SRC, fontsize=12, color="#555555"); save(fig, "01_map_now.png")

m = now.merge(old, on="pref", how="left") if set(old.pref) <= set(now.pref) else now.assign(key=now.pref.str.replace("[都府県]$", "", regex=True)).merge(old.rename(columns={"pref": "key"}), on="key")
assert len(m) == 47 and m.companies.notna().all()
m = m.sort_values(["companies", "A_ops"])
fig = frame("1935年は、47道府県の全部に私鉄の会社があった", "県ごとの民間の会社の数。灰色が1935年4月、色が2025年末。オレンジの名前は、いま0の県")
ax = fig.add_axes([.05, .17, .93, .67]); x = range(47)
ax.bar(x, m.companies, color="#B8BEC4", width=.8); ax.bar(x, m.A_ops, color=BLUE, width=.45)
ax.set_xticks(list(x), ["\n".join(k) for k in m.key], fontsize=14)
for t, p in zip(ax.get_xticklabels(), m.pref):
    t.set_color(ORANGE if p in zero else INK)
ax.spines[["top", "right"]].set_visible(False); ax.set_ylabel("会社の数"); ax.margins(x=.01)
fig.text(.03, .015, "出典: 鉄道省監督局『地方鉄道及軌道一覧』昭和10年4月1日現在 (国立国会図書館デジタルコレクション) を数えた。1935年は会社の名が載る県に1回。いまは走る県ごとに数える\n" + SRC, fontsize=12, color="#555555")
save(fig, "02_1935_vs_now.png")

o = gpd.read_parquet(CACHE / "origin.parquet").to_crs(4326); yr = o.yr.astype(int)
share = o[yr > 0].km.sum() / o.km.sum() * 100
fig = frame("いまのJRの在来線の3分の1は、もとは民間の会社の線", f"JRの在来線 {o.km.sum():,.0f} km のうち {o[yr > 0].km.sum():,.0f} km ({share:.1f}%)。区間ごとに由来を当てた概算")
def d3(a):
    pref.plot(ax=a, color="#EEF0F2", edgecolor="white", lw=.6)
    o[yr == 0].plot(ax=a, color="#A5ACB3", lw=1.1)
    for lo, hi, c in ((1906, 1907, ORANGE), (1917, 1941, "#009E73"), (1943, 1944, "#7B3FA0")):
        o[yr.between(lo, hi)].plot(ax=a, color=c, lw=2.4)
maps(fig, d3)
for i, (lo, hi, c, s) in enumerate(((1906, 1907, ORANGE, "1906〜07年に国が買った"), (1917, 1941, "#009E73", "1917〜41年"), (1943, 1944, "#7B3FA0", "1943〜44年"))):
    fig.text(.03, .52 - i * .05, f"{s} {o[yr.between(lo, hi)].km.sum():,.0f} km", color=c, weight="bold")
fig.text(.03, .37, "灰色: 国が造った線など", color="#666666")
fig.text(.03, .02, SRC + "。買収の区間は会社の沿革をもとに当てた", fontsize=12, color="#555555"); save(fig, "03_jr_origin.png")

s = now.assign(a=lambda d: d.A_km / d.total * 100).sort_values("a", ascending=False).head(12)[::-1]
fig = frame("線路の半分より多くが私鉄の都府県は、奈良と大阪と東京", "県の中の鉄道の長さ (新幹線を含む) に占める私鉄の割合。上から12都府県")
ax = fig.add_axes([.12, .1, .82, .75]); b = ax.barh(s.pref, s.a, color=[ORANGE if v > 50 else BLUE for v in s.a])
for r, v, k in zip(b, s.a, s.A_km):
    ax.text(v + .6, r.get_y() + .4, f"{v:.1f}%  ({k:,.0f} km)", va="center")
ax.set_xlim(0, 80); ax.spines[["top", "right", "bottom"]].set_visible(False); ax.set_xticks([])
fig.text(.03, .02, SRC + "。大阪は大阪メトロを含む", fontsize=12, color="#555555"); save(fig, "04_share.png")

l = pd.read_csv(R / "last-private.csv").sort_values("year", ascending=False)
col = {"国が買った": ORANGE, "跡に国の鉄道ができた": "#E69F00", "戦争": "#444444", "車とバスの時代に廃止": BLUE, "鉱山の鉄道": "#8C564B", "大雨の被害で休み廃止": "#56B4E9", "持ち主が変わった": "#009E73"}
fig = frame("最後の私鉄が消えた年は、1936年から2014年までばらばら", "人を乗せる民間の鉄道が、その県から無くなった年。色は消え方")
ax = fig.add_axes([.12, .1, .85, .75])
for i, r in enumerate(l.itertuples()):
    ax.plot([1930, r.year], [i, i], color="#E3E6E9", lw=9, solid_capstyle="butt"); ax.plot(r.year, i, "o", ms=15, color=col[r.type])
    ax.text(r.year + 1.6, i, f"{r.year}年 {r.company} ({r.type})", va="center", fontsize=15)
ax.set_yticks(range(15), l.pref); ax.set_xlim(1930, 2060); ax.set_xticks([1940, 1960, 1980, 2000, 2020]); ax.spines[["top", "right", "left"]].set_visible(False)
fig.text(.03, .02, "出典: 会社の資料、国会会議録、報道など (research/last-private.csv)。二次の資料だけの県があり、制作の前に確かめ直す", fontsize=12, color="#555555")
save(fig, "05_last_year.png")
