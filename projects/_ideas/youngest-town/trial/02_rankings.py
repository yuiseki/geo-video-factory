"""市区町村とメッシュの「若さ」の順位を出す。

データ: 01_mesh_age.py の出力 REPO/tmp/.cache/youngest-town/mesh_age.parquet
方法
- 市区町村: 中心が多角形に入らなかった海沿いのマスは、代表点の最も近い市区町村に入れる。
  5 歳階級の合計で、0-14 歳割合、20-29 歳割合、65 歳以上割合、平均年齢 (階級の中央値 2.5+5i、95 歳以上は 97.5 で近似) を出す。
- メッシュ: 人口の下限 (既定 1000 人、500 人でも確認) を置き、平均年齢 (公表値) の低い順、20-29 歳割合の高い順、
  0-14 歳割合の高い順。
- 結果は標準出力と REPO/tmp/.cache/youngest-town/*.csv に書く。

使い方
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with 'duckdb>=1.5.5' python -I trial/02_rankings.py
"""
import pathlib

import duckdb

REPO = pathlib.Path(__file__).resolve().parents[4]
C = REPO / "tmp/.cache/youngest-town"
MUNI = "/sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/municipalities.parquet"
con = duckdb.connect()
con.execute(f"create table m as select * from '{C}/mesh_age.parquet'")
# 海沿いの未割当を最寄りの市区町村代表点へ
con.execute(f"""
create table reps as select code5, pref, coalesce(city,'')||coalesce(ward,'') as name, rep_lon, rep_lat
from '{MUNI}' where not (ward is null and geometry_source='union of its wards')
""")
con.execute("""
update m set code5=r.code5, pref=r.pref, muni=r.name from (
  select m.code, arg_min(reps.code5, (reps.rep_lon-m.lon)^2+(reps.rep_lat-m.lat)^2) code5,
         arg_min(reps.pref, (reps.rep_lon-m.lon)^2+(reps.rep_lat-m.lat)^2) pref,
         arg_min(reps.name, (reps.rep_lon-m.lon)^2+(reps.rep_lat-m.lat)^2) name
  from m, reps where m.code5 is null group by m.code) r where m.code=r.code
""")
mean_expr = " + ".join(f"a{k:02d}*{2.5+5*k if k < 18 else 97.5}" for k in range(19))
con.execute(f"""
create table muni as select code5, pref, muni, sum(pop) pop, sum(age_sum) n,
  sum(a00+a01+a02)/sum(age_sum) kids, sum(a04+a05)/sum(age_sum) twenties,
  sum(a13+a14+a15+a16+a17+a18)/sum(age_sum) old,
  sum({mean_expr})/sum(age_sum) mean_age
from m group by all
""")
con.execute(f"copy muni to '{C}/muni_age.csv'")


def show(title, sql):
    print("\n##", title)
    for r in con.execute(sql).fetchall():
        print(" ", r)


fmt = "pref, muni, pop, round(mean_age,1) mean, round(kids*100,1) k, round(twenties*100,1) t, round(old*100,1) o"
show("市区町村 平均年齢の若い順", f"select {fmt} from muni order by mean_age limit 25")
show("市区町村 平均年齢の高い順", f"select {fmt} from muni order by mean_age desc limit 10")
show("市区町村 20代割合", f"select {fmt} from muni order by twenties desc limit 25")
show("市区町村 0-14歳割合", f"select {fmt} from muni order by kids desc limit 25")
show("市区町村 0-14歳割合 (人口1万以上)", f"select {fmt} from muni where pop>=10000 order by kids desc limit 10")
show("都道府県 平均年齢", f"select pref, sum(pop), round(sum(mean_age*n)/sum(n),2) from muni group by pref order by 3 limit 5")
show("都道府県 平均年齢 高い", f"select pref, sum(pop), round(sum(mean_age*n)/sum(n),2) from muni group by pref order by 3 desc limit 3")
show("全国", "select sum(pop), round(sum(mean_age*n)/sum(n),2), round(sum(twenties*n)/sum(n)*100,2), round(sum(kids*n)/sum(n)*100,2) from muni")

mfmt = ("code, pref, muni, round(lat,4) lat, round(lon,4) lon, pop, mean_age, median_age, "
        "round((a00+a01+a02)/age_sum*100,1) k, round((a04+a05)/age_sum*100,1) t, round((a13+a14+a15+a16+a17+a18)/age_sum*100,1) o")
for lim in (1000, 300):
    show(f"メッシュ 平均年齢の若い順 (人口{lim}以上)", f"select {mfmt} from m where age_sum>={lim} and flag='0' order by mean_age limit 30")
    show(f"メッシュ 20代割合 (人口{lim}以上)", f"select {mfmt} from m where age_sum>={lim} and flag='0' order by (a04+a05)/age_sum desc limit 30")
    show(f"メッシュ 0-14歳割合 (人口{lim}以上)", f"select {mfmt} from m where age_sum>={lim} and flag='0' order by (a00+a01+a02)/age_sum desc limit 30")
show("メッシュ 平均年齢の高い順 (人口300以上)", f"select {mfmt} from m where age_sum>=300 and flag='0' order by mean_age desc limit 15")
show("メッシュ 0-4歳の人数", f"select {mfmt}, a00 from m order by a00 desc limit 10")
show("メッシュ 20代の人数", f"select {mfmt}, a04+a05 from m order by a04+a05 desc limit 10")
con.execute(f"copy (select * from m) to '{C}/mesh_age_assigned.parquet' (format parquet)")
