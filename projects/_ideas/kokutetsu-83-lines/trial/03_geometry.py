"""83 線の線の形を作る。結果は tmp/.cache/kokutetsu-83-lines/lines.geojson
再現: 01、02 のあとに python3 projects/_ideas/kokutetsu-83-lines/trial/03_geometry.py
いまも線路がある 31 線: 国土数値情報 鉄道 (N02-25、商用可) の線を、区間の両端の駅の間だけたどる。
消えた 52 線: 廃止された時の駅の位置を、起点から終点までいちばん短くなる順でつないだ折れ線。線路の形そのものではない。
"""
import csv, heapq, json, math
from collections import defaultdict
from pathlib import Path

H = Path(__file__).resolve().parents[1]
R = H.parents[2]
C = R / "tmp/.cache/kokutetsu-83-lines"
N = R / "tmp/.cache/lost-rail-cities/n02/N02-25_GML/UTF-8"
rows = list(csv.DictReader(open(H / "research/lines.csv")))
ST = json.load(open(C / "stations.json"))
# 記事の駅一覧に混じる、その線の駅ではないもの
OUT = {"白糠線": "足寄駅", "日中線": "会津村松駅 米沢駅", "清水港線": "天竜二俣駅", "高砂線": "高砂駅_(兵庫県) 高砂港駅 尾上の松駅 浜の宮駅 別府駅_(兵庫県)",
       "妻線": "宮崎駅 南宮崎駅 蓮ケ池駅 宮崎神宮駅 日向住吉駅", "万字線": "岩見沢駅", "三木線": "恵比須駅", "香月線": "筑豊香月駅 筑豊中間駅", "添田線": "田川伊田駅 上伊田駅", "宮田線": "新菅牟田駅 菅牟田駅", "小松島線": "小松島港仮乗降場", "勝田線": "上盛岡駅", "室木線": "博多駅 鞍手駅",
       "美幸線": "北見枝幸駅", "大社線": "出雲神西駅", "志布志線": "都城駅", "佐賀線": "矢加部駅 西鉄柳川駅 西鉄福岡（天神）駅",
       "羽幌線": "小樽駅 札幌駅 旭川駅 岩見沢駅 美唄駅 砂川駅 滝川駅 深川駅 石狩沼田駅 豊富駅", "湧網線": "湧別駅 遠軽駅", "池北線": "",
       "高千穂線": "高森駅", "富内線": "苫小牧駅 沼ノ端駅 北松田駅 静川駅 上厚真駅 入鹿別駅", "胆振線": "脇方駅", "宮原線": "豊後森駅", "漆生線": "稲築駅", "岩内線": "湯別駅 中の川駅 黒松内駅 目名駅 熱郛駅", "標津線": "根室駅"}


def km(a, b):
    return 111.2 * math.hypot((a[0] - b[0]) * math.cos(math.radians((a[1] + b[1]) / 2)), a[1] - b[1])


def find(line, name):
    c = [(x, p) for x, p in ST[line] if p and x.split("駅")[0] == name and x.replace(" ", "_") not in OUT.get(line, "").split()]
    return c[0] if c else None


def path(pts):
    """最初と最後を動かさず、近い駅から順につないだあと、2 本ずつ入れ替えて短くする"""
    a, z, mid = pts[0], pts[-1], pts[1:-1]
    seq = [a]
    while mid:
        i = min(range(len(mid)), key=lambda i: km(seq[-1], mid[i]))
        seq.append(mid.pop(i))
    seq.append(z)
    better = True
    while better:
        better = False
        for i in range(1, len(seq) - 2):
            for j in range(i + 1, len(seq) - 1):
                if km(seq[i - 1], seq[j]) + km(seq[i], seq[j + 1]) + 1e-9 < km(seq[i - 1], seq[i]) + km(seq[j], seq[j + 1]):
                    seq[i:j + 1] = seq[i:j + 1][::-1]
                    better = True
    return seq


