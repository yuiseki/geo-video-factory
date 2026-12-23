"""1920 年から 2025 年の国勢調査で、県庁のある市が県内 1 位でなかった年を、当時の市の境界で数える。

再現の手順
1. ウィキペディア日本語版「都道府県庁所在地と政令指定都市の人口順位」の wikitext (2026-12-23 取得) を
   tmp/.cache/capital-not-largest/src/wp_cap.txt に置く。各回の国勢調査報告書の数字を、調査時の境界でまとめた表。
   数字の一覧は CC BY-SA の記事から読むので、表そのものは映像や成果物に写さない。使う値は原本で確かめる。
2. リポジトリの根で実行する。
   systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
     python3 -I projects/_ideas/capital-not-largest/trial/02_history.py

表に載る市は、県庁のある市、いまの人口 20 万人以上の市、どこかの年に全国 100 位以内だった市。
さいたま市は、県庁のあった浦和市の値。1945 年 (人口調査) は条件が違うので数えない。
1920 年は、1 万人以上の市町村の全部の表でも照らす。
"""
import csv
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path.cwd()
SRC = ROOT / "tmp/.cache/capital-not-largest/src/wp_cap.txt"
OUT = ROOT / "projects/_ideas/capital-not-largest/trial/out"
YEARS = [2025, 2020, 2015, 2010, 2005, 2000, 1995, 1990, 1985, 1980, 1975, 1970, 1965, 1960, 1955, 1950, 1947, 1945,
         1940, 1935, 1930, 1925, 1920]
CAPS = ("札幌 青森 盛岡 仙台 秋田 山形 福島 水戸 宇都宮 前橋 さいたま 千葉 横浜 新潟 富山 金沢 福井 甲府 長野 岐阜 静岡 "
        "名古屋 津 大津 京都 大阪 神戸 奈良 和歌山 鳥取 松江 岡山 広島 山口 徳島 高松 松山 高知 福岡 佐賀 長崎 熊本 大分 宮崎 "
        "鹿児島 那覇").split()


def clean(s):
    s = re.sub(r"<ref[^>]*/>|<ref.*?</ref>", "", s)
    s = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", s)
    return re.sub(r"'''?|align=\w+|style=\"[^\"]*\"|style=[^|]*(?=\|)", "", s)


def main():
    text = SRC.read_text().split("== 主要都市の人口順位")[1].split("=== 指定都市の区の人口")[0]
    text = re.sub(r"<ref[^>/]*/>|<ref[^>]*>.*?</ref>", "", text, flags=re.S)
    table = defaultdict(dict)
    pref_of = {}
    for line in text.split("\n"):
        cells = line.split("||")
        if len(cells) < 24:
            continue
        cells = [clean(c) for c in cells]
        cells = [c.split("|")[-1].strip() for c in cells]
        idx = next((i for i, c in enumerate(cells) if re.fullmatch(r".{2,3}[都道府県]", c)), None)
        if idx is None or idx == 0:
            print("読めない行:", line[:100])
            continue
        name, pref, vals = cells[idx - 1], cells[idx], cells[idx + 1:]
        if len(vals) != len(YEARS):
            print("列の数が違う:", name, len(vals))
        pref_of[name] = pref
        for y, v in zip(YEARS, vals):
            parts = v.split("<br>")
            if len(parts) > 1:
                m = re.search(r"[\d,]{4,}", parts[1])
                if m:
                    table[pref][(name, y)] = (int(m.group().replace(",", "")), parts[-1])
    print("市の数", len(pref_of), "県の数", len(table))
    rows = []
    for y in YEARS:
        if y == 1945:
            continue
        out = []
        for cap in CAPS:
            full = next((n for n in pref_of if n in (cap + "市", cap)), None)
            if full is None:
                print("県庁が無い", cap)
                continue
            pref = pref_of[full]
            here = sorted(((v[0], n, v[1]) for (n, yy), v in table[pref].items() if yy == y), reverse=True)
            names = [x[1] for x in here]
            if full not in names:
                out.append(f"{pref}(値なし)")
                continue
            r = names.index(full)
            rows.append([y, pref, full, here[r][0], r + 1, here[0][1], here[0][0], here[0][2]])
            if r:
                out.append(f"{pref}:{here[0][1]}{here[0][0]}>{cap}{here[r][0]}({r + 1}位)")
        print(y, len([o for o in out if "値なし" not in o]), " ".join(out))
    with open(OUT / "history.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow("year,pref,capital,capital_pop,rank_in_table,first,first_pop,first_name_then".split(","))
        w.writerows(rows)
    print("\n1920 年、1 万人以上の市町村の表")
    t20 = SRC.read_text().split("== 1920年（大正9年）の人口順位 ==")[1].split("== 脚注")[0]
    t20 = re.sub(r"<ref[^>/]*/>|<ref[^>]*>.*?</ref>", "", t20, flags=re.S)
    by = defaultdict(list)
    for line in t20.split("\n"):
        c = [clean(x).split("|")[-1].strip() for x in line.split("||")]
        for i, x in enumerate(c[:-1]):
            if re.fullmatch(r"(.{2,3}[都道府県]|北海道庁)", x) and re.fullmatch(r"[\d,]+", c[i + 1]):
                by[x].append((int(c[i + 1].replace(",", "")), c[i - 1]))
    print(sum(map(len, by.values())), "市町村")
    for p, v in by.items():
        print(p, sorted(v, reverse=True)[:4])


if __name__ == "__main__":
    main()
