"""戦後に大きくなったのは県庁のある市か。1960 年に県庁の市が 1 位だった県と、そうでなかった県を比べる。

再現の手順: 01 と 02 を先に動かす。使うのは capital-not-largest の history.csv、02 と同じ県の人口、01 の 2025 年の値。
リポジトリの根で、01 と同じ systemd-run の囲みで python3 このファイル を実行する。
境界はその年のもの。合併で市が広がった効き目が混じるので、合併の前の 1960 年から 2000 年までと、2025 年までの両方を見る。
"""
import csv
import statistics as st
from pathlib import Path

ROOT = Path.cwd()
H = list(csv.DictReader(open(ROOT / "projects/_ideas/capital-not-largest/trial/out/history.csv")))


def main():
    t = {(int(r["year"]), r["pref"]): r for r in H if r["pref"] not in ("東京都", "埼玉県")}
    prefs = sorted({p for _, p in t})
    for a, b in ((1920, 1960), (1960, 2000), (1960, 2025)):
        cap, non = [], []
        for p in prefs:
            if (a, p) not in t or (b, p) not in t:
                continue
            x, y = t[(a, p)], t[(b, p)]
            g = int(y["capital_pop"]) / int(x["capital_pop"])
            if x["capital"] == x["first"]:
                cap.append((g, p))
            else:
                # 1 位の市と県庁の市を別々に追う。1 位の市が入れ替わった県は、b の年の 1 位で割る
                same = int(y["first_pop"]) / int(x["first_pop"]) if x["first"] == y["first"] else None
                non.append((p, x["first"], round(same, 2) if same else None, x["capital"], round(g, 2)))
        print(f"\n{a}→{b} 県庁の市が 1 位だった {len(cap)} 道府県の、その市の人口の倍率の中央値 {st.median(g for g, _ in cap):.2f}",
              "小さい順", [f"{p}{g:.2f}" for g, p in sorted(cap)[:6]])
        print("  県庁の市が 1 位でなかった県 (1 位の市の倍率、県庁の市の倍率)", non)


if __name__ == "__main__":
    main()
