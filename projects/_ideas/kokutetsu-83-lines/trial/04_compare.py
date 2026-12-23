"""残った線と消えた線を、先に決めた 7 つの条件で比べる (条件は research/findings.md の冒頭)。
再現: 01〜03 のあとに、リポジトリの根で
  tmp/.cache/lost-rail-cities/venv/bin/python projects/_ideas/kokutetsu-83-lines/trial/04_compare.py
入力: 1980 年の人口は内閣府「選択する未来」委員会の市区町村別人口 (国勢調査、2014 年 4 月の境)、市町村の境は lost-rail-cities の muni.parquet、
  新幹線の駅は N02-25 のうち 1990 年に開いていたもの。結果: research/compare.csv
"""
import csv, json, math, statistics as S
from pathlib import Path
import geopandas as gpd
from shapely.geometry import Point

H = Path(__file__).resolve().parents[1]
R = H.parents[2]
C = R / "tmp/.cache/kokutetsu-83-lines"
fs = json.load(open(C / "lines.geojson"))["features"]
st = json.load(open(R / "tmp/.cache/lost-rail-cities/n02/N02-25_GML/UTF-8/N02-25_Station.geojson"))["features"]
km = lambda a, b: 111.2 * math.hypot((a[0] - b[0]) * math.cos(math.radians((a[1] + b[1]) / 2)), a[1] - b[1])
NEW = {"品川", "本庄早稲田", "厚狭"}  # 1990 年より後に開いた駅
north = 39.71  # 盛岡より北は 2002 年から
shin = {}
for f in st:
    p = f["properties"]
    if p["N02_003"] in ("東海道新幹線", "山陽新幹線", "東北新幹線", "上越新幹線") and p["N02_005"] not in NEW:
        c = f["geometry"]["coordinates"][0]
        if not (p["N02_003"] == "東北新幹線" and c[1] > north):
            shin[p["N02_005"]] = c
pop = {}
for r in csv.reader(open(C / "src/cao1.csv", encoding="cp932", errors="ignore")):
    if len(r) > 4 and r[1].strip().isdigit():
        try:
            pop[r[1].strip().zfill(6)[:5]] = (r[0], int(r[4].replace(",", "")))
        except ValueError:
            pass
m = gpd.read_parquet(R / "tmp/.cache/lost-rail-cities/muni.parquet")
code = next(c for c in m.columns if c != "geometry" and m[c].astype(str).str.fullmatch(r"\d{5,6}").mean() > .9)
idx = m.sindex


def town(p):
    g = Point(p)
    i = [j for j in idx.query(g, predicate="intersects")]
    if not i:
        i = [int(m.distance(g).values.argmin())]
    return str(m.iloc[i[0]][code])[:5]


# 両端とも国鉄の旅客の線につながっていた線 (駅の接続から。1980 年の国鉄の線路図で手で決めた)
BOTH = set("添田線 漆生線 胆振線 宮之城線 大隅線 二俣線 湧網線 伊勢線 佐賀線 志布志線 羽幌線 標津線 天北線 名寄本線 池北線 山野線 松浦線 上山田線 宮津線 伊田線 糸田線 田川線".split())
# 工事中の線とつながる線。1980-02-13 の国会で鉄道建設公団の総裁が挙げた、建設中の AB 線 20 線の端の駅を持つ線区
# https://kokkai.ndl.go.jp/txt/109115261X00219800213/377
# 美幸線、興浜線、名羽線 (羽幌線)、鷹角線 (角館線、阿仁合線)、久慈線 (久慈線、宮古線)、盛線、野岩線 (会津線)、佐久間線 (二俣線)、
# 樽見線、宿毛線 (中村線)、岩日北線 (岩日線)、油須原線 (上山田線、田川線)、高千穂線 (高千穂線、高森線)。残る 7 線は 83 本につながらない
NEWLINE = set("美幸線 興浜北線 興浜南線 羽幌線 角館線 阿仁合線 久慈線 宮古線 盛線 会津線 二俣線 樽見線 中村線 岩日線 上山田線 田川線 高千穂線 高森線".split())
out = []
for f in fs:
    p, g = f["properties"], f["geometry"]["coordinates"]
    ends = [g[0][0], g[0][-1]] + ([g[1][-1]] if p["name"] == "標津線" else [])
    t = [town(e) for e in ends]
    pp = [pop.get(x, ("?", None)) for x in t]
    v = min((x for x in pp if x[1]), key=lambda x: x[1], default=("?", None))
    d = min((km(e, c), n) for e in ends for n, c in shin.items())
    out.append(dict(name=p["name"], phase=p["phase"], to=p["to"], now=p["now"], density=int(p["density"]), km=float(p["km"]), both_ends=int(p["name"] in BOTH),
                    small_end=v[0], small_end_pop1980=v[1], shinkansen=d[1], shinkansen_km=round(d[0], 1), new_line=int(p["name"] in NEWLINE), hokkaido=int(p["pref"] == "北海道")))
