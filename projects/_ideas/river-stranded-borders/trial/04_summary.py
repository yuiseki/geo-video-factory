"""03 の結果を数える。summary.txt、stranded.csv、sample.json (標本の一覧) を書く。

再現の手順 (03 の後): python3 -I 04_summary.py <キャッシュ> <research のフォルダ>
分け方 (基準の組: 幅 50 m 以上、5 ha 以上 1,500 ha 未満、市区町村の面積の 15 % 未満、奥行 4 km 未満):
  合併   1920 年の境界では、その片の半分以上が、川向こうの本体ではなかった (後の合併で両岸の市になった)
  跡あり 合併でなく、いまの川から離れた縁の半分以上が、昔の川の跡から 50 m 以内
  跡少し 合併でなく、縁の 1 割以上 5 割未満
  跡なし 合併でなく、1 割未満
  未整備 地形分類が縁の半分に届いていない
"""
import collections
import csv
import json
import pathlib
import random
import sys

C, OUT = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
R = [json.loads(l) for l in open(C / "classified.jsonl", encoding="utf8")]


def kind(r, t=.5):
    if r["in1920"] < .5:
        return "合併"
    if r["cov"] < .5:
        return "未整備"
    return "跡あり" if r["trace"] >= t else "跡少し" if r["trace"] >= .1 else "跡なし"


for r in R:
    r["kind"], r["ken"] = kind(r), r["prefb"] >= .5
K = ["合併", "跡あり", "跡少し", "跡なし", "未整備"]
o = open(OUT / "summary.txt", "w", encoding="utf8")
P = lambda *a: print(*a, file=o)
P("1. 幅と面積の下限を変えたときの数 (全部の片 / 合併を除く / 跡あり)")
for w in (30, 50, 100):
    for a in (1, 5, 10, 50):
        s = [r for r in R if r["width"] >= w and r["ha"] >= a]
        P(f"  幅 {w} m 以上、{a} ha 以上: {len(s)} / {sum(r['kind'] != '合併' for r in s)} / {sum(r['kind'] == '跡あり' for r in s)}")
B = [r for r in R if r["width"] >= 50 and r["ha"] >= 5]
P("\n2. 基準の組の内訳:", len(B))
for k in K:
    s = [r for r in B if r["kind"] == k]
    P(f"  {k}: {len(s)} か所、県境 {sum(r['ken'] for r in s)}、市町村境 {sum(not r['ken'] for r in s)}、{sum(r['ha'] for r in s):.0f} ha、人口の概数 {sum(r['pop'] for r in s)}、人口 10 人以上 {sum(r['pop'] >= 10 for r in s)}")
P("  跡ありの判定を 0.3 / 0.5 / 0.7 に変えたとき:", [sum(kind(r, t) == "跡あり" for r in B) for t in (.3, .5, .7)])
P("  面積の割合の上限を 5 / 10 / 15 % に変えたとき (跡あり):", [sum(r["kind"] == "跡あり" and r["ha"] / r["unit_ha"] < s for r in B) for s in (.05, .1, .15)])
A = [r for r in B if r["kind"] == "跡あり"]
N = [r for r in B if r["kind"] != "合併"]
for t, s in (("跡あり", A), ("合併を除く全部", N)):
    P(f"\n3. 川ごとの数 ({t})", collections.Counter(r["river"] for r in s).most_common(15))
    P(f"   都道府県ごとの数 ({t})", collections.Counter(r["pref"] for r in s).most_common(12))
row = lambda r: f"  {r['pref']}{r['name']} {r['river']} {r['ha']:.0f} ha 幅 {r['width']:.0f} m 跡 {r['trace']} 県境 {r['prefb']} 人口 {r['pop']} (町丁の合計 {r['pop_cho']}) {'、'.join(c[1] for c in r['cho'][:3])} {r['lat']},{r['lon']} {r['kind']}"
P("\n4. 広い順 (跡あり)"); [P(row(r)) for r in A[:25]]
P("\n5. 人口の多い順 (跡あり)"); [P(row(r)) for r in sorted(A, key=lambda r: -r["pop"])[:25]]
P("\n6. 人口の多い順 (合併を除く全部)"); [P(row(r)) for r in sorted(N, key=lambda r: -r["pop"])[:15]]
P("\n7. 県境の物 (合併を除く全部)"); [P(row(r)) for r in N if r["ken"]]
with open(OUT / "stranded.csv", "w", newline="", encoding="utf8") as f:
    w = csv.writer(f, lineterminator="\n")
    w.writerow("pref name river ha width depth trace in1920 name1920 prefb pop pop_cho lat lon kind".split())
    for r in B:
        w.writerow([r[k] for k in "pref name river ha width depth trace in1920 name1920 prefb pop pop_cho lat lon kind".split()])
random.seed(20261223)
json.dump([dict(r, wkt=None) for r in random.sample(A, min(30, len(A))) + random.sample([r for r in N if r["kind"] != "跡あり"], 15)],
          open(C / "sample.json", "w"), ensure_ascii=False)
