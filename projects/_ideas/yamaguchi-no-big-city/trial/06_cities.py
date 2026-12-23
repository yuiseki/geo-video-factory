"""山口県の主な市と、海峡の向こうの旧 5 市、福岡市の人口を 1920 年から並べ、県内 1 位の市の伸びを 46 道府県で比べる。

再現の手順: tmp/.cache/capital-not-largest/src/wp_cap.txt (ウィキペディアの表の wikitext、下調べ用) と、
capital-not-largest の history.csv を置き、リポジトリの根で python3 -I このファイル を実行する。
境界はその年のもの。いまの市になる前は、合併した市町村のうちいちばん大きかった市町村の値。画面に出す値は国勢調査の報告書で確かめ直す。
"""
import csv
import re
from pathlib import Path

ROOT = Path.cwd()
OUT = ROOT / "projects/_ideas/yamaguchi-no-big-city/trial/out"
YEARS = [2025, 2020, 2015, 2010, 2005, 2000, 1995, 1990, 1985, 1980, 1975, 1970, 1965, 1960, 1955, 1950, 1947, 1945, 1940, 1935, 1930, 1925, 1920]
WANT = {"下関市": "山口県", "山口市": "山口県", "宇部市": "山口県", "周南市": "山口県", "防府市": "山口県", "岩国市": "山口県", "福岡市": "福岡県",
        "北九州市": "福岡県", "門司市": "福岡県", "小倉市": "福岡県", "若松市": "福岡県", "戸畑市": "福岡県", "八幡市": "福岡県"}


def main():
    text = (ROOT / "tmp/.cache/capital-not-largest/src/wp_cap.txt").read_text().split("=== 指定都市の区の人口")[0]
    rows = []
    for line in text.split("\n"):
        c = line.split("||")
        if len(c) < 24:
            continue
        i = next((i for i, x in enumerate(c) if re.search(r"[都道府県](\]\])?$", x.strip()) and i > 0), None)
        if i is None:
            continue
        name = re.sub(r"<ref.*|\[\[(?:[^\]|]*\|)?|\]\]|[()']", "", c[i - 1].split("|", 2 if "align" in c[i - 1] else 0)[-1]).strip()
        name = name.split("|")[-1]
        pref = re.sub(r".*\||[\[\]]", "", c[i])
        if WANT.get(name) == pref and len(c) - i - 1 >= len(YEARS) - 1:
            vals = []
            for v in c[i + 1:]:
                m = re.search(r"<br>\s*([\d,]{5,})", v)
                vals.append(int(m.group(1).replace(",", "")) if m else "")
            rows.append([name, pref] + vals[:len(YEARS)])
            print(name, {y: v for y, v in zip(YEARS, vals) if y in (1920, 1940, 1950, 1960, 1980, 2000, 2025)})
    with open(OUT / "cities.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["city", "pref"] + YEARS)
        w.writerows(rows)
    t = {(int(r["year"]), r["pref"]): r for r in csv.DictReader(open(ROOT / "projects/_ideas/capital-not-largest/trial/out/history.csv"))}
    growth = []
    for a, b in ((1920, 1940), (1940, 1960), (1960, 1980), (1980, 2000), (1960, 2000)):
        v = sorted((int(t[(b, p)]["first_pop"]) / int(r["first_pop"]), p, r["first"]) for (y, p), r in t.items()
                   if y == a and (b, p) in t and t[(b, p)]["first"] == r["first"] and p != "東京都")
        growth += [(a, b, n + 1, len(v), p, c, round(g, 3)) for n, (g, p, c) in enumerate(v)]
        i = [x[1] for x in v].index("山口県")
        print(f"{a}→{b} 1 位の市が同じ {len(v)} 道府県で、下関市は小さい順 {i + 1} 番目、{v[i][0]:.2f} 倍、中央値 {v[len(v) // 2][0]:.2f}",
              [f"{x[2]}{x[0]:.2f}" for x in v[:5]])
    with open(OUT / "growth_rank.csv", "w", newline="") as f:
        csv.writer(f).writerows([("from", "to", "rank_small", "n", "pref", "city", "ratio"), *growth])


if __name__ == "__main__":
    main()
