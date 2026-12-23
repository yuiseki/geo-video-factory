"""元の県庁の街を数え、県庁があった日数、いまの人口と県内の順位、移った先との比べを出す。

再現の手順
1. towns.csv は手で写した表。土台は『地方沿革略譜』(内務省図書局、1882 年、https://dl.ndl.go.jp/pid/784650) の「治所」。
   src が「地元」の街は、県史、市史、町史、博物館の頁で実際の庁舎を確かめた物。「二次」は公的な本に無い時期の物。
   M4.11.14 は旧暦の明治 4 年 11 月 14 日。緯度と経度は街の中心を手で置いた点で、下で市町村の境界の中にあることを確かめる。
2. 2025 年の国勢調査の表 1-1 (e-Stat、xlsx) を tmp/.cache/capital-not-largest/src/census2025_1-1.xlsx に置く。
3. 環境変数 HF_DATA に、jp-admin-2026-09 があるフォルダを入れる。
4. リポジトリの根で実行する。
   systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
     python3 projects/_ideas/former-prefectural-capitals/trial/01_towns.py

決めごと (数える前に決めた)
- 期間は 1871 年末 (明治 4 年 11 月) の府県の整理から今まで。7 月の約 300 県の県庁は数えない。
- 府県の本庁が開いた街を数える。仮の庁舎でも、本庁がそこで仕事をしていれば数える。支庁と出張所は数えない。
- いまの市町村で 1 つと数える。同じ市の中の移転 (首里から那覇、熊本の二本木など) は数えない。
- いま県庁がある街は、一度失っていても数えない (別に出す)。
- 予定だけで開かなかった街 (佐倉、長浜、福山、岩槻、水沢) は数えない。『略譜』に書かれている物は、別の数え方として出す。
- 始まりの日は、県が置かれた日。実際に庁舎が開いた日は、これより数日から 2 か月ほど遅い。
"""
import os
from datetime import date, timedelta
from pathlib import Path

import geopandas as gpd
import openpyxl
import pandas as pd

HERE = Path(__file__).parent
OUT = HERE / "out"
HF = Path(os.environ.get("HF_DATA", "."))
CENSUS = Path("tmp/.cache/capital-not-largest/src/census2025_1-1.xlsx")
# 旧暦の月の初めの日 (明治 4 年 9 月から明治 5 年 12 月)
NEW = {(4, 9): (1871, 10, 14), (4, 10): (1871, 11, 13), (4, 11): (1871, 12, 12), (4, 12): (1872, 1, 10),
       (5, 1): (1872, 2, 9), (5, 2): (1872, 3, 9), (5, 3): (1872, 4, 8), (5, 4): (1872, 5, 7), (5, 5): (1872, 6, 6),
       (5, 6): (1872, 7, 6), (5, 7): (1872, 8, 4), (5, 8): (1872, 9, 3), (5, 9): (1872, 10, 3), (5, 10): (1872, 11, 2),
       (5, 11): (1872, 12, 1), (5, 12): (1872, 12, 30)}
PLAN = {"佐倉市", "長浜市", "福山市"}  # 『略譜』に治所と書かれているが、地元の本では開いていない街
RETURNED = ["宇都宮", "前橋", "富山", "金沢", "福井", "津", "奈良", "鳥取", "徳島", "高松", "佐賀", "宮崎"]
CAPITAL = {"北海道": "札幌市", "岩手県": "盛岡市", "宮城県": "仙台市", "茨城県": "水戸市", "栃木県": "宇都宮市", "群馬県": "前橋市",
           "埼玉県": "さいたま市", "神奈川県": "横浜市", "石川県": "金沢市", "山梨県": "甲府市", "愛知県": "名古屋市", "三重県": "津市",
           "滋賀県": "大津市", "兵庫県": "神戸市", "島根県": "松江市", "香川県": "高松市", "愛媛県": "松山市", "沖縄県": "那覇市"}


def day(s):
    if s.startswith("M"):
        y, m, d = map(int, s[1:].split("."))
        return date(*NEW[y, m]) + timedelta(d - 1)
    return date.fromisoformat(s)


def census():
    rows = []
    ws = openpyxl.load_workbook(CENSUS, read_only=True).worksheets[0]
    for i, r in enumerate(ws.iter_rows(values_only=True)):
        if i >= 15 and r[0] in ("1", "2", "3") and isinstance(r[7], (int, float)):
            rows.append((r[4][3:], r[6].split("_", 1)[1], int(r[7])))
    c = pd.DataFrame(rows, columns=["pref", "city", "pop"])
    c["rank"] = c.groupby("pref")["pop"].rank(ascending=False, method="min").astype(int)
    return c


