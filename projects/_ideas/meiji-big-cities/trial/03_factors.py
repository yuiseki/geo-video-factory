"""順位が下がった街と上がった街を、同じ条件で分ける。01_rank.py を先に実行する。実行の仕方は 01 と同じ。

計算の前に決めた条件
- 県庁: 1890 年に府県庁、道庁があった街 (香川県は 1888 年に置かれた)
- 城下町: 幕末に大名か将軍か琉球王の城が街の中にあり、その城のまわりに街ができていた。手で付けた。大津、岐阜、伏見は入れない
- 開港場: 1858 年の条約で開いた 5 つの港 (函館、横浜、神戸、新潟、長崎)
- 北前船: 日本遺産「北前船寄港地・船主集落」の構成市町に、いまの市が入る (2025 年 6 月の資料、52 市町)。市の単位なので、岡山や姫路のように
  街の外の港で入る市もある
- 海: 街の真ん中から海岸線まで 5 km 以内 (いまの海岸線)
- 鉄道: 1900 年の終わりまでに、東京か大阪とレールだけでつながった。駅の開業日と路線の延びた年で手で付けた
- 師団: 1908 年までに陸軍の師団の司令部が置かれた
- 大都市: 東京 (日本橋)、大阪 (北浜)、名古屋 (本町) のどれかから 100 km 以内
比べる物差し: 市の全体の順位が下がった数の中央値、50 位に残った割合、1886 年から 2025 年までの人口の倍率 (市の範囲が広がった分を含む)、
中心から 5 km の自分の市の人口の倍率 (2020 年)。首里と伏見は、いまの市が別の街なので外す。東京、大阪、名古屋も物差しの点なので外す。
はじめの大きさをそろえるため、1886 年に 2 万人から 3 万 1 千人だった街と、1 万人から 2 万人だった街だけの比べ方も出す。
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).parent
OUT = HERE / "out"
# OSM の海岸線 (natural=coastline) を、手元の日本の抽出から osmium で取り出したもの。(c) OpenStreetMap contributors、ODbL
COAST = Path("tmp/.cache/coastline-walk/coast.geojsonseq")
ALIAS = {"若松": "会津若松市", "郡山": "大和郡山市", "上野": "伊賀市", "新湊": "射水市", "武生": "越前市", "撫養": "鳴門市", "相川": "佐渡市",
         "江差": "江差町", "小倉": "北九州市"}
CAP2 = ["水戸", "甲府", "長野", "千葉", "前橋", "津", "札幌", "青森", "山口", "大分"]


def km(lat, lon, a, b):
    return np.hypot((lat - a) * 111.2, (lon - b) * 111.3 * np.cos(np.radians(lat)))


def table(d, cols):
    for c in cols:
        for v, g in d.groupby(c):
            print(f"{c}={v:<2} {len(g):>2} 街  下がった順位の中央値 {g['drop'].median():>6.1f}  50 位に残った {int((g.rank2025 <= 50).sum()):>2} ({(g.rank2025 <= 50).mean():.0%})"
                  f"  人口の倍率 {g.ratio.median():.1f}  中心の倍率 {g.core.median():.1f}")


def main():
    t = pd.read_csv(OUT / "meiji50_now.csv")
    pts = [json.loads(x.lstrip("\x1e"))["geometry"] for x in open(COAST) if x.strip()]
    pts = np.array([c for g in pts if g["type"] == "LineString" for c in g["coordinates"]])
    out = [km(la, lo, pts[:, 1], pts[:, 0]).min() for la, lo in zip(t.lat, t.lon)]
    t["coast_km"] = np.round(out, 1)
    t["sea"] = (t.coast_km <= 5).astype(int)
    ref = t[t.town.isin(["東京", "大阪", "名古屋"])]
    t["metro_km"] = np.min([km(t.lat, t.lon, a, b) for a, b in zip(ref.lat, ref.lon)], axis=0).round(0)
    t["metro"] = (t.metro_km <= 100).astype(int)
    t["drop"] = t.rank2025 - t.rank1886
    t["ratio"] = t.pop2025 / t.pop1886
    t["core"] = t.oldown5 / t.pop1886
    t.to_csv(OUT / "factors.csv", index=False)
    d = t[~t.town.isin(["首里", "伏見", "東京", "大阪", "名古屋"])]
    cols = ["capital1890", "castle", "openport", "kitamae", "sea", "rail1900", "division", "metro"]
    print("海まで", t[["town", "coast_km"]].values.tolist())
    print("大都市まで", t[["town", "metro_km"]].values.tolist())
    print("== 全部", len(d)); table(d, cols)
    b = d[d.pop1886.between(20000, 31000)]
    print("== 1886 年に 2 万人から 3 万 1 千人", len(b)); table(b, cols)
    print(b.sort_values("drop")[["town", "pop1886", "rank2025", *cols]].to_string())
    d = d.assign(both=d.capital1890 * 2 + d.metro)
    print("== 県庁 x 大都市 (0 どちらも違う、1 大都市だけ、2 県庁だけ、3 両方)"); table(d, ["both"])
    d = d.assign(jp=d.kitamae * 2 + d.capital1890)
    print("== 北前船 x 県庁 (0 どちらも違う、1 県庁だけ、2 北前船だけ、3 両方)"); table(d, ["jp"])
    # 1 万人から 2 万人の街
    m = pd.read_csv(HERE / "table11_1886.csv")
    c = pd.read_csv(OUT / "cities_now.csv")
    m["rank1886"] = m.pop1886.rank(ascending=False, method="min")
    from importlib import import_module
    import sys
    sys.path.insert(0, str(HERE))
    c = import_module("01_rank").census()[0]
    s = m[m.pop1886 < 20000]
    s = s[~s.town.isin(["伏見", "鶴岡", "品川", "千住", "神奈川", "熱田"])].copy()
    s["now"] = s.town.map(lambda x: ALIAS.get(x, x + "市"))
    s.loc[(s.town == "福山") & (s.pref == "北海道"), "now"] = "松前町"
    s = s.merge(c[["city", "pop2025", "rank2025", "pref"]].rename(columns={"city": "now", "pref": "np"}), on="now", how="left")
    s = s[~((s.now == "松前町") & (s.np != "北海道"))]
    print("いまの市が見つからない", s[s.pop2025.isna()].town.tolist(), "重なり", s[s.duplicated("town", keep=False)][["town", "np", "pref"]].values.tolist())
    s["capital1890"] = s.town.isin(CAP2).astype(int)
    s["drop"], s["ratio"], s["core"] = s.rank2025 - s.rank1886, s.pop2025 / s.pop1886, np.nan
    print("== 1886 年に 1 万人から 2 万人", len(s)); table(s, ["capital1890"])
    print(s.sort_values("drop")[["town", "pop1886", "rank1886", "rank2025", "drop"]].head(14).to_string()); print(s.sort_values("drop")[["town", "pop1886", "rank2025", "drop"]].tail(8).to_string())
    print(s[s.capital1890 == 1][["town", "rank2025"]].values.tolist())


if __name__ == "__main__":
    main()
