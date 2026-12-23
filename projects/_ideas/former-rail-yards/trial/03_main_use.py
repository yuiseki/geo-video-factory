"""用途をいちばん広い物で分ける。02_use.py の結果に、空中写真 (地理院タイル seamlessphoto) の目視を足す。

再現の手順 (リポジトリの根で、02_use.py の後): python3 projects/_ideas/former-rail-yards/trial/03_main_use.py
OSM だけでは決まらない升 (「不明」と「そのほかの建物」) を、写真を見て 4 つに割り振る。
割合 EYE は (線路, 街, 工場と倉庫, 空き地と草木) の順。目で見た割合で、誤差は 1 割ほどを見込む。
街 = 住宅、店、事務所、病院、学校、役所、公園、競技場、道路、駐車場。
出る物: research/main_use.csv
"""
import csv
from pathlib import Path

R = Path(__file__).resolve().parents[1] / "research"
EYE = {
 "五稜郭": (.1,.8,0,.1), "青森": (.65,.3,0,.05), "秋田": (.45,.55,0,0), "郡山": (.2,.2,.1,.5), "長町": (0,.9,0,.1),
 "新潟": (.9,.05,.05,0), "長岡": (.8,.2,0,0), "直江津": (.7,.3,0,0), "高崎": (.15,.3,.1,.45), "いわき(内郷)": (0,.8,0,.2),
 "新小岩": (.5,.5,0,0), "大宮": (.1,.9,0,0), "田端": (.8,.2,0,0), "武蔵野": (0,.75,.1,.15), "新鶴見": (.1,.65,0,.25),
 "沼津": (.7,.3,0,0), "静岡": (.5,.5,0,0), "稲沢": (.1,.9,0,0), "米原": (.3,.5,0,.2), "富山": (.35,.2,.1,.35),
 "梅小路": (.4,.6,0,0), "吹田": (.25,.75,0,0), "姫路": (0,.9,0,.1), "竜華": (0,.9,0,.1), "岡山": (.35,.65,0,0),
 "東広島": (.5,.5,0,0), "門司": (.3,.7,0,0), "香椎": (0,.97,0,.03), "鳥栖": (.05,.85,.05,.05), "熊本": (.5,.4,0,.1),
 "岩見沢": (.05,.2,0,.75), "苫小牧": (.25,.1,.15,.5), "東室蘭": (.1,.8,0,.1), "塩浜": (.8,.2,0,0), "亀山": (.4,.3,0,.3),
 "東灘": (.3,.6,0,.1), "北上": (.05,.2,.7,.05), "酒田": (.6,.4,0,0), "新津": (.4,.2,0,.4), "新南陽": (.5,.4,0,.1),
 "幡生": (.1,.25,0,.65), "東折尾": (.35,.5,.05,.1),
}
KIND = ["線路", "街", "工場と倉庫", "空き地と草木"]
rows, tot, cnt = [], [0] * 5, {}
for r in csv.DictReader(open(R / "use_osm.csv")):
    if r["large"] != "1":
        continue
    v = {k: float(r[k]) for k in list(r)[4:]}
    u = v["不明"] + v["そのほかの建物"]
    e = EYE[r["name"]]
    assert abs(sum(e) - 1) < 1e-9
    s = [v["線路"] + u * e[0],
         sum(v[k] for k in ("住宅", "公園と競技場", "店と事務所", "学校、病院、役所", "道路と駐車場")) + u * e[1],
         v["工場と倉庫"] + u * e[2], v["空き地と草木"] + u * e[3], v["太陽光"]]
    a = sum(s)
    main = KIND[max(range(4), key=lambda i: s[i])]
    top2 = sorted(s, reverse=True)
    close = (top2[0] - top2[1]) / a < .1
    cnt.setdefault(main, []).append(r["name"] + ("*" if close else ""))
    tot = [x + y for x, y in zip(tot, s)]
    rows.append([r["name"], round(a, 1)] + [round(x / a * 100) for x in s] + [main, int(close)])
    print(rows[-1])
with open(R / "main_use.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["name", "area_ha", "rail_pct", "town_pct", "factory_pct", "vacant_pct", "solar_pct", "main_use", "close"])
    w.writerows(rows)
for k, n in cnt.items():
    print(k, len(n), " ".join(n))
print([(k, round(x), f"{x / sum(tot):.0%}") for k, x in zip(KIND + ["太陽光"], tot)], "線路の升だけ (下限) は use_osm.csv")
print("線路が 1 割未満:", [r[0] for r in rows if r[2] < 10], "線路が半分以上:", sum(r[2] >= 50 for r in rows))
