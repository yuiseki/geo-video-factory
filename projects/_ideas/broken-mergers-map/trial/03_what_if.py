"""破談になった組が実現していたら、市町村の数と、いちばん大きい市はどう変わるかを数える (仮の計算)。

再現の手順
1. 01_councils.py を先に実行する。
2. e-Stat「平成12年国勢調査 第1次基本集計 都道府県結果 第1表 (人口、人口増減、面積及び人口密度)」の 47 都道府県分を
   tmp/.cache/broken-mergers-map/census2000/01.xls から 47.xls に置く。
3. リポジトリの根で実行する。
   systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
     python3 projects/_ideas/broken-mergers-map/trial/03_what_if.py

決まりは research/findings.md の「数え方の決まり」。重なる組は、市町村の数が多い組から置く。
出力: trial/out/what_if.csv (2000 年の市町村ごとの、もしもの所属)、trial/out/new_cities.csv (地図に置いた組)
"""
import csv
from collections import Counter, defaultdict
from pathlib import Path

import xlrd

ROOT = Path.cwd()
OUT = ROOT / "projects/_ideas/broken-mergers-map/trial/out"
SRC = ROOT / "tmp/.cache/broken-mergers-map/census2000"


def load():
    O = {r["old_code"]: r for r in csv.DictReader(open(OUT / "old2000.csv"))}
    for p in range(1, 48):
        s = xlrd.open_workbook(SRC / f"{p:02d}.xls").sheet_by_index(0)
        for i in range(s.nrows):
            r = s.row_values(i)
            c, k = (f"18{str(r[2]).strip()}", 6) if p == 18 else (str(r[1]).strip()[:5], 12)
            if c in O and "pop2000" not in O[c] and isinstance(r[k], float):
                O[c]["pop2000"], O[c]["km2"] = int(r[k]), float(r[k + 4])
    for o in O.values():
        o["pop2025"] = int(o["pop2025"])
    assert all("pop2000" in o for o in O.values())
    C = list(csv.DictReader(open(OUT / "councils.csv")))
    sets = {}
    for r in C:
        k = frozenset(r["codes"].split())
        if r["status"] != "実現":
            q = sets.setdefault(k, r)
            if r["name"]:
                q["name"] = r["name"]
            q["set_on"] = max(q["set_on"], r["set_on"])
    return O, C, sets


def place(order):
    used, put = set(), []
    for s in order:
        if not s & used:
            put.append(s); used |= s
    return put, used


def units(O, put, used):
    U = defaultdict(set)
    for i, s in enumerate(put):
        U[("新", i)] = set(s)
    for c, o in O.items():
        if c not in used:
            U[("今", o["now_code"])].add(c)
    return U


