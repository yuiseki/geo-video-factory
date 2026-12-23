"""計画の線に仮の駅を置き、駅の間の長さと、駅の近くに住む人を数える。

手順は 01_now_times.py の冒頭。環境変数 GEO_DATA に estat-census-mesh-250m-2020 のある親フォルダを入れる。
決まりは research/findings.md の「計算の決まり」。答えは stations.csv、sections.csv、population.csv。
"""
import csv, os
from pathlib import Path
import geopandas as gpd, networkx as nx, numpy as np, pandas as pd
from pyproj import Geod, Transformer
from scipy.spatial import cKDTree

HERE = Path(__file__).resolve().parent
N02 = HERE.parents[3] / "tmp/.cache/lost-rail-cities/n02/N02-25_GML/UTF-8"
G = Geod(ellps="GRS80")
km = lambda a, b: G.inv(a[0], a[1], b[0], b[1])[2] / 1000
STEP = 30
GAP = 15  # となりの駅から線路で 15 km 以上あける (はじめの計算で、7 km しか離れない駅が並んだので足した)

# 線、段階 (2 整備計画まで、3 基本計画)、公表の長さ km、[(駅、駅、沿わせる在来線)]
CONV = lambda s: s.split()
LINES = [
    ("北海道 (札幌まで)", 2, 211, "fixed", ["新函館北斗", "新八雲", "長万部", "倶知安", "新小樽", "札幌"]),
    ("北陸 (新大阪まで)", 2, 128, "fixed", ["敦賀", "東小浜", "京都", "松井山手", "新大阪"]),
    ("九州 長崎ルート", 2, 51, "fixed", ["新鳥栖", "佐賀", "武雄温泉"]),
    ("中央 (名古屋まで)", 2, 286, "fixed", ["品川", "神奈川県駅", "山梨県駅", "長野県駅", "岐阜県駅", "名古屋"]),
    ("中央 (新大阪まで)", 2, 152, "fixed", ["名古屋", "亀山", "奈良", "新大阪"]),
    ("北海道 (旭川まで)", 3, 130, "conv", [("札幌", "旭川", "函館線")]),
    ("北海道南回り", 3, 180, "conv", [("長万部", "東室蘭", "室蘭線"), ("東室蘭", "札幌", "室蘭線 千歳線 函館線")]),
    ("羽越", 3, 560, "conv", [("上越妙高", "長岡", "信越線"), ("新潟", "秋田", "信越線 白新線 羽越線"), ("秋田", "新青森", "奥羽線")]),
    ("奥羽", 3, 270, "conv", [("福島", "山形", "奥羽線"), ("山形", "秋田", "奥羽線")]),
    ("北陸・中京", 3, 50, "conv", [("敦賀", "米原", "北陸線")]),
    ("山陰", 3, 550, "conv", [("新大阪", "鳥取", "東海道線 福知山線 山陰線"), ("鳥取", "松江", "山陰線"), ("松江", "新下関", "山陰線 山陽線")]),
    ("中国横断", 3, 150, "conv", [("岡山", "米子", "山陽線 伯備線 山陰線")]),
    ("四国", 3, 480, "conv", [("新大阪", "洲本", None), ("洲本", "徳島", None), ("徳島", "高松", "高徳線"), ("高松", "宇多津", "予讃線"),
                              ("宇多津", "松山", "予讃線"), ("松山", "八幡浜", "予讃線 内子線"), ("八幡浜", "大分", None)]),
    ("四国横断", 3, 150, "conv", [("岡山", "宇多津", "山陽線 宇野線 本四備讃線 予讃線"), ("宇多津", "高知", "予讃線 土讃線")]),
    ("東九州", 3, 390, "conv", [("小倉", "大分", "日豊線"), ("大分", "宮崎", "日豊線"), ("宮崎", "鹿児島中央", "日豊線 鹿児島線")]),
    ("九州横断", 3, 120, "conv", [("大分", "熊本", "豊肥線")]),
]
# 駅がまだ無い所の仮の点 (地理院地図で読んだ目安)。N02 に駅名があればそちらを使う
MANUAL = {"新八雲": (140.218, 42.246), "新小樽": (140.990, 43.165), "神奈川県駅": (139.344, 35.594), "山梨県駅": (138.561, 35.604),
          "長野県駅": (137.858, 35.533), "岐阜県駅": (137.442, 35.478), "洲本": (134.895, 34.343)}