def main():
    OUT.mkdir(exist_ok=True)
    assert day("M4.11.14") == date(1871, 12, 25) and day("M5.2.27") == date(1872, 4, 4) and day("M5.9.25") == date(1872, 10, 27)
    t = pd.read_csv(HERE / "towns.csv").fillna("")
    assert t.now.is_unique
    sp = [[tuple(day(x) for x in s.split("~")) for s in v.split(";")] for v in t.spells]
    t["first"], t["last"] = [s[0][0] for s in sp], [s[-1][1] for s in sp]
    t["days"] = [sum((b - a).days for a, b in s) for s in sp]
    c = census()
    k = c.set_index(["pref", "city"])
    for i, r in t.iterrows():
        t.loc[i, ["pop", "rank"]] = k.loc[(r.pref, r.now), ["pop", "rank"]].values
        cap = CAPITAL.get(r.pref, r.pref[:-1] + "市")
        t.loc[i, ["cap", "cap_pop", "cap_rank"]] = [cap, *k.loc[(r.pref, cap), ["pop", "rank"]].values]
    t["share"] = (t["pop"] / t.cap_pop).astype(float).round(3)
    # 1886 年末の人口。いまの県庁の街との比べ
    m = pd.read_csv(HERE.parent.parent / "meiji-big-cities/trial/table11_1886.csv").query("not (town == '福山' and pref == '北海道')").set_index("town").pop1886
    t["pop1886"] = t.town.map(m)
    t["cap1886"] = t.cap.str[:-1].map(m)
    g = gpd.read_parquet(HF / "jp-admin-2026-09/data/municipalities.parquet")
    p = gpd.GeoDataFrame(t[["town", "now"]], geometry=gpd.points_from_xy(t.lon, t.lat), crs=g.crs)
    j = gpd.sjoin(p, g[["city", "name", "geometry"]], predicate="within")
    bad = j.groupby(level=0).apply(lambda q: not any(q.now.iloc[0] in str(x) for x in [*q.city, *q["name"]]))
    print("境界の外の点:", t.town[bad[bad].index].tolist(), "見つからない点:", t.town[~t.index.isin(j.index)].tolist())
    t.sort_values("days").to_csv(OUT / "towns_result.csv", index=False)

    gov = set(t.now[t.src == "略譜"]) | PLAN
    print(f"実際に本庁が開いた街: {len(t)}  うち仮だけの行徳を除くと {len(t) - 1}")
    print(f"『略譜』に治所とある街: {len(gov)}、北海道の 2 つを足すと {len(gov) + 2}")
    print("県庁を失って戻った街:", len(RETURNED), "、元の県庁の街がある都道府県:", t.pref.nunique())
    print(t.pref.value_counts().head(8).to_dict())
    print("県庁が去った形:", t.how.value_counts().to_dict())
    print("最後に失った日ごと:\n", t["last"].value_counts().head(6))
    print("失った年ごと:", t["last"].map(lambda d: d.year).value_counts().sort_index().to_dict())
    print("日数の真ん中:", t.days.median(), "5 年に届かない街:", int((t.days < 5 * 365.25).sum()))
    s = t.sort_values("days")
    print(s[["town", "first", "last", "days"]].head(10).to_string(), "\n", s[["town", "days"]].tail(5).to_string())
    print("県内の順位:", t["rank"].astype(int).value_counts().sort_index().to_dict())
    print("県で 1 位:", t.now[t["rank"] == 1].tolist(), "2 位:", t.now[t["rank"] == 2].tolist())
    print("いまの県庁の市より人口が多い:", t.now[t["pop"] > t.cap_pop].tolist())
    print("50 万人以上:", t.now[t["pop"] >= 500000].tolist(), "5 万人未満:", t.now[t["pop"] < 50000].tolist())
    print("人口の合計:", int(t["pop"].sum()))
    q = t.dropna(subset=["pop1886", "cap1886"]).copy()
    q["r86"], q["r25"] = q.pop1886 / q.cap1886, q["pop"] / q.cap_pop
    q["chg"] = q.r25 / q.r86
    print(f"1886 年の表にある {len(q)} 街。1886 年にいまの県庁の街より大きかった:", q.town[q.r86 > 1].tolist())
    print("いまの県庁の街との比が下がった街:", int((q.chg < 1).sum()), " 上がった:", q.town[q.chg >= 1].tolist())
    print(q[["town", "pop1886", "cap", "cap1886", "r86", "r25"]].sort_values("r86").round(2).to_string())
    print(t[["now", "pop", "rank", "cap", "cap_pop", "cap_rank"]].to_string())


if __name__ == "__main__":
    main()
