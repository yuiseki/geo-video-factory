"""豪雪地帯と特別豪雪地帯に住む人口を、国勢調査 2020 の 500 m メッシュで数える。

データ
- 国土数値情報 A22 豪雪地帯 2016 年度版 (商用可、GeoJSON、24 道府県)
  https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-A22-2016.html
  A22_009: 1 = 豪雪地帯, 2 = 特別豪雪地帯。A22_006 = 市区町村名 (2016 時点)。
  旧市町村単位の一部指定は、その旧市町村の範囲だけがポリゴンになっている。
- 国勢調査 2020 500 m メッシュ T001101 (人口総数 T001101001、65 歳以上 T001101019)
  /sata_hdd_24tb/hf_data/__published/estat-census-mesh-500m-2020/
- 都道府県境界 jp-admin-2026-09 prefectures.parquet (国土の面積の分母)

方法
- 500 m メッシュの中心点がどの区分のポリゴンに入るかで振り分ける (point in polygon)。
  特別豪雪地帯は豪雪地帯の内側なので、豪雪地帯の数字は「区分 1 と 2 の合計」で出す。
- 面積は ST_Area_Spheroid で測る (緯度経度の順に入れ替えて渡す)。
- 秘匿のメッシュ ('*') は 0 として足す (合算先のメッシュに値が載っている)。

使い方
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with 'duckdb>=1.5.5' python -I snow_population.py <REPO>
出力: <REPO>/tmp/.cache/snow-country/out/*.csv と標準出力
"""
import sys
import os
import duckdb

REPO = sys.argv[1]
CACHE = f"{REPO}/tmp/.cache/snow-country"
OUT = f"{CACHE}/out"
os.makedirs(OUT, exist_ok=True)
M500 = "/sata_hdd_24tb/hf_data/__published/estat-census-mesh-500m-2020/data/parquet/T001101.parquet"
PREF = "/sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/prefectures.parquet"

c = duckdb.connect()
c.execute("install spatial; load spatial; set threads=2; set memory_limit='3GB'; set geometry_always_xy = true")

import glob
files = sorted(glob.glob(f"{CACHE}/dl/x16/*.geojson"))
union = " union all ".join(
    f"select A22_002::varchar code, A22_003::varchar pref, A22_006::varchar city, A22_008::varchar old_town, A22_009::int cls, st_makevalid(geom) geom from st_read('{f}')"
    for f in files)
c.execute(f"create table snow as {union}")
# st_read の列名は GeoJSON の properties がそのまま列になる
cols = [r[0] for r in c.execute("describe snow").fetchall()]
print("snow cols", cols, c.execute("select cls, count(*) from snow group by 1").fetchall())

c.execute(f"""
create table mesh as
with m as (
  select KEY_CODE::bigint k,
         coalesce(try_cast(T001101001 as bigint),0) pop,
         coalesce(try_cast(T001101019 as bigint),0) p65
  from '{M500}' where length(KEY_CODE)=9)
-- 9 桁: p(2) u(2) q r s t m。p=k//10^7, u=k//10^5%100, q=k//10^4%10, r=k//10^3%10, s=k//10^2%10, t=k//10%10, m=k%10 (1 南西, 2 南東, 3 北西, 4 北東)
select k, pop, p65,
  (k//10000000)/1.5 + (k//10000%10)/12 + (k//100%10)/120 + ((k%10-1)//2)/240 + 1/480 as lat,
  (k//100000%100)+100 + (k//1000%10)/8 + (k//10%10)/80 + ((k%10-1)%2)/160 + 1/320 as lon
from m
""")
tot = c.execute("select sum(pop), sum(p65), count(*) from mesh").fetchall()[0]
print("全国 500m メッシュ合計 人口", tot[0], "65歳以上", tot[1], "メッシュ数", tot[2])

c.execute("""
create table hit as
select m.k, m.pop, m.p65, s.cls, s.pref, s.city, s.old_town
from mesh m join snow s on st_intersects(st_point(m.lon, m.lat), s.geom)
""")
dup = c.execute("select count(*) - count(distinct k) from hit").fetchall()[0][0]
print("重複して当たったメッシュ", dup)
c.execute("create table hit1 as select * from hit qualify row_number() over (partition by k order by cls desc)=1")

r = c.execute("select cls, sum(pop), sum(p65), count(*) from hit1 group by 1 order by 1").fetchall()
print("区分別 (1=豪雪のみ, 2=特別豪雪)", r)
p1 = sum(x[1] for x in r); a65 = sum(x[2] for x in r)
p2 = [x for x in r if x[0] == 2][0][1]
print(f"豪雪地帯 (特別含む) 人口 {p1:,} = {p1/tot[0]*100:.2f}%  65歳以上率 {a65/p1*100:.1f}% (全国 {tot[1]/tot[0]*100:.1f}%)")
print(f"特別豪雪地帯 人口 {p2:,} = {p2/tot[0]*100:.2f}%")

# 面積
c.execute("create table area as select cls, sum(st_area_spheroid(geom))/1e6 km2 from snow group by 1")
land = c.execute(f"select sum(st_area_spheroid(geometry))/1e6 from '{PREF}'").fetchall()[0][0]
ar = c.execute("select * from area order by 1").fetchall()
print("全国の面積 km2 (境界データ)", round(land))
for cls, km2 in ar:
    print("区分", cls, round(km2), "km2")
asum = sum(x[1] for x in ar)
print(f"豪雪地帯 (特別含む) 面積 {asum:,.0f} km2 = {asum/land*100:.1f}%, 特別 {[x[1] for x in ar if x[0]==2][0]/land*100:.1f}%")

# 都道府県別、市町村別
c.execute(f"copy (select pref, cls, sum(pop) pop, sum(p65) p65 from hit1 group by all order by pref, cls) to '{OUT}/pref_cls.csv'")
c.execute(f"copy (select pref, city, max(cls) cls, sum(pop) pop, sum(p65) p65 from hit1 group by pref, city order by pop desc) to '{OUT}/city.csv'")
print("特別豪雪地帯の人口の多い市町村 (指定範囲の中だけ)")
for row in c.execute("select pref, city, sum(pop) p, round(sum(p65)*100.0/sum(pop),1) from hit1 where cls=2 group by 1,2 order by p desc limit 15").fetchall():
    print(" ", row)
print("豪雪地帯 (区分 1 または 2) の人口の多い市町村")
for row in c.execute("select pref, city, max(cls), sum(pop) p from hit1 group by 1,2 order by p desc limit 25").fetchall():
    print(" ", row)
print("道府県の中で豪雪地帯に住む割合")
for row in c.execute("""
  with pp as (select pref, sum(pop) p from hit1 group by 1)
  select pref, p from pp order by p desc""").fetchall():
    print(" ", row)
c.execute(f"copy (select k, cls from hit1) to '{OUT}/mesh_cls.parquet'")
