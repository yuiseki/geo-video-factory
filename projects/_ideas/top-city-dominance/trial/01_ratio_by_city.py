"""県で 1 番の市町村の人口を 2 番で割った比を、2025 年、2000 年の市町村の境、1920 年で並べる。

再現の手順
1. e-Stat「令和7年国勢調査 人口等基本集計 第1-1表」(2026-09-29 公表の確定値、xlsx) を
   tmp/.cache/lost-rail-cities/census2025_1-1.xlsx に置く。
2. ウィキペディア日本語版「都道府県庁所在地と政令指定都市の人口順位」の wikitext (2026-12-23 取得、CC BY-SA) を
   tmp/.cache/capital-not-largest/src/wp_cap.txt に置く。1920 年に 1 万人以上だった市区町村の表を、下調べに使う。
   使う値は、国勢調査の原本 (第 29 表と第 33 表) の画像と突き合わせた。結果は findings.md。
3. リポジトリの根で実行する。
   systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
     python3 projects/_ideas/top-city-dominance/trial/01_ratio_by_city.py

東京は 23 区 (1920 年は東京市) を 1 つの街として番外にし、順位は 46 道府県で付ける。
「2000 年の境」は、2025 年の人口を 2000 年の市町村の範囲で数え直した原表の行を使う。
"""
import re
from collections import defaultdict
from pathlib import Path

import openpyxl
import pandas as pd

ROOT = Path.cwd()
OUT = ROOT / "projects/_ideas/top-city-dominance/trial/out"
SRC = ROOT / "tmp/.cache/lost-rail-cities/census2025_1-1.xlsx"
WP = ROOT / "tmp/.cache/capital-not-largest/src/wp_cap.txt"


def census():
    ws = openpyxl.load_workbook(SRC, read_only=True).worksheets[0]
    now, now20, old, total = (defaultdict(list) for _ in range(4))
    for i, r in enumerate(ws.iter_rows(values_only=True)):
        if i < 16:
            continue
        kind, pref, name = r[0], r[4][3:], r[6].split("_", 1)[1]
        n25, n20 = (v if isinstance(v, (int, float)) else 0 for v in (r[7], r[10]))
        if kind == "a":
            total[pref] = n25
            continue
        if kind == "9":
            was = re.search(r"旧：(.+?)）", name).group(1)
            if not re.search(r"市.+区$", was):  # 2000 年にも政令指定都市だった市の区は、市の行と重なる
                old[r[1][3:]].append((n25, was))
            continue
        if kind == "0":
            continue  # 政令指定都市の区と、東京の特別区 (合計の行を使う)
        now[pref].append((n25, name))
        now20[pref].append((n20, name))
        if r[3] == "2000":  # 2000 年から境が変わっていない
            old[r[1][3:]].append((n25, name))
    for p in now:
        s = sum(x[0] for x in now[p])
        assert s == total[p], (p, s, total[p])
        if sum(x[0] for x in old[p]) != total[p]:
            print("2000 年の境の合計が合わない", p, sum(x[0] for x in old[p]) - total[p])
    return now, now20, old, total


def y1920():
    t = WP.read_text().split("== 1920年（大正9年）の人口順位 ==")[1].split("== 脚注")[0]
    t = re.sub(r"<ref[^>/]*/>|<ref[^>]*>.*?</ref>", "", t, flags=re.S)
    by = defaultdict(list)
    for line in t.split("\n"):
        c = [re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", x).split("|")[-1].strip(" '") for x in line.split("||")]
        for i, x in enumerate(c[:-1]):
            if i and re.fullmatch(r"(.{2,3}[都道府県]|北海道庁)", x) and re.fullmatch(r"[\d,]+", c[i + 1]):
                by[x.replace("道庁", "道").replace("東京府", "東京都")].append((int(c[i + 1].replace(",", "")), c[i - 1]))
    # 2 番が 1 万人より小さい 2 県は、国勢調査の原本 (第 33 表 世帯数及人員 市町村) を目で読んで足した
    by["高知県"].append((8535, "高岡郡高岡町"))
    by["山梨県"].append((9269, "南都留郡瑞穂村"))
    return by


def table(by, tag):
    rows = {}
    for p, v in by.items():
        v = sorted(v, reverse=True)
        a, b = v[0], v[1] if len(v) > 1 else (None, None)
        rows[p] = {f"n1_{tag}": a[1], f"p1_{tag}": a[0], f"n2_{tag}": b[1], f"p2_{tag}": b[0],
                   f"r_{tag}": a[0] / b[0] if b[0] else None}
    d = pd.DataFrame(rows).T
    d[f"rank_{tag}"] = d[f"r_{tag}"].drop("東京都").astype(float).rank(ascending=False, method="min")
    return d


def main():
    now, now20, old, total = census()
    old_t = {p: (v if p != "東京都" else v) for p, v in old.items()}
    d = table(now, "2025").join(table(now20, "2020")).join(table(old_t, "b2000")).join(table(y1920(), "1920"))
    d["total2025"] = pd.Series(total)
    d["share1"] = d.p1_2025 / d.total2025
    d.index.name = "pref"
    d.to_csv(OUT / "ratio_by_city.csv")
    pd.set_option("display.width", 250, "display.max_rows", 99, "display.max_columns", 99)
    s = d.sort_values("r_2025", ascending=False)
    print(s[["rank_2025", "n1_2025", "p1_2025", "n2_2025", "p2_2025", "r_2025", "r_2020", "n1_b2000", "n2_b2000", "r_b2000", "rank_b2000"]].to_string())
    s = d.sort_values("r_1920", ascending=False)
    print(s[["rank_1920", "n1_1920", "p1_1920", "n2_1920", "p2_1920", "r_1920", "r_2025", "rank_2025"]].to_string())
    e = d.drop("東京都")
    print("中央値", e[["r_1920", "r_b2000", "r_2025"]].astype(float).median().to_dict())
    f = e.astype({"r_1920": float, "r_2025": float, "r_b2000": float})
    f["times"] = f.r_2025 / f.r_1920
    print("比が大きくなった県", int((f.times > 1).sum()), "小さくなった県", int((f.times < 1).sum()))
    print(f.sort_values("times")[["n1_1920", "n2_1920", "r_1920", "n1_2025", "n2_2025", "r_2025", "times"]].to_string())
    print("平成の合併で、比が 2000 年の境より大きい", int((f.r_2025 > f.r_b2000 * 1.0001).sum()), "同じ", int(((f.r_2025 / f.r_b2000 - 1).abs() < 1e-4).sum()), "小さい", int((f.r_2025 < f.r_b2000 * 0.9999).sum()))
    print("2 倍未満", {k: int((e[k].astype(float) < 2).sum()) for k in ("r_1920", "r_b2000", "r_2025")})


if __name__ == "__main__":
    main()
