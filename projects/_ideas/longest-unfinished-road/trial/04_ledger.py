"""令和 8 年度の箇所表の事業に、いちばん新しい再評価の結果 (事業化の年度など) を結び付ける。
再現の手順 (リポジトリの根から、03_parse.py のあと): python3 -I projects/_ideas/longest-unfinished-road/trial/04_ledger.py
出力: tmp/.cache/longest-unfinished-road/matched.csv と、画面に、結び付かなかった事業の一覧。
結び付け: 国道の番号が同じで、事業名 (バイパス、道路、拡幅などの前の語) が互いに含まれる物。
"""
import csv, re, unicodedata
from pathlib import Path
C = Path(__file__).resolve().parents[4] / "tmp/.cache/longest-unfinished-road"
N = lambda s: unicodedata.normalize("NFKC", s).replace(" ", "").replace("ヶ", "ケ").replace("~", "").replace("・", "")
SUF = r"(バイパス|道路|拡幅|改良|立体|防災|整備|改築)$"
def core(s): 
    s = re.sub(r"\(.*?\)", "", N(s)); s = re.sub(r"^.*(整備局|開発局|事務局|会社)", "", s); s = re.sub(r"(高速自動車国道|一般国道|国道)\d*号?", "", s)
    return re.sub(SUF, "", s)
cards = [r for r in csv.DictReader(open(C / "cards.csv")) if re.search("整備局|開発局|事務局", r["title"])]
order = {"r8": 0, "r7": 1, "r6": 2, "r5": 3, "r4": 4, "r3": 5, "r2": 6, "r1": 7, "30": 8}
cards.sort(key=lambda r: order[r["id"].split("_")[0]])
B = {}
for b in csv.DictReader(open(C / "budget.csv")):
    k = (b["route"], N(b["name"])); e = B.setdefault(k, dict(b, prefs=[], budget=0, places=[]))
    e["prefs"].append(b["pref"]); e["budget"] += int(b["budget_mil"]); e["places"].append(b["place"])
out = []; miss = []
for (route, nm), b in B.items():
    c0 = core(nm); par = "".join(re.findall(r"\((.*?)\)", nm)); best = None
    for c in cards:
        t = N(c["title"]); num = re.findall(r"国道(\d+)号", t)
        if route and num and route[2:-1] not in num: continue
        if route and not num: continue
        c1 = core(c["title"])
        full = nm in t or re.sub(r"\(.*?\)", "", nm) in t
        if full or (len(c0) >= 2 and (c0 == c1 or (len(c0) >= 3 and c0 in t))):
            tail = re.sub(r"^.*号", "", re.sub(r"\(.*?\)", "", t))
            s = (tail == re.sub(r"\(.*?\)", "", nm), sum(x in t for x in re.findall(r"[一-龥ァ-ヶ]{2,}", par)), full, -order[c["id"].split("_")[0]])
            if best is None or s > best[0]: best = (s, c)
    if "大和高田" in nm: best = (0, next(c for c in cards if "大和高田" in c["title"]))  # 再評価は 24 号、箇所表は 165 号の名で載る
    row = [route, b["name"], "・".join(dict.fromkeys(b["prefs"])), b["places"][0], b["budget"]]
    if best: c = best[1]; out.append(row + [c["id"], c["title"], c["start"], c["km"], c["open_km"], c["cost"], c["progress"]])
    else: miss.append(row)
with open(C / "matched.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow("route,name,prefs,place,budget_mil,card,title,start,km,open_km,cost,progress".split(",")); w.writerows(out)
with open(C / "unmatched.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow("route,name,prefs,place,budget_mil".split(",")); w.writerows(miss)
print("事業", len(B), "結び付き", len(out), "なし", len(miss))
