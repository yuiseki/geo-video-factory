"""1886 年の上位 50 の街が、途中の年に何位だったかを並べ、いつ入れ替わったかを見る。

再現の手順
1. 01_rank.py を先に実行する。
2. ウィキペディア日本語版の wikitext を 2 つ置く (2026-12-23 取得、CC BY-SA。値を読むだけで、表は写さない)。
   「国勢調査以前の日本の人口統計」→ tmp/.cache/meiji-big-cities/wp_pre.txt (1889 年から 1918 年の市町村の現住人口)
   「都道府県庁所在地と政令指定都市の人口順位」→ tmp/.cache/capital-not-largest/src/wp_cap.txt (1920 年から)
3. リポジトリの根で python3 projects/_ideas/meiji-big-cities/trial/02_history.py (上限の付け方は 01 と同じ)。

順位は、その年の、その時の市町村の境界で付ける。1945 年は人口調査なので使わない。
1908 年は、内務省系の現住人口 (寄留の届け漏れでふくらむ) で、原本 (第十一表) の値と照らす。
1920 年からの値は二次資料。東京は 1943 年より後は特別区部。
"""
import csv
import re
from pathlib import Path

import pandas as pd

HERE, C = Path(__file__).parent, Path("tmp/.cache")
OUT = HERE / "out"
CENSUS_YEARS = [2025, 2020, 2015, 2010, 2005, 2000, 1995, 1990, 1985, 1980, 1975, 1970, 1965, 1960, 1955, 1950, 1947, 1945, 1940,
                1935, 1930, 1925, 1920]
PRE = {1889: 0, 1890: 1, 1893: 4, 1898: 9, 1903: 10, 1908: 11, 1913: 13, 1918: 15, 1920: 16}
NAMES = {"東京": ["東京市", "東京都区部"], "赤間関": ["赤間関市", "下関市"], "山田": ["宇治山田町", "宇治山田市", "伊勢市"], "首里": ["首里", "首里区", "首里市"],
         "那覇": ["那覇", "那覇区", "那覇市"], "高松": ["高松", "高松市"], "函館": ["函館区", "函館市"], "高田": ["高田町", "高田市"], "伏見": ["伏見町"]}


def clean(s):
    s = re.sub(r"<ref[^>/]*/>|<ref[^>]*>.*?</ref>", "", s, flags=re.S)
    s = re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", s)
    return re.sub(r"'''*|align=\"?\w+\"?\|?|style=(\"[^\"]*\"|[^|]*)\|", "", s).strip()


def pre():
    """1889 年から 1920 年。市町村ごとの行。"""
    t = "\n".join((C / "meiji-big-cities/wp_pre.txt").read_text().split("\n")[894:2089])
    rows = []
    for r in t.split("\n|-")[1:]:
        c = [clean(x) for x in r.strip().lstrip("|").split("||")]
        if len(c) < 20:
            continue
        for y, i in PRE.items():
            v = c[3 + i].replace(",", "")
            if v.isdigit():
                rows.append((y, re.sub(r"^.*?郡", "", c[0]) if "郡" in c[0][1:] and not c[0].endswith("郡山") else c[0], c[2], int(v)))
    return pd.DataFrame(rows, columns=["year", "name", "pref", "pop"])


def later():
    t = (C / "capital-not-largest/src/wp_cap.txt").read_text().split("== 主要都市の人口順位")[1].split("=== 指定都市の区の人口")[0]
    t = re.sub(r"<ref[^>/]*/>|<ref[^>]*>.*?</ref>", "", t, flags=re.S)
    rows = []
    for line in t.split("\n"):
        c = [clean(x).split("|")[-1].strip() for x in line.split("||")]
        idx = next((i for i, x in enumerate(c) if re.fullmatch(r".{2,3}[都道府県]", x)), None)
        if len(c) < 24 or not idx:
            continue
        for y, v in zip(CENSUS_YEARS, c[idx + 1:]):
            p = v.split("<br>")
            m = re.match(r"([\d,]+)位", p[0])
            if m and len(p) > 1 and re.search(r"[\d,]{4,}", p[1]):
                rows.append((y, c[idx - 1], p[-1], c[idx], int(re.search(r"[\d,]{4,}", p[1]).group().replace(",", "")), int(m[1])))
    return pd.DataFrame(rows, columns=["year", "city", "name", "pref", "pop", "rank"])


