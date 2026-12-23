"""昼と深夜に人がいちばん多い 1 km の升 (全国の人流オープンデータ、国土交通省、CC BY 4.0 互換)。

再現の手順: FLOW に全国の人流オープンデータ (1 km メッシュ、2019-01〜2021-12) の parquet のフォルダを入れて python3 05_daytime.py
昼は 11 時台から 14 時台、深夜は 1 時台から 4 時台。携帯電話の位置情報から推計した滞在人口で、国勢調査とは数え方が違う。
"""
import os, duckdb, importlib.util
from pathlib import Path
s = importlib.util.spec_from_file_location("a", Path(__file__).with_name("01_rank2020.py")); a = importlib.util.module_from_spec(s); s.loader.exec_module(a)
f = os.environ["FLOW"] + "/monthly_mdp_mesh1km.parquet"
for y, df, tz, nm in (("2019", 1, 0, "2019 平日の昼"), ("2019", 0, 0, "2019 休日の昼"), ("2019", 1, 1, "2019 平日の深夜"), ("2021", 1, 0, "2021 平日の昼")):
    d = duckdb.sql(f"select mesh1kmid m, sum(population)/12.0 p, count(distinct month) n from '{f}' where year='{y}' and dayflag='{df}' and timezone='{tz}' group by 1 order by p desc limit 8").df()
    d["r"] = [int(k[:2]) * 320 + int(k[4]) * 40 + int(k[6]) * 4 for k in d.m]; d["c"] = [int(k[2:4]) * 320 + int(k[5]) * 40 + int(k[7]) * 4 for k in d.m]
    d["dens"] = [round(p / a.cell_area(r)) for p, r in zip(d.p, d.r)]; d["lat"] = (d.r + 2) / 480; d["lon"] = 100 + (d.c + 2) / 320
    print(nm, "\n", d[["m", "p", "n", "dens", "lat", "lon"]].round(5).to_string())
print(duckdb.sql(f"select timezone tz, round(sum(population)/12.0) p from '{f}' where year='2019' and dayflag='1' and mesh1kmid='53393681' group by 1"))
