"""市区町村の名を名乗る駅のうち、その市区町村の外にある駅を数える (01_count.py のあとで流す)。

甲: 駅名が市区町村の名そのもの (「市」「町」を付けた形、旧国名や会社名を頭に付けた形も同じに扱う)
乙: 市区町村の名に、東西南北と新、中央、口、台などを付けた駅
どちらも、その市区町村の境から 15 km 以内にあるものだけを候補とする (遠い物は、偶然の同じ名前)。
場所は、まとめる前の駅の線ごとに見て、線の一部でも市区町村に入る駅が 1 つでもあれば「中にある」とする。
出力: research/other-city.csv
"""
from pathlib import Path
import re, sys
import geopandas as gpd, pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
from importlib import import_module
c1 = import_module("01_count"); c2 = import_module("02_readings_provinces")

s = c1.load(); s = s[~s.tram].reset_index(drop=True)
m = gpd.read_parquet(c1.ROOT / "tmp/.cache/lost-rail-cities/muni.parquet")[["pref", "city", "name", "population", "geometry"]].to_crs(3857).reset_index(drop=True)
m["base"] = m.city.str.replace("ヶ", "ケ").str.replace("條", "条").str.replace("龍", "竜").str.replace(r"[市区町村]$", "", regex=True)
m = m[m.base.str.len() >= 1]
s3 = s.to_crs(3857)
CO = "JR|京王|京急|京成|小田急|西武|東武|東急|相鉄|名鉄|近鉄|阪急|阪神|京阪|南海|西鉄|電鉄|伊豆急|山陽|神鉄"
PR = "|".join(c2.PROV + c2.SHORT)
rows = []
for base, g in m.groupby("base"):
    ex = re.compile(rf"^(?:{CO}|{PR})?{re.escape(base)}(?:市|町|村)?$")
    ot = re.compile(rf"^(?:新|東|西|南|北|中|上|下|本|元){re.escape(base)}(?:市)?$|^{re.escape(base)}(?:中央|台|口|公園|ニュータウン|温泉|本町)$|^(?:東|西|南|北){re.escape(base)}$")
    for kind, rx in (("甲", ex), ("乙", ot)):
        x = s3[s3.name.map(lambda n: bool(rx.match(n)))]
        for name, xx in x.groupby("name"):
            for r in g.itertuples():
                d = xx.distance(r.geometry) / 1.23
                near = xx[d < 15000]
                if near.empty: continue
                for cid, n in near.groupby(["op"]):
                    if (n.distance(r.geometry) == 0).any(): continue
                    dd = n.distance(r.geometry).min() / 1.23
                    loc = gpd.sjoin(n, m[["pref", "name", "geometry"]].rename(columns={"name": "at", "pref": "atp"}), predicate="intersects")
                    rows.append((kind, name, "/".join(sorted(set(n.line))), n.op.iloc[0], "/".join(sorted(set(loc["at"]))) or "?", r.pref, r.name if hasattr(r, "name") else r.city, r.population, round(dd / 1000, 2)))
d = pd.DataFrame(rows, columns="類 駅名 路線 会社 駅のある市区町村 名の県 名の市区町村 人口 境までkm".split()).sort_values(["類", "駅名", "会社"])
d.to_csv(c1.HERE / "research/other-city.csv", index=False)
pd.set_option("display.width", 250, "display.max_rows", 900, "display.unicode.east_asian_width", True)
for k, g in d.groupby("類"): print(k, "行", len(g), "駅名と市の組", g.drop_duplicates(["駅名", "名の市区町村"]).shape[0]); print(g.drop(columns=["類", "人口"]).to_string(index=False))
