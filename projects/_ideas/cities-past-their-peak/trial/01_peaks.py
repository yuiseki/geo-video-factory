"""市ごとに人口がいちばん多かった年を出し、頂点が昔の大きな街から並べる。決まりは 00_rules.md。

再現の手順 (リポジトリの根で実行する)
1. https://uub.jp/ncs/data/ncs_k2020.js (都道府県市区町村「国勢調査人口」、2020 年の区域に組み替えた 1920〜2025 年の人口) を
   tmp/.cache/shinkansen-towns-growth/web/ に置く。元は国勢調査の報告書。公的な値との照合は 02_check.py。
2. tmp/.cache/capital-not-largest/src/wp_cap.txt (その年の境のままの人口。二次資料。照らし合わせ用)
3. systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
     tmp/.cache/shinkansen-towns-growth/venv/bin/python projects/_ideas/cities-past-their-peak/trial/01_peaks.py
出力: trial/out/peaks.csv、標準出力に集計
"""
import json
import re
from pathlib import Path

import pandas as pd

P = Path("projects/_ideas/cities-past-their-peak")
C = Path("tmp/.cache")
PREF = ("北海道 青森 岩手 宮城 秋田 山形 福島 茨城 栃木 群馬 埼玉 千葉 東京 神奈川 新潟 富山 石川 福井 山梨 長野 岐阜 静岡 愛知 三重 滋賀 京都 大阪 兵庫 "
        "奈良 和歌山 鳥取 島根 岡山 広島 山口 徳島 香川 愛媛 高知 福岡 佐賀 長崎 熊本 大分 宮崎 鹿児島 沖縄").split()


def load():
    """2020 年の境の市町村。政令指定都市は市で 1 つ、東京 23 区は 1 つ。値の無い所は空"""
    d = json.loads(re.search(r'NCS_DATA\["2020"\]=(\{.*\});', (C / "shinkansen-towns-growth/web/ncs_k2020.js").read_text(), re.S)[1])
    ys = d["years"]
    a = pd.DataFrame([[r[0], r[1], r[2], r[5]] + r[7:7 + len(ys)] for r in d["rows"]], columns=["code", "kind", "sub", "name"] + ys)
    u = a[~a.kind.isin(["a", "b"]) & (a["sub"] != "8")]
    ku = u.code.between("13101", "13123")
    t = u[ku].iloc[0].copy()
    t["code"], t["name"], t["kind"] = "13100", "東京 23 区", "1"
    t[ys] = u.loc[ku, ys].sum()
    u = pd.concat([u[~ku], t.to_frame().T], ignore_index=True)
    ys = sorted(ys)
    u[ys] = u[ys].apply(pd.to_numeric, errors="coerce")
    u["pref"] = u.code.str[:2].astype(int).map(lambda i: PREF[i - 1])
    return u.set_index("code"), ys


def peaks(u, ys):
    v = u[ys]
    o = u[["name", "pref"]].copy()
    o["peak_year"] = v.idxmax(axis=1).astype(int)
    o["peak"] = v.max(axis=1)
    o["now"] = v[2025]
    o["change"] = o.now / o.peak - 1
    return o


def cities():
    u, ys = load()
    t = u[u.name.str.endswith("市") | (u.name == "東京 23 区")]
    bad = t[ys].isna().any(axis=1) | (t[ys] <= 0).any(axis=1)
    return u, t[~bad], t[bad], ys


def show(d, n=20):
    d = d.sort_values(["peak_year", "peak"], ascending=[True, False]).head(n)
    print("\n".join(f"{i:2} {r['name']} ({r.pref}) {r.peak_year} 年 {r.peak:,.0f} -> {r.now:,.0f} ({r.change:+.1%})" for i, (_, r) in enumerate(d.iterrows(), 1)))


