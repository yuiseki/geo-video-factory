"""特急が来なくなった街と、似た大きさで残った街の、1975 年から 2020 年の人口の変わり方を比べる。決まりは 00_design.md。

再現の手順 (リポジトリの根で実行する)
1. 01_judge.py を先に実行する。
2. 人口は projects/_ideas/shinkansen-towns-growth/trial/01_compare.py の手順 1 の ncs_k2020.js を読むだけに使う。
3. systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
     uv run --no-project --managed-python --with pandas --with numpy python projects/_ideas/stations-lost-express/trial/02_population.py
出力: research/towns.csv、標準出力に集計
"""
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

SIMS = 1000
P = Path("projects/_ideas/stations-lost-express")
C = Path("tmp/.cache")
REGION = {}
for name, codes in {"北海道": [1], "東北": range(2, 8), "関東": range(8, 15), "甲信越と北陸": range(15, 21), "東海": range(21, 25),
                    "近畿": range(25, 31), "中国": range(31, 36), "四国": range(36, 40), "九州": range(40, 47)}.items():
    for c in codes:
        REGION[f"{c:02d}"] = name
# 2011 年の津波と原発事故で人が大きく動いた市町村。決まりには無かった追加の確かめで、比べる相手から外す
QUAKE = {"07212", "07209", "07543", "07544", "07545", "07546", "07547"}


def population():
    d = json.loads(re.search(r'NCS_DATA\["2020"\]=(\{.*\});', (C / "shinkansen-towns-growth/web/ncs_k2020.js").read_text(), re.S)[1])
    y = d["years"]
    a = pd.DataFrame([[r[0], r[1], r[2], r[5]] + r[7:7 + len(y)] for r in d["rows"]], columns=["code", "kind", "sub", "name"] + list(y))
    a = a[~a.kind.isin(["a", "b"])]
    return a


def main():
    pop = population()
    y75, y20, y25 = [next(c for c in pop.columns if str(c) == s) for s in ("1975", "2020", "2025")]
    p = pop.drop_duplicates("code").set_index("code")
    st = json.load(open(C / "stations-lost-express/points.json"))
    d = {}
    for r in st:
        c = r["code"][:5]
        c = "13100" if "13101" <= c <= "13123" else c
        d.setdefault(c, []).append(r)
    served = json.load(open(C / "stations-lost-express/served.json"))
    rows = []
    for c, q in d.items():
        if c not in p.index:
            continue  # 東京 23 区。大きすぎて比べる相手にならない
        js = {r["j"] for r in q}
        kind = "残った (在来線の特急)" if 1 in js else "新幹線だけ" if 2 in js else "来なくなった"
        other = [x for k, v in served.items() if (k[:4] + "0" if k[:4] in ("3310",) else k[:5]) == c for x in v]
        if kind == "来なくなった" and other:
            print("市内の別の駅", c, p.loc[c, "name"], [r["now"] for r in q], other[:4])
            kind = "駅は来ないが、市内の別の駅に来る"
        a, b, e = (float(p.loc[c, y]) for y in (y75, y20, y25))
        rows.append(dict(code=c, name=p.loc[c, "name"], region=REGION[c[:2]], kind=kind, stations="、".join(r["now"] for r in q), p1975=a, p2020=b, p2025=e,
                         g=100 * (b / a - 1), g25=100 * (e / a - 1)))
    t = pd.DataFrame(rows)
    t.round(1).to_csv(P / "research/towns.csv", index=False)
    print(t.groupby("kind").agg(n=("g", "size"), mid=("g", "median"), g25=("g25", "median"), pop=("p1975", "median")).round(1))
    print(t[t.kind == "駅は来ないが、市内の別の駅に来る"][["code", "name", "stations"]].to_string())
    lostst = t[t.kind.isin(["来なくなった", "駅は来ないが、市内の別の駅に来る"])]
    print(lostst.sort_values("p2020", ascending=False)[["name", "kind", "stations", "p1975", "p2020", "p2025", "g"]].head(14).round(1).to_string())
    print(t[t.kind == "来なくなった"].sort_values("g")[["name", "stations", "p1975", "p2020", "g"]].round(1).to_string())

    def compare(lost, stay, col="g", show=False):
        lp, sp = np.log(lost.p1975.to_numpy(float)), np.log(stay.p1975.to_numpy(float))
        lr, sr = lost.region.to_numpy(), stay.region.to_numpy()
        lg, sg, sn = lost[col].to_numpy(float), stay[col].to_numpy(float), stay["name"].to_numpy()
        out = []
        for k in range(len(lp)):
            d = np.where(sr == lr[k], np.abs(sp - lp[k]), np.inf)
            q = np.argsort(d, kind="stable")[:3]
            q = q[d[q] <= 0.7]
            if len(q):
                out.append((lost["name"].iloc[k] if show else "", lg[k] - np.median(sg[q]), "、".join(sn[q]) if show else ""))
        if show:
            for o in out:
                print("  ", o[0], round(o[1], 1), o[2])
        return np.array([o[1] for o in out])

    L = t[t.kind == "来なくなった"]
    for label, S in (("在来線の特急か新幹線が残る", t[t.kind.isin(["残った (在来線の特急)", "新幹線だけ"])]), ("在来線の特急が残る", t[t.kind == "残った (在来線の特急)"]), ("新幹線だけ", t[t.kind == "新幹線だけ"]),
                     ("震災の市町村を外す", t[t.kind.isin(["残った (在来線の特急)", "新幹線だけ"]) & ~t.code.isin(QUAKE)])):
        for col in ("g", "g25"):
            x = compare(L, S, col, show=label.startswith("在来線の特急か") and col == "g")
            U = pd.concat([L, S], ignore_index=True)
            rng = np.random.default_rng(1973)
            sim = []
            for _ in range(SIMS):
                k = np.zeros(len(U), bool)  # 同じ地方の中で入れ替える
                for _, g in U.groupby("region"):
                    n = g.code.isin(L.code).sum()
                    k[rng.choice(g.index, n, replace=False)] = True
                sim.append(np.median(compare(U[k], U[~k], col)))
            lo, hi = np.percentile(sim, [2.5, 97.5])
            print(label, col, "組", len(x), "/", len(L), "差の中央値", round(np.median(x), 1), "下回った街", int((x < 0).sum()), "偶然の幅", round(lo, 1), round(hi, 1), "p", np.mean(np.array(sim) <= np.median(x)))


if __name__ == "__main__":
    main()