with open(H / "research/compare.csv", "w", newline="") as f:
    w = csv.DictWriter(f, out[0].keys(), lineterminator="\n")
    w.writeheader()
    w.writerows(out)


def num(k, a, b):
    x, y = [r[k] for r in a if r[k] is not None], [r[k] for r in b if r[k] is not None]
    q = sum((i > j) + .5 * (i == j) for i in x for j in y) / len(x) / len(y)
    return f"中央値 {S.median(x):,.0f} 対 {S.median(y):,.0f}、残った方が大きい割合 {q:.2f} (n={len(x)}, {len(y)})"


def group(label, rows):
    a, b = [r for r in rows if r["to"] == "鉄道"], [r for r in rows if r["to"] == "バス"]
    print(f"\n== {label}: 鉄道 {len(a)}、バス {len(b)}")
    if not a or not b:
        return
    for k in ("density", "km", "small_end_pop1980", "shinkansen_km"):
        print(" ", k, num(k, a, b))
    for k in ("both_ends", "new_line", "hokkaido"):
        for v in (1, 0):
            s = [r for r in rows if r[k] == v]
            if s:
                print(" ", k, "はい" if v else "いいえ", f"{sum(r['to'] == '鉄道' for r in s)} / {len(s)}")


group("83 線", out)
for n in "123":
    group(f"第{n}次", [r for r in out if r["phase"] == n])
group("北海道のほか", [r for r in out if not r["hokkaido"]])
print("\n== 客の数の区切りごとに、鉄道で残った割合 (83 線、北海道のほか)")
for lo, hi in ((0, 500), (500, 1000), (1000, 1500), (1500, 2000), (2000, 4000)):
    for s in ([r for r in out if lo <= r["density"] < hi], [r for r in out if lo <= r["density"] < hi and not r["hokkaido"]]):
        print(f"  {lo}〜{hi}: {sum(r['to'] == '鉄道' for r in s)} / {len(s)}", end="  ")
    print()
r38 = [r for r in out if r["to"] == "鉄道"]
print("\n== 残った 38 のうち、いまもある 31 と、あとで消えた 7")
for k in ("density", "km", "small_end_pop1980", "shinkansen_km"):
    print(" ", k, num(k, [r for r in r38 if "廃止" not in r["now"]], [r for r in r38 if "廃止" in r["now"]]))
hk = [r for r in out if r["hokkaido"]]
print("\n北海道", len(hk), "線", round(sum(r["km"] for r in hk), 1), "km、鉄道", sum(r["to"] == "鉄道" for r in hk))
print("客が 1,000 人に満たないのに残った線:", [(r["name"], r["density"], "新線" if r["new_line"] else "") for r in r38 if r["density"] < 1000])
print("客が 1,500 人以上なのにバスになった線:", [(r["name"], r["density"], r["km"]) for r in out if r["to"] == "バス" and r["density"] >= 1500])
