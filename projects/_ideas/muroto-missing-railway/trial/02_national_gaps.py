"""国土数値情報 鉄道 (N02-25) の終点の駅と、鉄道敷設法の別表を突き合わせる。

1. N02 の線路を端点でつなぎ、線が 1 本しか来ない端 (行き止まり) と、その最寄りの駅を出す。
2. 別表の予定線のうち未開業の区間の両端の駅名が、どちらも行き止まりの駅かを見る。
   区間の両端の駅名は下調べの一覧 (beppyo.wiki) から取り、条文は名古屋大学の法令データベースで読み合わせる。
"""
import json
import math
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
C = ROOT / "tmp/.cache/muroto-missing-railway"
N = ROOT / "tmp/.cache/lost-rail-cities/n02/N02-25_GML/UTF-8"
sec = json.load(open(N / "N02-25_RailroadSection.geojson"))["features"]
sta = json.load(open(N / "N02-25_Station.geojson"))["features"]


def km(a, b):
    k = math.cos(math.radians((a[1] + b[1]) / 2))
    return 111.2 * math.hypot((a[0] - b[0]) * k, a[1] - b[1])


deg = defaultdict(set)
for i, f in enumerate(sec):
    c = f["geometry"]["coordinates"]
    for p, q in ((c[0], c[1]), (c[-1], c[-2])):
        deg[(round(p[0], 5), round(p[1], 5))].add(i)
ends = [p for p, s in deg.items() if len(s) == 1]
st = []
for f in sta:
    c = f["geometry"]["coordinates"]
    m = c[len(c) // 2]
    st.append((m, f["properties"]["N02_005"], f["properties"]["N02_003"], f["properties"]["N02_004"]))
term = {}
for p in ends:
    d, s = min((km(p, s[0]), s) for s in st)
    if d < 0.6:
        term[(s[1], s[2], s[3])] = (round(s[0][0], 5), round(s[0][1], 5))
print("行き止まりの端", len(ends), "駅", len(term))
names = {k[0] for k in term}
t = (C / "law/beppyo.wiki").read_text()
t = re.sub(r"<ref[^>]*/>|<ref.*?</ref>|<!--.*?-->|\{\{.*?\}\}", "", t, flags=re.S)
t = re.sub(r"\[\[(?:[^|\]]*\|)?([^\]]*)\]\]", r"\1", t).replace("&nbsp;", " ")
parts = re.split(r"\n==== 第(.+?)号 ====\n", t)
allst = {s[1] for s in st}
for n, b in zip(parts[1::2], parts[2::2]):
    m = re.search(r"\* 未開業区間.*\n((?:\*\*.*\n)+)", b)
    if not m:
        continue
    for line in m.group(1).strip().split("\n"):
        toks = [x for x in names if len(x) > 1 and x in line]
        if len(toks) >= 2:
            print(n, line[2:80], "=>", toks)
json.dump({"|".join(k): v for k, v in term.items()}, open(C / "termini.json", "w"), ensure_ascii=False, indent=0)
S = lambda n, l: next(s[0] for s in st if s[1] == n and l in s[2])
for a, la, b, lb in [("甲浦", "阿佐", "奈半利", "阿佐"), ("九頭竜湖", "越美北", "北濃", "越美南"), ("左沢", "左沢", "荒砥", "フラワー"),
                     ("上総亀山", "久留里", "上総中野", "いすみ"), ("三厩", "津軽", "津軽中里", "津軽"), ("伊豆急下田", "伊豆", "修善寺", "駿豆"),
                     ("茂木", "真岡", "烏山", "烏山"), ("間藤", "わたらせ", "日光", "日光")]:
    try:
        print(a, b, "直線", round(km(S(a, la), S(b, lb)), 1), "km", a in names, b in names)
    except StopIteration:
        print("N02 に無い", a, b)