HINT = {"高松": "予讃線"}  # 石川県にも同じ名の駅がある
MINIMAL = set("札幌 東室蘭 新潟 秋田 新青森 旭川 山形 福島 甲府 名古屋 奈良 鳥取 松江 新下関 徳島 高松 松山 大分 高知 宮崎 鹿児島中央 熊本 敦賀 岡山 新大阪 長万部".split())

rail = gpd.read_file(N02 / "N02-25_RailroadSection.geojson")
sta = gpd.read_file(N02 / "N02-25_Station.geojson")
sta["lon"], sta["lat"] = zip(*[(p.x, p.y) for p in (g.interpolate(.5, normalized=True) for g in sta.geometry)])
bul = sta[sta.N02_002 == "1"].groupby("N02_005")[["lon", "lat"]].mean()
jr = sta[(sta.N02_002 != "1") & sta.N02_004.str.contains("旅客鉄道")]


def where(n, near=None):
    if n in MANUAL:
        return MANUAL[n]
    if n in bul.index:
        return tuple(bul.loc[n])
    c = jr[(jr.N02_005 == n) & (jr.N02_003 == HINT[n] if n in HINT else True)]
    assert len(c), n
    assert max(km((c.lon.iloc[0], c.lat.iloc[0]), (x, y)) for x, y in zip(c.lon, c.lat)) < 5, ("同じ名の駅が遠くにある", n)
    return c.lon.mean(), c.lat.mean()


