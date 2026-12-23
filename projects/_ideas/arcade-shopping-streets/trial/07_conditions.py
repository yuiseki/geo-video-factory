"""地域の偏りと、条件ごとの比べ方。計算の前に決めたこと:

  - 東西: 滋賀・京都・奈良・和歌山から西を西 (辻原ほか 1999 の調査の範囲に合わせる)、三重・岐阜・福井から東を東。三重を西に移した場合も出す
  - 数: 2021 年 4 月の「全国アーケード商店街一覧・全蓋式編」のうち、撤去の印が無いもの (市場や短い通路も入る)
  - 街の大きさ: 人口 5 万人以上の市と東京 23 区を、人口 5〜10 万、10〜20 万、20〜50 万、50 万以上に分け、1 つでもある市の割合を東西で比べる
  - 条件: 県庁所在地 (埼玉は熊谷、滋賀は彦根) の平年値 1991-2020 の年降水量、年日照時間、7・8 月の日照時間、降雪の深さの合計、最高気温の 8 月の平均。
          1935 年の調査の、幅 8 m 以下の商店街の割合、日覆いのある商店街の割合 (1935.csv)。戦災復興の 115 都市の指定の有無 (人口をそろえて比べる)。
          路面電車は、調べる網羅の一覧を作れなかったので、主要都市の表 (surviving-tram-cities) では計算しない
  - 当てはまるとみなす条件: 全国の順位相関だけでなく、東だけ、西だけの中でも同じ向き (絶対値 0.3 以上) になること
"""
import json, re, time, urllib.request
from pathlib import Path
import geopandas as gpd, numpy as np, pandas as pd
from scipy.stats import spearmanr
H = Path(__file__).parent; C = H.resolve().parents[3] / "tmp/.cache/arcade-shopping-streets"
S = """北海道14/47412 青森県31/47575 岩手県33/47584 宮城県34/47590 秋田県32/47582 山形県35/47588 福島県36/47595 茨城県40/47629 栃木県41/47615 群馬県42/47624 埼玉県43/47626 千葉県45/47682 東京都44/47662 神奈川県46/47670 新潟県54/47604 富山県55/47607 石川県56/47605 福井県57/47616 山梨県49/47638 長野県48/47610 岐阜県52/47632 静岡県50/47656 愛知県51/47636 三重県53/47651 滋賀県60/47761 京都府61/47759 大阪府62/47772 兵庫県63/47770 奈良県64/47780 和歌山県65/47777 鳥取県69/47746 島根県68/47741 岡山県66/47768 広島県67/47765 山口県81/47784 徳島県71/47895 香川県72/47891 愛媛県73/47887 高知県74/47893 福岡県82/47807 佐賀県85/47813 長崎県84/47817 熊本県86/47819 大分県83/47815 宮崎県87/47830 鹿児島県88/47827 沖縄県91/47936""".split()
order = [re.match(r"\D+", s)[0] for s in S]; EAST = set(order[:24])
f = C / "jma.json"
if not f.exists():
    J = {}
    for s in S:
        p, a, b = re.match(r"(\D+)(\d+)/(\d+)", s).groups()
        t = urllib.request.urlopen(urllib.request.Request(f"https://www.data.jma.go.jp/stats/etrn/view/nml_sfc_ym.php?prec_no={a}&block_no={b}&year=&month=&day=&view=", headers={"User-Agent": "geo-research-script"}), timeout=30).read().decode()
        r = {}
        for tr in re.findall(r"<tr[^>]*>(.*?)</tr>", t, re.S):
            c = [re.sub("<[^>]+>|\\s", "", x) for x in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", tr, re.S)]
            if c and re.fullmatch(r"\d+月|年", c[0]): r[c[0]] = c[1:]
        J[p] = r; time.sleep(.5)
    f.write_text(json.dumps(J, ensure_ascii=False))
J = json.loads(f.read_text())
def num(x):
    m = re.search(r"-?\d+\.?\d*", x or ""); return float(m[0]) if m else 0.0
M = gpd.read_parquet(C / "muni.parquet"); z = pd.read_csv(C / "zengai.csv"); z = z[z.removed == 0]
z["cc"] = z.city.str.extract(r"^(.+?市)(?=.+区$)")[0].fillna(z.city)
t = pd.DataFrame({"pop": M.groupby("pref").population.sum() / 1e6}).loc[order]
t["n"] = z.groupby("pref").size(); t = t.fillna(0); t["rate"] = t.n / t["pop"]
col = lambda p, m, i: num(J[p][m][i])
t["rain"] = [col(p, "年", 2) for p in order]; t["sun"] = [col(p, "年", 10) for p in order]
t["sun78"] = [col(p, "7月", 10) + col(p, "8月", 10) for p in order]; t["tmax8"] = [col(p, "8月", 4) for p in order]; t["snow"] = [col(p, "年", 12) for p in order]
q = pd.read_csv(H / "1935.csv").groupby("pref").sum(numeric_only=True)
t["narrow35"] = (q.w5 + q.w8) / (q.w5 + q.w8 + q.w10 + q.w10o); t["awning35"] = q.awning / q.streets
t["E"] = t.index.isin(EAST); print(t.round(2).to_string())
g = t.groupby("E")[["pop", "n"]].sum(); g["rate"] = g.n / g["pop"]; print(g)
t2 = t.assign(E=t.E & (t.index != "三重県")); g = t2.groupby("E")[["pop", "n"]].sum(); print("三重を西へ", (g.n / g["pop"]).round(2).to_dict())
t2 = t.drop(["東京都", "大阪府"]); g = t2.groupby("E")[["pop", "n"]].sum(); print("東京と大阪を除く", (g.n / g["pop"]).round(2).to_dict())
print("条件  全国  東だけ  西だけ (順位相関)")
for c in ("rain", "sun", "sun78", "tmax8", "snow", "narrow35", "awning35"):
    print(c, *[f"{spearmanr(d[c], d.rate, nan_policy='omit')[0]:+.2f} (n={d[c].notna().sum()})" for d in (t, t[t.E], t[~t.E])])
c = M.groupby(["pref", "city"]).population.sum().reset_index(); c = c[(c.population >= 50000) & c.city.str.contains("[市区]$")]
k = z.groupby(["pref", "cc"]).size(); c["n"] = [k.get((a, b), 0) for a, b in zip(c.pref, c.city)]
c["E"] = c.pref.isin(EAST); c["size"] = pd.cut(c.population, [0, 1e5, 2e5, 5e5, 1e9], labels=["5-10万", "10-20万", "20-50万", "50万-"], right=False)
a = c.groupby(["size", "E"], observed=True).agg(cities=("n", "size"), have=("n", lambda x: (x > 0).sum()), n=("n", "sum"), pop=("population", "sum")); a["share"] = a.have / a.cities; a["per100k"] = a.n / a["pop"] * 1e5; print(a.round(2))
W = set((H / "war115.txt").read_text().split()); c["war"] = [x.replace("ケ", "ヶ") in W for x in c.city]
c.loc[c.pref.eq("東京都") & c.city.str.endswith("区"), "war"] = True
print("戦災都市で一致した市", c.war.sum())
print(c.groupby(["E", "size", "war"], observed=True).agg(cities=("n", "size"), have=("n", lambda x: (x > 0).mean()), per100k=("n", "sum")).round(2).assign(per100k=lambda d: (d.per100k / c.groupby(["E", "size", "war"], observed=True).population.sum() * 1e5).round(2)))
t.to_csv(C / "pref_table.csv")
