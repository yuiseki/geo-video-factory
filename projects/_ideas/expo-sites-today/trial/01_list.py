"""博覧会の一覧を作り、年ごとの数、いまの使い道、会場になる前の土地を数える。決まりは 00_rules.txt。

再現の手順 (リポジトリの根で):
1. 乃村工藝社「博覧会資料COLLECTION」(https://www.nomurakougei.co.jp/expo/) の 1970〜2005 年の一覧と詳細を読み、
   番号、名前、始まりの日、日数、県、会場、主催、入場者を tmp/.cache/expo-sites-today/nd.json に置く (事実の数字だけ)。
2. いまの使い道は use.txt、会場の中心と広さは sites.csv に手で書いた (空中写真と OSM と各資料で確かめた)。
3. systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- python3 -I <このファイル>
出る物: research/expos.csv、標準出力に集計
"""
import csv, json, re
from collections import Counter
from pathlib import Path
T = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[4]
ND = {str(x["code"]): x for x in json.loads((ROOT / "tmp/.cache/expo-sites-today/nd.json").read_text())}
SITE = {r["code"]: r for r in csv.DictReader(open(T / "sites.csv"))}
# 公的な資料で直した入場者 (人) と、日付の誤りを直した日数
VIS = {"398": (1657002, "福島県の資料 (県政150周年)"), "362": (3510000, "二次 (ウィキペディア)")}
DAYS = {"485": None}
INTL = {"600", "578", "459", "166", "406"}
SAME = {"509": "577", "1788": "487", "341": "503", "381": "440"}  # 同じ会場を 2 回使った物

def load():
    out = []
    for line in (T / "use.txt").read_text().splitlines():
        if not line or line[0] == "#":
            continue
        c, use, now, mix, st, before, goal, gsrc, src = line.split("|")
        x, s = ND[c], SITE[c]
        v, vsrc = VIS.get(c, (int(re.sub(r"\D", "", x["vis"])), "乃村工藝社の一覧"))
        days = DAYS.get(c, x["days"])
        out.append(dict(code=c, name=s["short"], kind="国際" if c in INTL else "地方", pref=x["pref"], venue=x["venue"], year=int(x["start"][:4]),
                        start=x["start"], days=days, ha=s["ha"], visitors=v, visitors_src=vsrc, goal_man=goal, goal_src=gsrc,
                        now_class=use, now=now, mixed=mix, strength=st, before=before, now_src=src, same_site_as=SAME.get(c, ""), lat=s["lat"], lon=s["lon"]))
    return sorted(out, key=lambda r: (r["year"], r["start"]))

if __name__ == "__main__":
    R = load()
    with open(T.parent / "research/expos.csv", "w", newline="") as f:
        w = csv.DictWriter(f, R[0]); w.writeheader(); w.writerows(R)
    print("件数", len(R), "国際", sum(r["kind"] == "国際" for r in R), "会場の数", sum(not r["same_site_as"] for r in R))
    for lo in (30, 50, 100):
        q = [r for r in R if r["visitors"] >= lo * 1e4]
        print(f"{lo}万人以上 {len(q)} 件  多い年", Counter(r["year"] for r in q).most_common(4), " 使い道", Counter(r["now_class"] for r in q).most_common(3))
    print("年ごと", sorted(Counter(r["year"] for r in R).items()))
    print("1986-1990", sum(1986 <= r["year"] <= 1990 for r in R))
    U = [r for r in R if not r["same_site_as"]]
    for n, q in (("全部", R), ("会場の重なりを除く", U), ("根拠が強", [r for r in R if r["strength"] == "強"]), ("中", [r for r in R if r["strength"] == "中"]), ("弱", [r for r in R if r["strength"] == "弱"]), ("混ざらない物だけ", [r for r in R if r["mixed"] == "0"])):
        c = Counter(r["now_class"] for r in q); print(n, len(q), [(k, v, round(v / len(q) * 100)) for k, v in c.most_common()])
    print("前の土地", Counter(r["before"] for r in U))
    for b in ("公園城", "造成", "ほか"):
        q = [r for r in U if r["before"] == b]; print(" ", b, len(q), Counter(r["now_class"] for r in q).most_common())
    g = sorted((r["visitors"] / 1e4 / float(r["goal_man"]), r["name"], r["year"], round(r["visitors"] / 1e4), r["goal_man"], r["goal_src"][:6]) for r in R if r["goal_man"])
    print("目標あり", len(g), "届いた", sum(x[0] >= 1 for x in g)); [print("  %.2f" % x[0], *x[1:]) for x in g]
    print("入場者の合計 (万人)", round(sum(r["visitors"] for r in R) / 1e4), "地方だけ", round(sum(r["visitors"] for r in R if r["kind"] == "地方") / 1e4))
    print("広さ", sorted(((float(r["ha"]), r["name"]) for r in R if r["ha"]), reverse=True)[:8], sorted((float(r["ha"]), r["name"]) for r in R if r["ha"])[:4])