OP = {"久慈線": "三陸", "宮古線": "三陸", "盛線": "三陸", "樽見線": "樽見", "北条線": "北条鉄", "矢島線": "由利", "明知線": "明知", "甘木線": "甘木", "高森線": "南阿蘇",
      "丸森線": "阿武隈", "角館線": "秋田内陸", "信楽線": "信楽", "若桜線": "若桜", "木原線": "いすみ", "阿仁合線": "秋田内陸", "越美南線": "長良川", "二俣線": "天竜浜名湖",
      "伊勢線": "伊勢鉄道", "会津線": "会津鉄", "真岡線": "真岡", "足尾線": "わたらせ", "岩日線": "錦川", "松浦線": "松浦鉄", "長井線": "山形鉄", "岡多線": "愛知環状",
      "宮津線": "WILLER", "中村線": "土佐くろ", "伊田線": "平成筑豊", "糸田線": "平成筑豊", "田川線": "平成筑豊", "湯前線": "くま川"}
sec = json.load(open(N / "N02-25_RailroadSection.geojson"))["features"]


def trace(op, a, b):
    g = defaultdict(list)
    r = lambda p: (round(p[0], 5), round(p[1], 5))
    for f in sec:
        if op in f["properties"]["N02_004"]:
            c = [r(p) for p in f["geometry"]["coordinates"]]
            for p, q in zip(c, c[1:]):
                g[p].append((q, km(p, q)))
                g[q].append((p, km(p, q)))
    s, t = (min(g, key=lambda p: km(p, x)) for x in (a, b))
    d, prev, h = {s: 0}, {}, [(0, s)]
    while h:
        k, p = heapq.heappop(h)
        if p == t:
            break
        if k > d[p]:
            continue
        for q, w in g[p]:
            if k + w < d.get(q, 1e9):
                d[q] = k + w
                prev[q] = p
                heapq.heappush(h, (k + w, q))
    out = [t]
    while out[-1] != s:
        out.append(prev[out[-1]])
    return out[::-1]


ALIAS = {"留萠": "留萌", "美濃神海": "神海", "羽後矢島": "矢島", "明知": "明智", "会津高原": "会津高原尾瀬口", "野村": "西脇市", "神岡": "奥飛驒温泉口"}
feats = []
for r in rows:
    n = r["name"]
    geoms = []
    drop = {x.replace("_", " ") for x in OUT.get(n, "").split()}
    parts = [p for p in r["section"].split("、") if "足尾本山" not in p]
    for k, s in enumerate(parts):
        a, b = (ALIAS.get(x.strip(), x.strip()) for x in s.split(" - "))
        A = find(n, a)
        B = [(x, p) for x, p in ST[n] if p and x.split("駅")[0] == b and x not in drop][0:1]
        if not A or not B:
            print("駅が無い", n, a, bool(A), b, bool(B))
            continue
        B = B[0]
        if n in OP:
            geoms.append(trace(OP[n], A[1], B[1]))
            continue
        pts = [(x, p) for x, p in ST[n] if p and x not in drop and x not in (A[0], B[0])]
        if len(parts) > 1:  # 枝のある線は、駅を枝ごとに分ける
            br = {"標津線": "協和駅 春別駅 平糸駅 別海駅 奥行臼駅 厚床駅", "名寄本線": "四号線駅 湧別駅", "幌内線": "幌内住吉駅 幌内駅"}[n].split()
            pts = [(x, p) for x, p in pts if (x in br) == (k == 1)]
        geoms.append(path([A[1]] + [p for _, p in pts] + [B[1]]))
    L = sum(km(p, q) for g in geoms for p, q in zip(g, g[1:]))
    q = L / float(r["km"])
    if not (0.80 if n not in OP else 0.93) < q < 1.03:
        print("長さが合わない", n, round(L, 1), r["km"], round(q, 2))
    feats.append(dict(type="Feature", properties=dict(r, drawn_km=round(L, 1), source="N02-25" if n in OP else "駅の位置をつないだ折れ線"),
                      geometry=dict(type="MultiLineString", coordinates=geoms)))
json.dump(dict(type="FeatureCollection", features=feats), open(C / "lines.geojson", "w"), ensure_ascii=False)
print(len(feats), "線")
