"""海の無い府県と海の無い国が、年ごとにどうつながっていたかを数えて、地図にする。

再現の手順 (リポジトリの根で実行):
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
    python3 projects/_ideas/landlocked-nara/trial/02_history.py <jp-admin-2026-09 の data フォルダ>
入力: jp-admin-2026-09 (CC BY 4.0)。府県の統廃合の日付は「府県の変遷」(ISIDA Satosi) の表。
出力: trial/out/history.json、landlocked-history.png、provinces.png、today.png

昔の府県と国の範囲は、いまの市区町村を束ねた近似。いまの市町村の中を国境が通る所
(福知山市の旧大江町、京都市右京区の京北、郡山市の東部、真庭市の北房など) は数 km ずれる。
海に面するかどうかは面からも計算で確かめる。
"""
import json
import sys
from pathlib import Path

import geopandas as gpd
import matplotlib
import networkx as nx
import shapely

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager

for p in font_manager.findSystemFonts():
    if "NotoSansCJK-Regular" in p:
        font_manager.fontManager.addfont(p)
plt.rcParams["font.family"] = "Noto Sans CJK JP"
OUT = Path(__file__).parent / "out"
CRS = "+proj=laea +lat_0=36 +lon_0=137.5 +ellps=GRS80 +units=m"

m = gpd.read_parquet(Path(sys.argv[1]) / "municipalities.parquet",
                     columns=["pref_code", "pref", "city", "ward", "name", "geometry"])
m = m[m.pref_code.astype(int).between(2, 35)].to_crs(CRS)
m["geometry"] = shapely.make_valid(shapely.simplify(m.geometry.values, 25))
P = {k: v for k, v in m.groupby("pref")}


def pick(pref, names=None, exclude=None):
    d = P[pref]
    if names is not None:
        miss = [n for n in names if not (d.name.eq(n) | d.city.eq(n)).any()]
        assert not miss, (pref, miss)
        d = d[d.name.isin(names) | d.city.isin(names)]
    if exclude is not None:
        miss = [n for n in exclude if not (d.name.eq(n) | d.city.eq(n)).any()]
        assert not miss, (pref, miss)
        d = d[~(d.name.isin(exclude) | d.city.isin(exclude))]
    return list(d.geometry.values)


def U(*lists):
    g = shapely.union_all([shapely.buffer(x, 60) for l in lists for x in l])
    return shapely.buffer(g, -60)


TANGO = ["舞鶴市", "宮津市", "京丹後市", "伊根町", "与謝野町"]
TANBA_K = ["福知山市", "綾部市", "亀岡市", "南丹市", "京丹波町"]
KAWACHI = "東大阪市 八尾市 柏原市 松原市 羽曳野市 藤井寺市 富田林市 河内長野市 大阪狭山市 枚方市 寝屋川市 門真市 守口市 大東市 四條畷市 交野市 太子町 河南町 千早赤阪村".split()
MIMASAKA = "津山市 真庭市 美作市 勝央町 奈義町 西粟倉村 久米南町 美咲町 鏡野町 新庄村".split()
AIZU = "会津若松市 喜多方市 下郷町 檜枝岐村 只見町 南会津町 北塩原村 西会津町 磐梯町 猪苗代町 会津坂下町 湯川村 柳津町 三島町 金山町 昭和村 会津美里町".split()
IWASHIRO_E = "福島市 伊達市 桑折町 国見町 川俣町 二本松市 本宮市 大玉村 郡山市 須賀川市 鏡石町 天栄村".split()
SHIRAKAWA = "白河市 西郷村 泉崎村 中島村 矢吹町".split()
SHONAI = "鶴岡市 酒田市 庄内町 三川町 遊佐町".split()
WAKASA = "敦賀市 小浜市 美浜町 高浜町 おおい町 若狭町".split()

unit = {
    "栃木県": U(pick("栃木県")), "群馬県": U(pick("群馬県")), "埼玉県": U(pick("埼玉県")),
    "山梨県": U(pick("山梨県")), "長野県": U(pick("長野県")), "岐阜県": U(pick("岐阜県")),
    "滋賀県": U(pick("滋賀県")), "奈良県": U(pick("奈良県")),
    "京都府 (1876年8月まで)": U(pick("京都府", exclude=TANGO + ["福知山市"])),
    "北条県": U(pick("岡山県", MIMASAKA)),
    "福島県 (1876年8月まで)": U(pick("福島県", IWASHIRO_E + SHIRAKAWA)),
    "若松県": U(pick("福島県", AIZU), pick("新潟県", ["阿賀町"])),
    "山形県と置賜県": U(pick("山形県", exclude=SHONAI)),
}
honshu = shapely.union_all(shapely.buffer(m.geometry.values, 40))
coast = shapely.union_all([p.exterior for p in shapely.get_parts(shapely.buffer(honshu, -40)) if p.area > 1e6])
print("海岸線からの距離 km", {k: round(v.distance(coast) / 1000, 1) for k, v in unit.items()})


def comps(d):
    g = nx.Graph()
    g.add_nodes_from(d)
    ks = list(d)
    for i, a in enumerate(ks):
        for b in ks[i + 1:]:
            if d[a].distance(d[b]) < 150:
                L = shapely.intersection(d[a].boundary, shapely.buffer(d[b], 150)).length
                if L > 1000:
                    g.add_edge(a, b)
    return [sorted(c) for c in sorted(nx.connected_components(g), key=len, reverse=True)]


# 府県の出入り。出典は「府県の変遷」の各地方の表 (日付は 1872 年末まで旧暦)
START = ["宇都宮県", "栃木県", "群馬県", "入間県", "埼玉県", "山梨県", "長野県", "筑摩県", "岐阜県", "長浜県",
         "大津県", "奈良県", "京都府", "北条県", "福島県", "若松県", "山形県", "置賜県"]
