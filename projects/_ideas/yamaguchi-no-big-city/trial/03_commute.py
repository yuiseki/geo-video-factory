"""山口県の市が、県境の向こうの大きな市に引かれているかを、国勢調査の通勤と通学で数える (2020 年)。

再現の手順
1. e-Stat「令和2年国勢調査 従業地・通学地による人口・就業状態等集計 第3表」の、常住地が都道府県ごとの「総数（男女）」の
   xlsx を 47 本、tmp/.cache/yamaguchi-no-big-city/od/<県名>.xlsx に置く。
2. リポジトリの根で、01 と同じ systemd-run の囲みで python3 -I このファイル を実行する。

数える人: 15 歳以上の就業者と通学者。分母は、その市に住む就業者と通学者の全部 (自宅で働く人、行き先の不詳を含む)。
政令指定都市は市の合計の行を使い、区の行は使わない。
"""
import csv
import pickle
import re
from collections import defaultdict
from pathlib import Path

import openpyxl

ROOT = Path.cwd()
CACHE = ROOT / "tmp/.cache/yamaguchi-no-big-city"
OUT = ROOT / "projects/_ideas/yamaguchi-no-big-city/trial/out"
HUB = {"広島県": "広島市", "福岡県": "北九州市"}


def read():
    p = CACHE / "od.pkl"
    if p.exists():
        return pickle.load(open(p, "rb"))
    od, total = {}, {}
    for f in sorted((CACHE / "od").glob("*.xlsx")):
        for i, r in enumerate(openpyxl.load_workbook(f, read_only=True).worksheets[0].iter_rows(values_only=True)):
            if i < 10 or r[3] is None:
                continue
            home, n = r[3], r[10] if isinstance(r[10], (int, float)) else 0
            if str(r[5]).startswith("0_") and r[8].startswith("00000"):
                total[home] = n
            elif not r[8].startswith("00000"):
                od[(home, r[8])] = max(od.get((home, r[8]), 0), n)
            else:
                total[(home, r[5])] = n
    pickle.dump((od, total), open(p, "wb"))
    return od, total


def main():
    od, total = read()
    print("組の数", len(od), "常住地の数", len([k for k in total if isinstance(k, str)]))
    towns = sorted(k for k in total if isinstance(k, str) and k.startswith("35") and not k.startswith("35000"))
    rows = []
    for t in towns:
        dest = sorted(((n, d) for (h, d), n in od.items() if h == t and d[2:5] != "000" and d != t), reverse=True)
        out = sum(n for (h, d), n in od.items() if h == t and d[2:5] == "000" and d[:2] not in ("35", "00"))
        inn = sorted(((n, h) for (h, d), n in od.items() if d == t and h[2:5] != "000" and h != t), reverse=True)
        wards = [x for x in dest if not x[1].endswith("区")]
        rows.append([t[6:], total[t], out, round(out / total[t] * 100, 1)] + [f"{d[6:]} {n}" for n, d in wards[:4]])
        print(t[6:], total[t], f"県外へ {out} ({out / total[t]:.1%})", [f"{d[6:]}{n}({n / total[t]:.1%})" for n, d in wards[:5]],
              "来る人", [f"{h[6:]}{n}" for n, h in inn if not h.endswith("区")][:4])
    with open(OUT / "commute_yamaguchi.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow("city,workers_students,out_of_pref,out_of_pref_pct,first,second,third,fourth".split(","))
        w.writerows(rows)
    print("\n下関市と北九州市、岩国市と広島市の行き来")
    name = {k[6:]: k for k in total if isinstance(k, str)}
    for a, b in (("下関市", "北九州市"), ("岩国市", "広島市"), ("下関市", "福岡市"), ("岩国市", "大竹市"), ("和木町", "大竹市")):
        ka, kb = name[a], name[b]
        print(a, "→", b, od.get((ka, kb), 0), f"{od.get((ka, kb), 0) / total[ka]:.1%}", " 戻り", od.get((kb, ka), 0))
    print("\n県の外へ通う人の割合 (大きい順)")
    pref = {}
    for h in total:
        if isinstance(h, str) and h[2:5] == "000" and h[:2] != "00":
            o = sum(n for (hh, d), n in od.items() if hh == h and d[2:5] == "000" and d[:2] not in (h[:2], "00"))
            pref[h[6:]] = o / total[h]
    for i, (k, v) in enumerate(sorted(pref.items(), key=lambda x: -x[1]), 1):
        if i <= 12 or k in ("山口県", "福島県", "三重県", "静岡県", "青森県", "群馬県", "長野県"):
            print(i, k, f"{v:.1%}")
    print("\n県内のほかの市町から、その県のいちばん人口の多い市へ通う人が、その県のほかの市町の就業者と通学者に占める割合 (小さい順)")
    first = {r["pref"]: r["first"] for r in csv.DictReader(open(OUT / "top_city_share.csv"))}
    pull = []
    for p, c in first.items():
        if p == "東京都":
            continue
        kc = [k for k in total if isinstance(k, str) and k[6:] == c and k[2:5] != "000"]
        kp = [k for k in total if isinstance(k, str) and k[6:] == p]
        if not kc or not kp:
            print("無い", p, c)
            continue
        kc, kp = kc[0], kp[0]
        inn = sum(n for (h, d), n in od.items() if d == kc and h[:2] == kc[:2] and h != kc and h[2:5] != "000" and not h.endswith("区"))
        pull.append((inn / (total[kp] - total[kc]), p, c, inn))
    for i, (v, p, c, n) in enumerate(sorted(pull), 1):
        print(i, p, c, n, f"{v:.1%}")
    with open(OUT / "commute_pull.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow("pref,first_city,commuters_from_other_towns,share".split(","))
        w.writerows([p, c, n, round(v, 4)] for v, p, c, n in sorted(pull))
    print("\n1 位の市に限らず、県内でいちばん人を集める市で数えた割合 (小さい順)")
    inflow = defaultdict(int)
    for (h, d), n in od.items():
        if h[:2] == d[:2] and h != d and h[2:5] != "000" and d[2:5] != "000" and not h.endswith("区") and not d.endswith("区"):
            inflow[d] += n
    best = []
    for kp in total:
        if isinstance(kp, str) and kp[2:5] == "000" and kp[:2] not in ("00", "13"):
            best.append(max((n / (total[kp] - total[d]), kp[6:], d[6:], n) for d, n in inflow.items() if d[:2] == kp[:2]))
    for i, (v, p, c, n) in enumerate(sorted(best)[:12], 1):
        print(i, p, c, n, f"{v:.1%}")


if __name__ == "__main__":
    main()
