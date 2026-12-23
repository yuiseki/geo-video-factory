"""一覧から、組 A と組 B の分け、年数の分布、上位、残年数の割り算を出す。
再現 (リポジトリの根から、04_ledger.py のあと): python3 -I projects/_ideas/longest-unfinished-road/trial/05_counts.py
出力: projects/_ideas/longest-unfinished-road/research/ledger.csv と画面。
組 A = 新しい道に、まだ車が走れない区間が残る。組 B = 全区間を走れるが車線増や立体化が残る、または今ある道を広げる事業。
"""
import csv, re, statistics as st
from collections import defaultdict, Counter
from pathlib import Path
ROOT = Path(__file__).resolve().parents[4]; C = ROOT / "tmp/.cache/longest-unfinished-road"; YEAR = 2026
# 札の文を目で読んで直した物 (事業名の一部: 直す値)。理由は findings.md
FIX = {
 "大和御所道路": dict(start=1992), "米原バイパス": dict(grp="B", open_km=10.3), "新富バイパス": dict(grp="B"),
 "福井バイパス": dict(grp="B"), "岐大バイパス": dict(grp="B"), "富士由比バイパス": dict(grp="B"), "新大宮バイパス": dict(grp="B"),
 "大桑道路": dict(grp="B"), "直江津バイパス": dict(grp="B"), "豊田西バイパス": dict(grp="B"), "上新バイパス": dict(grp="B"), "水口道路": dict(grp="B"),
 "蒲郡バイパス": dict(grp="B"), "石浦バイパス": dict(start=2003), "豊田北バイパス": dict(start=2008),
 "都筑青葉地区": dict(grp="B"), "亀戸小松川立体": dict(grp="B"),
}
rows = {}
for r in csv.DictReader(open(C / "matched.csv")):
    k = r["title"]; r["budget_mil"] = int(r["budget_mil"])
    if k in rows: rows[k]["budget_mil"] += r["budget_mil"]; rows[k]["n"] += 1; continue
    r["n"] = 1; r["start"] = int(r["start"]) if r["start"] else None
    f = lambda x: float(x.replace(",", "")) if x else None
    r["km"], r["open_km"], r["cost"] = f(r["km"]), f(r["open_km"]), f(r["cost"]); r["grp"] = ""
    for n, v in FIX.items():
        if n in k: r.update(v)
    if not r["grp"]:
        if re.search("拡幅|架替|環境|防災|改良|周辺整備", r["name"]): r["grp"] = "B"
        elif r["km"] and r["open_km"] is not None: r["grp"] = "A" if r["open_km"] < r["km"] - .05 else "B"
        else: r["grp"] = "?"
    rows[k] = r
R = [r for r in rows.values() if r["start"]]
for r in R: r["nth"] = YEAR - r["start"] + 1
R.sort(key=lambda r: r["start"])
HQ = "北海道 東北 関東 北陸 中部 近畿 中国 四国 九州 沖縄".split()
for r in R:
    r["area"] = next((h for h in HQ if re.search(h + "(地方整備局|開発局|総合事務局)", r["title"])), "?")
def show(name, X):
    n = [r["nth"] for r in X]
    if n: print(f"{name}: {len(n)} 件 中央 {st.median(n)} 年目 51年目以上(50年超) {sum(x > 50 for x in n)} 31年目以上 {sum(x > 30 for x in n)} 最長 {max(n)}")
print("年度を読めた札", len(R), "まとめた事業", sum(r["n"] for r in R), "組", Counter(r["grp"] for r in R))
show("全部", R)
for g in "AB?": show("組 " + g, [r for r in R if r["grp"] == g])
for h in HQ + ["?"]: show(h, [r for r in R if r["area"] == h])
print("\n組 A の古い順")
for r in [r for r in R if r["grp"] in "A?"][:34]:
    p = float(r["progress"]) if r["progress"] else None
    rest = r["cost"] * (100 - p) / 100 if p and r["cost"] else None
    y = rest * 100 / r["budget_mil"] if rest and r["budget_mil"] else None
    print(r["nth"], r["start"], r["route"], r["name"], r["grp"], r["open_km"], "/", r["km"], "進捗", p, "総", r["cost"], "R8", r["budget_mil"] / 100, "億 残", rest and round(rest), "割り算", y and round(y, 1), r["card"])
with open(ROOT / "projects/_ideas/longest-unfinished-road/research/ledger.csv", "w", newline="") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow("事業化年度,何年目,組,国道,事業名,県,整備局,延長km,開通km,事業進捗率,事業費億円,令和8年度予算百万円,再評価の札".split(","))
    for r in R: w.writerow([r["start"], r["nth"], r["grp"], r["route"], r["name"], r["prefs"], r["area"], r["km"], r["open_km"], r["progress"], r["cost"], r["budget_mil"], r["card"]])
print("\nほかの物差し (組 A と B、札の文から)")
ERA = {"S": 1925, "H": 1988, "R": 2018}; Z = str.maketrans("０１２３４５６７８９ＳＨＲ元", "0123456789SHR1")
for key in ("都市計画決定", "用地(?:買収)?着手", "工事着手"):
    out = []
    for r in R:
        t = re.sub(r"\s", "", (C / "txt" / (r["card"] + ".txt")).read_text()).translate(Z).replace("昭和", "S").replace("平成", "H").replace("令和", "R")
        y = [ERA[a] + int(b) for a, b in re.findall(r"([SHR])(\d{1,2})年度?" + key, t)]
        if y: out.append((min(y), r["grp"], r["name"], r["card"]))
    print(key, len(out), "組 A", sorted(x for x in out if x[1] == "A")[:4], "組 B", sorted(x for x in out if x[1] == "B")[:3])
add = len(rows) and 168
n = sorted([r["nth"] for r in R for _ in range(r["n"])] + [1] * add)
print("結び付かない 168 件を全部 1 年目とみなした中央値", st.median(n))