def own_border():
    """物差し B。その年の境のまま"""
    years = [2025, 2020, 2015, 2010, 2005, 2000, 1995, 1990, 1985, 1980, 1975, 1970, 1965, 1960, 1955, 1950, 1947, 1945, 1940, 1935, 1930, 1925, 1920]
    t = (C / "capital-not-largest/src/wp_cap.txt").read_text().split("== 主要都市の人口順位")[1].split("=== 指定都市の区の人口")[0]
    t = re.sub(r"<ref[^>/]*/>|<ref[^>]*>.*?</ref>", "", t, flags=re.S)
    clean = lambda s: re.sub(r"'''*|align=\"?\w+\"?\|?|style=(\"[^\"]*\"|[^|]*)\|", "", re.sub(r"\[\[(?:[^\]|]*\|)?([^\]]*)\]\]", r"\1", s)).strip()
    out = {}
    for line in t.split("\n"):
        c = [clean(x).split("|")[-1].strip() for x in line.split("||")]
        k = next((i for i, x in enumerate(c) if re.fullmatch(r".{2,3}[都道府県]", x)), None)
        if len(c) < 24 or not k:
            continue
        for y, v in zip(years, c[k + 1:]):
            p = v.split("<br>")
            m = re.search(r"[\d,]{4,}", p[1]) if len(p) > 1 else None
            if m:
                out.setdefault((c[k - 1], c[k]), {})[y] = int(m.group().replace(",", ""))
    b = pd.DataFrame(out).T
    return b[sorted(b.columns)]


def main():
    u, t, bad, ys = cities()
    print("2020 年の市 (23 区は 1 つ)", len(t) + len(bad), "使える", len(t), "値が欠ける", len(bad))
    for c, r in bad.iterrows():
        print("  欠ける:", r["name"], r.pref, [y for y in ys if not r[y] > 0], "最大", r[ys].max())
    o = peaks(t, ys)
    o.to_csv(P / "trial/out/peaks.csv", float_format="%.6g")
    for lo in (100_000, 200_000, 500_000):
        d = o[o.peak >= lo]
        print(f"\n物差し A、頂点 {lo:,} 人以上: {len(d)} 市")
        show(d, 25 if lo < 500_000 else 40)
    print("\n1940 年を抜いた並び")
    show(peaks(t, [y for y in ys if y != 1940]).query("peak>=100000"), 15)
    print("\n1955 年から後だけの並び")
    show(peaks(t, [y for y in ys if y >= 1955]).query("peak>=100000"), 15)
    print("\n頂点の年の分布")
    big = o[o.peak >= 100_000]
    print(pd.DataFrame({"全部の市": o.peak_year.value_counts(), "10 万以上": big.peak_year.value_counts(), "20 万以上": o[o.peak >= 200_000].peak_year.value_counts(),
                        "全市町村": peaks(u.dropna(subset=ys), ys).peak_year.value_counts()}).fillna(0).astype(int).sort_index().to_string())
    n = o[o.peak_year == 2025].sort_values("now", ascending=False)
    print("\n2025 年が頂点の市", len(n)); print(n.groupby("pref").size().sort_values(ascending=False).to_string())
    print("、".join(f"{r['name']}{r.now / 1e4:.1f}万" for _, r in n.iterrows()))
    print("\n確かめる街")
    for w in "東京 23 区 大阪市 尼崎市 長崎市 呉市 函館市 室蘭市 小樽市 北九州市 神戸市 京都市 名古屋市 下関市 大牟田市 横須賀市 佐世保市 夕張市 日立市 釜石市 守口市 門真市 東大阪市 静岡市 和歌山市 堺市 横浜市".replace("東京 23 区", "東京_23_区").split():
        for c in o.index[o.name == w.replace("_", " ")]:
            r = o.loc[c]; v = t.loc[c]
            print(f"{r['name']} {r.pref} 頂点 {r.peak_year} {r.peak:,.0f} いま {r.now:,.0f} {r.change:+.1%} |", " ".join(f"{y}:{v[y] / 1e4:.1f}" for y in ys))
    b = own_border()
    for skip in ([1945], [1945, 1940]):
        yy = [y for y in b.columns if y not in skip]
        q = pd.DataFrame({"name": [i[0] for i in b.index], "pref": [i[1] for i in b.index], "peak_year": b[yy].idxmax(axis=1).values.astype(int),
                          "peak": b[yy].max(axis=1).values, "now": b[2025].values}, index=range(len(b)))
        q["change"] = q.now / q.peak - 1
        print(f"\n物差し B、その年の境のまま、{skip} を抜く: {len(q)} 市"); show(q[q.peak >= 100_000], 25)


if __name__ == "__main__":
    main()
