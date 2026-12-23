"""県で 1 番の駅が県庁の市の外にある理由を、先に決めた 4 つの分け方で調べる。

再現: 02 のあとに、同じ囲みで python3 このファイル。通勤と通学は、令和 2 年国勢調査の従業地・通学地の集計を
読み取った tmp/.cache/yamaguchi-no-big-city/od.pkl を使う (作り方は _ideas/yamaguchi-no-big-city/trial/03_commute.py)。
数える人は 15 歳以上の就業者と通学者。
"""
import pickle
from pathlib import Path

import pandas as pd

ROOT = Path.cwd()
CACHE = ROOT / "tmp/.cache/capital-station-not-busiest"
OUT = ROOT / "projects/_ideas/capital-station-not-busiest/trial/out"
BIG = "札幌市 仙台市 さいたま市 千葉市 特別区部 横浜市 川崎市 相模原市 新潟市 静岡市 浜松市 名古屋市 京都市 大阪市 堺市 神戸市 岡山市 広島市 北九州市 福岡市 熊本市".split()
PAIRS = [("茨城県", "守谷市", "水戸市", "守谷"), ("茨城県", "取手市", "水戸市", "取手"), ("群馬県", "高崎市", "前橋市", "高崎"), ("千葉県", "船橋市", "千葉市", "西船橋"), ("千葉県", "柏市", "千葉市", "柏"),
         ("三重県", "四日市市", "津市", "近鉄四日市"), ("滋賀県", "草津市", "大津市", "草津"), ("山口県", "下関市", "山口市", "下関"),
         ("福島県", "郡山市", "福島市", "郡山"), ("奈良県", "王寺町", "奈良市", "王寺")]


def main():
    a = pd.read_csv(CACHE / "admin.csv")
    od, total = pickle.load(open(ROOT / "tmp/.cache/yamaguchi-no-big-city/od.pkl", "rb"))
    d = pd.read_parquet(CACHE / "stations.parquet")
    rows = []
    for pref, city, cap, st in PAIRS:
        pop = lambda c: int(a[(a.pref == pref) & ((a.city == c) | (a.name == c)) & a.ward.isna()].population.iloc[0])
        pc = a[a.pref == pref].pref_code.iloc[0]
        rec = dict(pref=pref, station=st, city=city, pop=pop(city), capital=cap, cap_pop=pop(cap))
        for who, c in (("city", city), ("cap", cap)):
            home = [k for k in total if isinstance(k, str) and k[:2] == f"{pc:02d}" and k.split("_", 1)[1] == c][0]
            dest = {}
            for (h, w), n in od.items():
                nm = w.split("_", 1)[1]
                if h == home and nm in BIG and w[:2] != f"{pc:02d}":
                    dest[nm] = max(dest.get(nm, 0), n)
                elif h == home and w[:2] == "13" and nm.endswith("区") and "特別区部" not in nm:
                    dest["23区の合計"] = dest.get("23区の合計", 0) + n
            if "特別区部" in dest:
                dest.pop("23区の合計", None)
            s = sum(dest.values())
            rec[f"{who}_big_pct"] = round(100 * s / total[home], 1)
            rec[f"{who}_big"] = " ".join(f"{k}{v}" for k, v in sorted(dest.items(), key=lambda x: -x[1])[:3])
            rec[f"{who}_workers"] = total[home]
        x = d[(d.pref == pref) & (d.name_x == st) & (d.n2024 > 0)].groupby("op").n2024.sum()
        rec["ops"] = " ".join(f"{k}{int(v)}" for k, v in x.items())
        rec["private_pct"] = round(100 * x[~x.index.str.contains("旅客鉄道")].sum() / x.sum(), 1)
        rec["why"] = "+".join(n for n, t in (("別の街の方が大きい", rec["pop"] > rec["cap_pop"]), ("大都市へ通う", rec["city_big_pct"] >= 10),
                                              ("乗り換え", len(x) > 1), ("私鉄", rec["private_pct"] >= 50)) if t) or "どれにも当てはまらない"
        rows.append(rec)
    t = pd.DataFrame(rows)
    t.to_csv(OUT / "why.csv", index=False)
    print(t.T.to_string())


if __name__ == "__main__":
    main()