mesh = pd.read_parquet(Path(os.environ["GEO_DATA"]) / "estat-census-mesh-250m-2020/data/parquet/T001142.parquet")
pc = [c for c in mesh.columns if c.endswith("001")][0]
k = mesh.KEY_CODE.astype(str)
# 県の境のメッシュは県ごとに分かれて 2 行ある (867 個)。足せば合う
d = lambda i: k.str[i].astype(int)
lat = (k.str[:2].astype(int) + d(4) / 8 + d(6) / 80) / 1.5
lon = 100 + k.str[2:4].astype(int) + d(5) / 8 + d(7) / 80
for pos, s in ((8, 1 / 2), (9, 1 / 4)):
    q = d(pos) - 1
    lat += (q // 2) * s / 120
    lon += (q % 2) * s / 80
mx, my = (lon + 1 / 640).to_numpy(), (lat + 1 / 960).to_numpy()
mp = pd.to_numeric(mesh[pc], errors="coerce").fillna(0).to_numpy()
geoc = Transformer.from_crs(4979, 4978, always_xy=True)
xyz = lambda lo, la: np.column_stack(geoc.transform(np.asarray(lo, float), np.asarray(la, float), np.zeros(len(lo)))) / 1000
TREE = cKDTree(xyz(mx, my))


def pop(points, r):
    """どれかの点から直線 r km 以内に住む人。30 km なら地球の丸みによる差は 1 m に満たない"""
    hit = TREE.query_ball_point(xyz(*zip(*points)), r)
    return int(mp[np.unique(np.concatenate([np.array(h, int) for h in hit]))].sum()) if len(points) else 0


def corridor(a, b, names):
    """在来線の線路に沿った長さの順に、駅の名、場所、起点からの km を返す"""
    g = nx.Graph()
    use = rail[(rail.N02_002 != "1") & rail.N02_003.isin(names) & rail.N02_004.str.contains("旅客鉄道")]
    for ls in use.geometry:
        c = [(round(x, 5), round(y, 5)) for x, y in ls.coords]
        for p, q in zip(c, c[1:]):
            if p != q:
                g.add_edge(p, q, w=km(p, q))
    # 線の端どうしの小さな切れ目 (300 m まで) をつなぐ
    nodes = np.array(g.nodes)
    comp = {n: i for i, c in enumerate(nx.connected_components(g)) for n in c}
    t = cKDTree(nodes * [0.82, 1])
    for i, j in t.query_pairs(0.003):
        p, q = tuple(nodes[i]), tuple(nodes[j])
        if comp[p] != comp[q]:
            g.add_edge(p, q, w=km(p, q))
    snap = lambda p: tuple(nodes[t.query([p[0] * 0.82, p[1]])[1]])
    A, B = snap(where(a)), snap(where(b))
    path = nx.shortest_path(g, A, B, weight="w")
    cum = np.concatenate([[0], np.cumsum([g[p][q]["w"] for p, q in zip(path, path[1:])])])
    pt = cKDTree(np.array(path) * [0.82, 1])
    out = {}
    for r in jr[jr.N02_003.isin(names)].itertuples():
        dd, i = pt.query([r.lon * 0.82, r.lat])
        if dd < 0.004:
            out[r.N02_005] = (r.lon, r.lat, cum[i])
    return out, cum[-1]


stations, sections = [], []
for name, stage, length, kind, body in LINES:
    if kind == "fixed":
        chain = [[(n, where(n), "公表の駅" if n not in ("亀山", "奈良") else "仮の駅") for n in body]]
    else:
        chain, total = [], sum(km(where(a), where(b)) for a, b, _ in body)
        for a, b, names in body:
            part = [(a, where(a), "最小の駅" if a in MINIMAL else "仮の駅")]
            if names:
                share = length * km(where(a), where(b)) / total
                n = max(round(share / STEP), 1)
                cand, conv_len = corridor(a, b, names.split())
                last = 0.0
                for i in range(1, n):
                    t = conv_len * i / n
                    ok = [(pop([(x, y)], 5), s, x, y, c) for s, (x, y, c) in cand.items() if abs(c - t) <= 10 and c >= last + GAP and c <= conv_len - GAP]
                    if not ok:
                        print("駅が無い", name, a, b, round(t))
                        continue
                    p, s, x, y, last = max(ok)
                    part.append((s, (x, y), "仮の駅"))
                print(f"{name} {a}-{b} 公表の割り当て {share:.0f} km、在来線 {conv_len:.0f} km:", " ".join(q[0] for q in part[1:]))
            part.append((b, where(b), "最小の駅" if b in MINIMAL else "仮の駅"))
            chain.append(part)
    raw = sum(km(p[1], q[1]) for c in chain for p, q in zip(c, c[1:]))
    print(f"  {name}: 駅を結ぶ長さ {raw:.0f} km、公表 {length} km、比 {length / raw:.2f}")
    for c in chain:
        for s, p, how in c:
            stations.append((name, stage, s, round(p[0], 5), round(p[1], 5), how))
        for p, q in zip(c, c[1:]):
            sections.append((name, stage, p[0], q[0], round(km(p[1], q[1]) * length / raw, 1)))
S = pd.DataFrame(stations, columns="line stage station lon lat how".split()).drop_duplicates(["line", "station"])
S.to_csv(HERE / "stations.csv", index=False)
pd.DataFrame(sections, columns="line stage a b km".split()).to_csv(HERE / "sections.csv", index=False)

now = [tuple(v) for v in bul.to_numpy()]
mini = [where(n) for n in "米沢 高畠 赤湯 かみのやま温泉 山形 天童 さくらんぼ東根 村山 大石田 新庄 雫石 田沢湖 角館 大曲 秋田".split()]
pt = lambda q: [(a, b) for a, b in zip(q.lon, q.lat)]
s2 = pt(S[S.stage == 2])
s3m, s3 = pt(S[(S.stage == 3) & (S.how == "最小の駅")]), pt(S[S.stage == 3])
cases = {"いま (103駅)": now, "いま+山形と秋田の区間の駅": now + mini, "整備計画まで": now + s2,
         "全部、最小の駅": now + s2 + s3m, "全部、仮の駅": now + s2 + s3}
tot = mp.sum()
rows = []
for n, c in cases.items():
    a, b = pop(c, 10), pop(c, 30)
    rows.append((n, len({(round(x, 3), round(y, 3)) for x, y in c}), a, round(a / tot * 100, 1), b, round(b / tot * 100, 1)))
P = pd.DataFrame(rows, columns=["case", "points", "pop10", "pct10", "pop30", "pct30"])
P.to_csv(HERE / "population.csv", index=False)
print("全国", int(tot)); print(P.to_string())
print("増えた分の内訳 (仮の駅、30 km、その線だけを整備計画までに足した時)")
base = pop(now + s2, 30), pop(now + s2, 10)
for n, q in S[S.stage == 3].groupby("line"):
    print(n, pop(now + s2 + pt(q), 30) - base[0], pop(now + s2 + pt(q), 10) - base[1])
