"""沈んだ駅の一覧を作り、深さを幅つきで計算する。python3 <このファイル> (実データは lakes.gpkg だけ。systemd-run の上限を付ける)

深さ = 満水の水面の標高 - 線路の標高。線路の標高の出どころ (how)
- map: 旧版の 5 万分の 1 地形図の水準点を、線路に沿って近い所から読んだ。幅は上下 5 m
- dem: 国土地理院の標高タイル (dem5a) に、湖ができる前の地面が残っている。駅の前後の線路の高さ。幅は上下 3 m
- grade: 両端の駅の標高を、営業キロで比例配分した。幅は上下 15 m (谷底から 5 m 上より低くはしない)
沈んだの区分: 1 最低水位より低い (いつも水の下のはず)、2 最低水位と満水の間 (水が減ると出うる)、? 決められない
出力: research/stations.csv
"""
import csv
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
# 佐久間: 佐久間駅 141 m (いまの標高タイル)、大嵐駅は線路が満水 260 m のすぐ上なので 265 m とした。13.3 km
sak = lambda k: 141 + (265 - 141) * k / 13.3
S = [  # 駅、線、区分、ダム、線路が使われなくなった日、経度、緯度、満水、最低、線路の標高、幅、how
    ("豊根口", "飯田線", "A", "佐久間", "1955-11-11", 137.8, 35.1167, 260, 220, sak(3.0), 15, "grade"),
    ("天龍山室", "飯田線", "A", "佐久間", "1955-11-11", 137.8167, 35.1333, 260, 220, sak(6.4), 15, "grade"),
    ("白神", "飯田線", "A", "佐久間", "1955-11-11", 137.8333, 35.1667, 260, 220, sak(10.5), 15, "grade"),
    ("大荒沢", "横黒線 (北上線)", "A", "湯田", "1962-12-01", 140.8694, 39.2976, 235, 215, 221, 5, "map"),
    ("草木", "足尾線", "A", "草木", "1973-06-27", 139.3792, 36.5603, 454, 403.7, None, None, ""),
    ("鹿越", "根室本線", "A", "金山", "1966-09-29", 142.4893, 43.1509, 345, 320, None, None, ""),
    ("滝里", "根室本線", "A", "滝里", "1991-10-22", 142.3086, 43.4448, 150.9, 142.4, 135, 5, "map"),
    ("糠平 (旧)", "士幌線", "A", "糠平", "1955-08-01", 143.2155, 43.3785, 520, 490, None, None, ""),
    ("八田原", "福塩線", "A", "八田原", "1989-04-20", 133.1415, 34.5921, 235, 204.5, None, None, ""),
    ("川原湯温泉 (旧)", "吾妻線", "A", "八ッ場", "2014-10-01", 138.6905, 36.549, 583, 536.3, 541, 3, "dem"),
    ("犬間", "大井川鐵道井川線", "B", "長島", "1990-10-02", 138.1763, 35.1627, 470, 432, None, None, ""),
    ("川根唐沢", "大井川鐵道井川線", "B", "長島", "1990-10-02", 138.1672, 35.1635, 470, 432, None, None, ""),
    ("シューパロ湖", "三菱大夕張鉄道", "B", "夕張シューパロ", "1973 廃止", 142.0999, 43.0338, 297, 259.6, 273.6, 5, "dem"),
    ("明石町", "三菱大夕張鉄道", "B", "夕張シューパロ", "1973 廃止", 142.1019, 43.0621, 297, 259.6, 290.3, 5, "dem"),
    ("新雨竜 (もと浅野炭山)", "留萠鉄道", "B", "沼田", "1971-04-15 廃止", 141.9260, 43.9365, 135, None, 114, 5, "map"),
]
rows = []
for n, l, c, d, t, lo, la, full, low, e, w, how in S:
    r = dict(station=n, line=l, cls=c, dam=d, closed=t, lon=lo, lat=la, full_m=full, low_m=low if low else "", rail_m="" if e is None else round(e), rail_err="" if e is None else w,
             depth_mid="" if e is None else round(full - e), depth_min="", depth_max="", sunk="?", how=how)
    if e is not None:
        lo_, hi_ = e - w, e + w
        if n == "豊根口":
            lo_ = max(lo_, 150 + 5)  # 谷底は明治の地形図で堤の近く 138 m、上流の松島 156 m
        r["depth_min"], r["depth_max"] = round(full - hi_), round(full - lo_)
        if low:
            r["sunk"] = 1 if hi_ < low else 2 if lo_ > low else "?"
        if n == "滝里": r["sunk"] = 1
    rows.append(r); print(n, r["rail_m"], r["depth_min"], r["depth_mid"], r["depth_max"], r["sunk"])
with open(HERE / "research/stations.csv", "w", newline="", encoding="utf8") as f:
    w = csv.DictWriter(f, rows[0]); w.writeheader(); w.writerows(rows)
print(len(rows), "駅、A", sum(r["cls"] == "A" for r in rows), "B", sum(r["cls"] == "B" for r in rows))
import geopandas as gpd
from shapely.geometry import Point
lk = gpd.read_file(HERE.parents[2] / "tmp/.cache/railways-under-reservoirs/lakes.gpkg").to_crs(6933)
for r in rows:
    q = gpd.GeoSeries([Point(r["lon"], r["lat"])], crs=4326).to_crs(6933)[0]
    d = lk[lk.km2 > .3].distance(q); print(r["station"], "湖の形まで", round(d.min()), "m")