def main():
    O, C, sets = load()
    P = lambda s, y="pop2025": sum(O[c][y] for c in s)
    nm = lambda s: "・".join(O[c]["old_name"] for c in sorted(s, key=lambda c: -O[c]["pop2000"]))
    now = Counter(o["now_code"] for o in O.values())
    print("2000 年の市町村", len(O), "人口 2000", P(O, "pop2000"), "人口 2025", P(O), "いまの市町村", len(now))
    st = Counter(r["status"] for r in sets.values())
    member = Counter(c for s in sets for c in s)
    print("実現しなかった組", len(sets), st, "入っていた市町村", len(member), "2 つ以上に入っていた", sum(v > 1 for v in member.values()),
          "最多", [(O[c]["pref"] + O[c]["old_name"], v) for c, v in member.most_common(8)])
    rules = {
        "数が多い組から (本命)": lambda s: (-len(s), [-int(x) for x in (sets[s]["set_on"] or "0-0-0").split("-")], sorted(s)),
        "設置の新しい組から": lambda s: ([-int(x) for x in (sets[s]["set_on"] or "0-0-0").split("-")], -len(s), sorted(s)),
        "人口の多い組から": lambda s: (-P(s, "pop2000"), sorted(s)),
        "全員が別々の組だけ": None,
    }
    for name, k in rules.items():
        cand = sets if k else [s for s in sets if sets[s]["status"] == "全員が別々"]
        put, used = place(sorted(cand, key=k or rules["数が多い組から (本命)"]))
        U = units(O, put, used)
        print(name, "置いた組", len(put), "使った市町村", len(used), "市町村の数", len(U), "差", len(U) - len(now))
    par = {c: c for c in O}  # 重なる組も実際の合併も、すべてつなぐ

    def f(x):
        while par[x] != x:
            x = par[x]
        return x
    groups = defaultdict(list)
    for c, o in O.items():
        groups[o["now_code"]].append(c)
    for s in list(sets) + list(groups.values()):
        s = list(s)
        for c in s[1:]:
            par[f(c)] = f(s[0])
    print("全部つなぐ", len({f(c) for c in O}))

    put, used = place(sorted(sets, key=rules["数が多い組から (本命)"]))
    U = units(O, put, used)
    real = defaultdict(set)
    for c, o in O.items():
        real[o["now_code"]].add(c)
    rank_real = sorted((P(s) for s in real.values()), reverse=True)
    rows = []
    for (kind, i), s in U.items():
        if kind != "新":
            continue
        r = sets[frozenset(s)]
        rows.append([r["pref"], len(s), P(s, "pop2000"), P(s), round(sum(O[c]["km2"] for c in s), 1), r["name"], r["set_on"], r["last_list"], r["status"],
                     len({O[c]["now_code"] for c in s}), nm(s), " ".join(sorted(s))])
    rows.sort(key=lambda r: -r[3])
    with open(OUT / "new_cities.csv", "w", newline="") as fo:
        w = csv.writer(fo); w.writerow("pref n pop2000 pop2025 km2 name set_on last_list status now_units members codes".split()); w.writerows(rows)
    with open(OUT / "what_if.csv", "w", newline="") as fo:
        w = csv.writer(fo); w.writerow("old_code pref old_name now_code now_name unit pop2000 pop2025 km2".split())
        for (kind, i), s in U.items():
            for c in sorted(s):
                o = O[c]; w.writerow([c, o["pref"], o["old_name"], o["now_code"], o["now_name"], f"{kind}{i}", o["pop2000"], o["pop2025"], o["km2"]])
    print("--- 人口の多い順"); [print(r[0], r[1], r[2], r[3], r[4], r[5], r[6], r[8], r[10][:70]) for r in rows[:45]]
    print("--- 広い順"); [print(r[0], r[1], r[2], r[3], r[4], r[5], r[8], r[10][:60]) for r in sorted(rows, key=lambda r: -r[4])[:12]]
    print("--- 数の多い順"); [print(r[0], r[1], r[2], r[3], r[4], r[5], r[8], r[10][:90]) for r in sorted(rows, key=lambda r: -r[1])[:10]]
    big = lambda D, y: {t: sum(P(s, y) >= t for s in D.values()) for t in (200000, 300000, 500000, 700000)}
    for y in ("pop2000", "pop2025"):
        print(y, "いまの形", big(real, y), "もしも", big(U, y))
    print("人口 5 千人未満 (2025)", sum(P(s) < 5000 for s in real.values()), sum(P(s) < 5000 for s in U.values()),
          "1 万人未満", sum(P(s) < 10000 for s in real.values()), sum(P(s) < 10000 for s in U.values()))
    km = lambda s: sum(O[c]["km2"] for c in s)
    print("広い市町村、実際", sorted(((round(km(s)), O[min(s)]["now_name"]) for s in real.values()), reverse=True)[:5])
    print("--- 県でいちばん人口の多い市が替わる")
    for y in ("pop2000", "pop2025"):
        for pref in dict.fromkeys(o["pref"] for o in O.values()):
            a = max((s for s in real.values() if O[min(s)]["pref"] == pref), key=lambda s: P(s, y))
            b = max((s for s in U.values() if O[min(s)]["pref"] == pref), key=lambda s: P(s, y))
            ha, hb = max(a, key=lambda c: O[c]["pop2000"]), max(b, key=lambda c: O[c]["pop2000"])
            if ha != hb:
                print(y, pref, O[ha]["now_name"], P(a, y), "→", nm(b)[:80], P(b, y), "| 元の 1 位", P(next(s for s in U.values() if ha in s), y))


if __name__ == "__main__":
    main()
