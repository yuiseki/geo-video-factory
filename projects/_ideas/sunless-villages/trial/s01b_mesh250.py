"""有人の 250 m メッシュ (国勢調査 2020、T001142 JGD2011) の一覧と中心座標を作る。

方法: 10 桁コード = 3 次メッシュ 8 桁 + 2 分の 1 (1 南西, 2 南東, 3 北西, 4 北東) + 4 分の 1 (同じ)。
      人口が '*' (秘匿) のマスは pop=0、secret=1 として点だけ残す (秘匿の人口は HTKSAKI の合算先に入っている)。
出力: REPO/tmp/.cache/sunless-villages/mesh250.parquet (code, pref, pop, secret, lat, lon)
"""
import duckdb
P = '/sata_hdd_24tb/hf_data/__published/estat-census-mesh-250m-2020/data/parquet/T001142.parquet'
OUT = '/home/yuiseki/Workspaces/repos/__yuiseki/geo-video-factory/tmp/.cache/sunless-villages/mesh250.parquet'
c = duckdb.connect()
c.execute(f"""
copy (
 with a as (select cast(KEY_CODE as bigint) code, prefecture pref, coalesce(try_cast(T001142001 as int),0) pop,
              (T001142001='*')::int secret, HTKSYORI from '{P}'),
 b as (select *, code//100 c3, code//10%10 h, code%10 q from a)
 select code, pref, pop, secret,
  (c3//1000000)/1.5 + (c3//1000%10)/12 + (c3//10%10)/120 + (h in (3,4))::int/240 + (q in (3,4))::int/480 + 1/960 lat,
  (c3//10000%100) + 100 + (c3//100%10)/8 + (c3%10)/80 + (h in (2,4))::int/160 + (q in (2,4))::int/320 + 1/640 lon
 from b where pop > 0 or secret = 1
) to '{OUT}' (format parquet)""")
print(c.execute(f"select count(*), sum(pop), sum(secret) from '{OUT}'").fetchall())
