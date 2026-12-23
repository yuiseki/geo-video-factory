"""比が大きい県と小さい県の分かれ目の仮説を、46 道府県で確かめる。

01、02、03 を先に実行してから、リポジトリの根で実行する。
systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
  python3 projects/_ideas/top-city-dominance/trial/04_factors.py

han.csv の数え方: han1871 は 1871 年 7 月の廃藩置県で県になった藩の数 (ウィキペディア「廃藩置県」の一覧、直轄の府県を除く)。
han_edo は、明治の初めに自分から藩をやめた所と、1868 年から 1871 年に移された藩を、元の場所に戻した数。
条件の印は、2025 年に 1 番の市町村にあるかどうか。境港は松江市の港に入れない。
"""
from pathlib import Path

import pandas as pd
from scipy.stats import mannwhitneyu, spearmanr

HERE = Path(__file__).parent
OUT = HERE / "out"
SETS = {
    "高裁の本庁が 1 番の街": "札幌市 仙台市 名古屋市 大阪市 広島市 高松市 福岡市",
    "大正までの官立高校が 1 番の街": "仙台市 京都市 金沢市 熊本市 岡山市 鹿児島市 名古屋市 新潟市 松山市 山形市 佐賀市 松江市 大阪市 さいたま市 福岡市 高知市 広島市",
    "新幹線の駅が 1 番の街": "青森市 盛岡市 仙台市 秋田市 山形市 郡山市 宇都宮市 高崎市 さいたま市 横浜市 新潟市 富山市 金沢市 福井市 長野市 浜松市 "
                    "名古屋市 京都市 大阪市 神戸市 岡山市 広島市 下関市 福岡市 長崎市 熊本市 鹿児島市",
    "重要な港が 1 番の街": "青森市 仙台市 秋田市 千葉市 横浜市 新潟市 富山市 金沢市 名古屋市 四日市市 大阪市 神戸市 和歌山市 鳥取市 岡山市 広島市 下関市 "
                   "徳島市 高松市 松山市 高知市 福岡市 長崎市 熊本市 大分市 宮崎市 鹿児島市 那覇市",
}
NOT_CAPITAL = "郡山市 つくば市 高崎市 浜松市 四日市市 下関市".split()


def main():
    d = pd.read_csv(OUT / "ratio_by_city.csv", index_col=0)
    a = pd.read_csv(OUT / "ratio_by_area.csv", index_col=0)
    d = d.join(a[["r_main", "r_tight", "r_low"]]).join(pd.read_csv(OUT / "plains.csv", index_col=0)).join(pd.read_csv(HERE / "han.csv", index_col=0))
    d = d.drop("東京都")
    for k, v in SETS.items():
        assert set(v.split()) <= set(d.n1_2025), (k, set(v.split()) - set(d.n1_2025))
        d[k] = d.n1_2025.isin(v.split())
    d["県庁が 1 番の街"] = ~d.n1_2025.isin(NOT_CAPITAL)
    ys = {"市 2025": "r_2025", "2000 年の境": "r_b2000", "続く街": "r_main", "続く街 すき間なし": "r_tight", "続く街 2,000 人": "r_low", "市 1920": "r_1920"}
    print("2 つに分ける仮説: ある県の中央値、ない県の中央値、片側 p (ある県の比が大きい)")
    for k in [*SETS, "県庁が 1 番の街"]:
        print(k, int(d[k].sum()), "/", len(d))
        for n, y in ys.items():
            p, q = d.loc[d[k], y], d.loc[~d[k], y]
            print(f"  {n}: {p.median():.2f} と {q.median():.2f}  p={mannwhitneyu(p, q, alternative='greater').pvalue:.4f}")
    print("数の仮説: 順位の相関、片側 p (数が多いほど比が小さい)")
    for k in ["n5_100", "n5_50", "n3_100", "n8_100", "han_edo", "han1871"]:
        print(k, " ".join(f"{n}: {(r := spearmanr(d[k], d[y], alternative='less')).statistic:+.2f} p={r.pvalue:.3f}" for n, y in ys.items()))
    print("藩の数で分ける")
    g = pd.cut(d.han_edo, [-1, 1, 3, 7, 99], labels=["0-1", "2-3", "4-7", "8-"])
    print(d.groupby(g, observed=True)[["r_1920", "r_b2000", "r_2025", "r_main"]].agg(["median", "count"]).to_string())
    print(d[g == "0-1"][["n1_2025", "r_1920", "r_2025"]].to_string())
    print("高裁のある 7 県を除いても、藩の数は効くか", spearmanr(d[~d.iloc[:, d.columns.get_loc("高裁の本庁が 1 番の街")]].han_edo,
          d[~d.iloc[:, d.columns.get_loc("高裁の本庁が 1 番の街")]].r_2025, alternative="less"))
    d.sort_values("r_2025", ascending=False)[["n1_2025", "r_2025", "r_1920", "r_main", "han_edo", "n5_100", *SETS, "県庁が 1 番の街"]].to_csv(OUT / "factors.csv")
    print(d.sort_values("r_2025", ascending=False)[["n1_2025", "r_2025", "han_edo", "n5_100", *SETS]].to_string())


if __name__ == "__main__":
    main()