EVENTS = [
    ("1872-10 (明治5年9月28日)", ["犬上県 (旧長浜県) が滋賀県 (旧大津県) と合併"], ["長浜県", "大津県"], ["滋賀県"]),
    ("1873-06-15", ["宇都宮県が栃木県へ", "群馬県と入間県が熊谷県へ"], ["宇都宮県", "群馬県", "入間県"], ["熊谷県"]),
    ("1876-04-18", ["奈良県が堺県へ", "北条県が岡山県へ"], ["奈良県", "北条県"], []),
    ("1876-08-21", ["京都府が丹後と天田郡を受け取り海に面する", "滋賀県が若狭と敦賀郡を受け取り海に面する",
                    "筑摩県が長野県と岐阜県へ", "熊谷県が群馬県と埼玉県へ", "福島県、若松県、磐前県が合併し海に面する",
                    "山形県、置賜県、鶴岡県が合併し海に面する"],
     ["京都府", "滋賀県", "筑摩県", "熊谷県", "福島県", "若松県", "山形県", "置賜県"], ["群馬県"]),
    ("1881-02-07", ["滋賀県の若狭と敦賀郡が福井県へ移り、滋賀県が海を失う"], [], ["滋賀県"]),
    ("1887-11-04", ["奈良県が大阪府から分かれて再び置かれる"], [], ["奈良県"]),
]
s = set(START)
log = [{"date": "1872-01 (明治4年11月末)", "count": len(s), "prefs": sorted(s)}]
for d, why, out, inn in EVENTS:
    assert set(out) <= s and not (set(inn) & (s - set(out))), d
    s = (s - set(out)) | set(inn)
    log.append({"date": d, "count": len(s), "why": why, "prefs": sorted(s)})
for l in log:
    print(l["date"], l["count"], l["prefs"])

E8 = ["栃木県", "群馬県", "埼玉県", "山梨県", "長野県", "岐阜県", "滋賀県", "奈良県"]
PHASES = [
    ("1872年初め: 18", list(unit)),
    ("1876年8月から: 6", E8[:6]),
    ("1881年2月から: 7", E8[:7]),
    ("1887年11月から今日まで: 8", E8),
]
res = {"log": log, "phases": {}}
for t, ks in PHASES:
    c = comps({k: unit[k] for k in ks})
    res["phases"][t] = c
    print(t, c)
c = comps({k: unit[k] for k in E8 + ["京都府 (1876年8月まで)"]})
res["if_kyoto_had_no_sea"] = c
print("京都府に海が無いままなら", c)

prov = {
    "大和": unit["奈良県"], "近江": unit["滋賀県"], "甲斐": unit["山梨県"], "上野": unit["群馬県"], "下野": unit["栃木県"],
    "信濃": unit["長野県"],
    "飛騨": U(pick("岐阜県", ["高山市", "飛騨市", "下呂市", "白川村"])),
    "美濃": U(pick("岐阜県", exclude=["高山市", "飛騨市", "下呂市", "白川村"])),
    "山城": U(pick("京都府", exclude=TANGO + TANBA_K)),
    "丹波": U(pick("京都府", TANBA_K), pick("兵庫県", ["丹波市", "丹波篠山市"])),
    "伊賀": U(pick("三重県", ["伊賀市", "名張市"])),
    "河内": U(pick("大阪府", KAWACHI)),
    "美作": unit["北条県"],
}
res["provinces"] = {"count": len(prov), "components": comps(prov),
                    "coast_km": {k: round(v.distance(coast) / 1000, 1) for k, v in prov.items()}}
print(res["provinces"])
for a, b in [("大和", "山城"), ("山城", "近江"), ("大和", "伊賀"), ("伊賀", "近江")]:
    L = shapely.intersection(prov[a].boundary, shapely.buffer(prov[b], 150)).length / 1000
    res.setdefault("bridge_border_km", {})[f"{a}-{b}"] = round(L, 1)
print(res["bridge_border_km"])
json.dump(res, open(OUT / "history.json", "w"), ensure_ascii=False, indent=1)

base = gpd.GeoSeries([U(list(v.geometry.values)) for v in P.values()], crs=CRS)
RED, BLUE = "#d1495b", "#2e86ab"


def draw(ax, d, title, hot=(), labels=None):
    base.plot(ax=ax, color="#e9e6df", edgecolor="#b5b0a5", linewidth=0.4)
    for k, v in d.items():
        gpd.GeoSeries([v], crs=CRS).plot(ax=ax, color=RED if k in hot else BLUE, edgecolor="white", linewidth=0.8)
        if labels:
            q = v.representative_point()
            ax.annotate(labels(k), (q.x, q.y), ha="center", va="center", fontsize=9, color="white")
    ax.set_xlim(-430000, 330000)
    ax.set_ylim(-300000, 340000)
    ax.set_title(title, fontsize=15)
    ax.axis("off")


fig, axs = plt.subplots(2, 2, figsize=(16, 14))
for ax, (t, ks) in zip(axs.ravel(), PHASES):
    draw(ax, {k: unit[k] for k in ks}, "海の無い府県の数  " + t, hot=("奈良県",))
fig.text(0.02, 0.01, "境界: jp-admin-2026-09 (国勢調査 2020 の小地域境界を加工)。昔の府県の範囲は、いまの市区町村を束ねた近似", fontsize=10)
fig.tight_layout(rect=(0, 0.02, 1, 1))
fig.savefig(OUT / "landlocked-history.png", dpi=90)
fig, ax = plt.subplots(figsize=(12, 10))
draw(ax, prov, "海の無い国 13", hot=("美作",), labels=lambda k: k)
fig.savefig(OUT / "provinces.png", dpi=90, bbox_inches="tight")