def main():
    top = pd.read_csv(OUT / "meiji50_now.csv")
    a, b = pre(), later()
    a["rank"] = a.groupby("year")["pop"].rank(ascending=False, method="min").astype(int)
    print("1908 年の値の照らし合わせ (原本の画像): 札幌, 仙台 97,944, 弘前 37,487")
    print(a[(a.year == 1908) & a.name.isin(["仙台市", "弘前市", "札幌区"])].to_string())
    out = []
    for _, r in top.iterrows():
        out.append((r.town, r.rank1886, 1886, r.pop1886, r.rank1886, r.town))
        names = NAMES.get(r.town, [r.town + "市", r.town + "町"])
        for y in PRE:
            if y == 1920:
                continue
            h = a[(a.year == y) & a.name.isin(names)]
            if len(h):
                h = h.sort_values("pop").iloc[-1]
                out.append((r.town, r.rank1886, y, h["pop"], h["rank"], h["name"]))
        if r.town in ("首里", "伏見", "高田", "萩", "酒田", "鶴岡"):
            h = a[(a.year == 1920) & a.name.isin(names)]
            out += [(r.town, r.rank1886, 1920, x["pop"], x["rank"], x["name"]) for _, x in h.iterrows()]
        if r.town in ("首里", "伏見"):
            continue
        for _, x in b[b.city.eq(r.now) | (b.city.str.contains("東京") if r.town == "東京" else False)].iterrows():
            if r.town == "高田" and x.year < 2025 and "高田" not in x["name"] and "上越" not in x["name"]:
                continue
            out.append((r.town, r.rank1886, x.year, x["pop"], x["rank"], x["name"]))
    h = pd.DataFrame(out, columns=["town", "rank1886", "year", "pop", "rank", "name"]).drop_duplicates(["town", "year"])
    h = h[h.year != 1945].sort_values(["rank1886", "year"])
    h.to_csv(OUT / "history.csv", index=False)
    p = h.pivot(index="town", columns="year", values="rank").loc[top.town]
    pd.set_option("display.width", 250)
    print(p.fillna(0).astype(int).to_string())
    print("1886 年の上位 50 のうち、その年の 50 位に入る街の数")
    print((p <= 50).sum().to_string())
    print("値が無い", {y: p.index[p[y].isna()].tolist() for y in p})
    for y in (1889, 1898, 1908, 1918, 1920):
        s = a[a.year == y].nsmallest(50, "rank")
        mine = set(h[(h.year == y)].name)
        print(y, "50 位に新しく入った街", [f"{n}{k}" for n, k in zip(s.name, s["rank"]) if n not in mine])
    for y in (1920, 1940, 1960, 1980, 2000, 2025):
        s = b[(b.year == y) & (b["rank"] <= 50)].sort_values("rank")
        print(y, len(s), "新しく入った市", [f"{n}{k}" for n, k in zip(s.name, s["rank"]) if n not in set(h[h.year == y].name)])
    b.to_csv(OUT / "ranks_1920_2025.csv", index=False)
    # 基準の年を変えたときの答え
    now = set(pd.read_csv(OUT / "cities_now.csv").query("rank2025 <= 50").city)
    alias = {"東京市": "特別区部", "札幌区": "札幌市", "赤間関市": "下関市", "小倉町": "北九州市", "小倉市": "北九州市", "門司市": "北九州市", "函館区": "函館市", "那覇区": "那覇市"}
    for y in (1889, 1898, 1908, 1918, 1920):
        s = a[a.year == y].nsmallest(50, "rank")
        got = {alias.get(n, re.sub("[町村区]$", "市", n)) for n in s.name} & now
        print("基準を", y, "年にすると", len(got))


if __name__ == "__main__":
    main()
