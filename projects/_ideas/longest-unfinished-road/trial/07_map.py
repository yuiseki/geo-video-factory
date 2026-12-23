"""全国の地図 (何年目かで色分け) と、上位の棒を描く。使い方 (リポジトリの根から): python3 projects/_ideas/longest-unfinished-road/trial/07_map.py
位置は箇所表の市町村名から取った市町村の中心で、道の位置ではない。
出典: 国土交通省 再評価結果と令和8年度の箇所表を加工。県と市町村の形は国土数値情報 (行政区域)。"""
import csv, json, re, unicodedata
from pathlib import Path
import duckdb, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import LineCollection
plt.rcParams["font.family"] = "Noto Sans CJK JP"
R = Path(__file__).resolve().parents[4]; H = Path(__file__).resolve().parents[1]; C = R / "tmp/.cache"
MUNI = R.parents[1] / "hf_data/__published/jp-admin-2026-09/data/municipalities.parquet"
place = {(r["card"]): (r["prefs"], unicodedata.normalize("NFKC", r["place"])) for r in csv.DictReader(open(C / "longest-unfinished-road/matched.csv"))}
con = duckdb.connect(); con.execute("SET memory_limit='3GB'; INSTALL spatial; LOAD spatial")
M = {}
for pref, city, ward, name, lon, lat in con.sql(f"SELECT pref, city, ward, name, rep_lon, rep_lat FROM '{MUNI}'").fetchall():
    for n in {name, city, (city or "") + (ward or ""), ward}:
        if n: M.setdefault((pref, n), []).append((lon, lat))
def find(prefs, text):
    out = []
    for part in re.split("[~〜～]", text)[:2]:
        for p in prefs.split("・"):
            hit = [n for (q, n) in M if q == p and part.strip().startswith(n)]
            if hit: v = M[(p, max(hit, key=len))]; out.append((sum(a for a, _ in v) / len(v), sum(b for _, b in v) / len(v))); break
    return (sum(a for a, _ in out) / len(out), sum(b for _, b in out) / len(out)) if out else None
L = list(csv.DictReader(open(H / "research/ledger.csv"))); P = []; miss = []
for r in L:
    xy = find(*place[r["再評価の札"]]) if r["再評価の札"] in place else None
    (P.append((xy, int(r["何年目"]), r)) if xy else miss.append(r["事業名"]))
print("点", len(P), "場所が決まらない", len(miss), miss[:20])
S = []
for f in json.load(open(C / "vanished-ski-resorts/pref.geojson"))["features"]:
    g = f["geometry"]; G = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
    S += [[(x, y) for x, y, *_ in q[0][::12]] for q in G if len(q[0]) > 150]
fig = plt.figure(figsize=(19.2, 10.8), dpi=100, facecolor="#10131a")
def style(a, x0, x1, y0, y1):
    a.set_facecolor("#10131a"); a.add_collection(LineCollection(S, colors="#5a6478", linewidths=.7)); a.set_xlim(x0, x1); a.set_ylim(y0, y1); a.set_aspect(1.22); a.set_xticks([]); a.set_yticks([])
    for lo, hi, c, s in ((0, 30, "#3f7fd0", 16), (31, 50, "#f2c14e", 34), (51, 99, "#ff5a4f", 90)):
        q = [p for p in P if lo <= p[1] <= hi]; a.scatter([p[0][0] for p in q], [p[0][1] for p in q], s=s, c=c, edgecolors="#10131a", linewidths=.5, zorder=5 + lo)
a = fig.add_axes([.01, .02, .52, .87]); style(a, 128.8, 146.2, 30.6, 45.8)
b = a.inset_axes([.70, .04, .28, .24]); style(b, 126.4, 128.5, 25.9, 27.1)
for p in P:
    n = p[2]["事業名"]
    if p[2]["組"] == "A" and "西広島" in n: a.annotate("西広島バイパス\n62年目", p[0], xytext=(129.6, 37.2), color="white", fontsize=22, weight="bold", arrowprops=dict(color="white", arrowstyle="-"), zorder=99)
for i, (c, s) in enumerate((("#ff5a4f", "51年目以上"), ("#f2c14e", "31〜50年目"), ("#3f7fd0", "30年目まで"))):
    fig.text(.035, .84 - i * .05, "●", color=c, fontsize=24); fig.text(.06, .842 - i * .05, s, color="white", fontsize=21)
fig.text(.02, .935, "国が造っている国道は、始まって何年目?", color="white", fontsize=36, weight="bold")
A = [r for r in L if r["組"] == "A"][:13]; h = fig.add_axes([.70, .07, .28, .80]); h.set_facecolor("#10131a")
h.barh(range(len(A)), [int(r["何年目"]) for r in A], color=["#ff5a4f"] + ["#8d4a4a"] * (len(A) - 1)); h.invert_yaxis(); h.set_xticks([])
h.set_yticks(range(len(A)), [f"{r['事業名'].split('(')[0]}  {r['国道'][2:]}" for r in A], color="white", fontsize=18)
for i, r in enumerate(A): h.text(int(r["何年目"]) - 1, i, f"{r['何年目']}年目", va="center", ha="right", color="white", fontsize=18, weight="bold")
for s in h.spines.values(): s.set_visible(False)
fig.text(.70, .885, "走れない区間が残る道の長い順 (2026年度)", color="white", fontsize=21, ha="left")
fig.text(.02, .012, "国土交通省の再評価結果と令和8年度の箇所表を加工。点は市町村の中心で、道の位置ではない。県の形: 国土数値情報", color="#aaa", fontsize=14)
fig.savefig(H / "trial/out/map.png", facecolor=fig.get_facecolor())
