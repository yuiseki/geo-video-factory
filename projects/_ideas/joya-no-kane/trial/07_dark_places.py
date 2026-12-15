"""鐘の聞こえない場所: 寺から 2 km より遠いマスの人口を市区町村ごとに集め、県ごとにいちばん遠い有人のマスを出す。

データ: tmp/.cache/joya-no-kane/gsi_mesh.parquet (03 の出力)、jp-admin-2026-09 municipalities.parquet
方法: 寺 (地理院の寺院記号) から 2 km より遠い 250 m マスの中心を市区町村の境界で空間結合し、人口を足す。
      県ごとに、人口 10 人以上のマスのうち最寄りの寺がいちばん遠いものを出す。
      ほかに、屋外で聞こえる (人口密度で届く距離を変えた L80) 人の割合が低い市区町村 (人口 10 万人以上) を出す。
出力: trial/out/gsi_dark_municipalities.csv、gsi_far_by_pref.csv、gsi_muni_adaptive.csv
使い方: systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
        uv run --no-project --with 'duckdb>=1.5.5' python -I trial/07_dark_places.py
"""
import duckdb
REPO = '/home/yuiseki/Workspaces/repos/__yuiseki/geo-video-factory'
CACHE = f'{REPO}/tmp/.cache/joya-no-kane'; OUT = f'{REPO}/projects/_ideas/joya-no-kane/trial/out'
MUNI = '/sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/municipalities.parquet'
c = duckdb.connect(); c.execute("SET memory_limit='3GB'; SET threads=2; INSTALL spatial; LOAD spatial;")
c.execute(f"CREATE TABLE m AS SELECT pref, city, coalesce(ward,'') AS ward, geometry::GEOMETRY AS g FROM '{MUNI}' WHERE NOT (ward IS NULL AND city IN (SELECT city FROM '{MUNI}' WHERE ward IS NOT NULL))")
c.execute(f"CREATE TABLE x AS SELECT * FROM '{CACHE}/gsi_mesh.parquet'")
c.execute("""CREATE TABLE xm AS SELECT x.*, m.pref AS pname, m.city, m.ward FROM x JOIN m ON ST_Intersects(m.g, ST_Point(x.lon, x.lat))""")
print('joined', c.execute("select count(*), sum(pop) from xm").fetchall(), 'of', c.execute("select count(*), sum(pop) from x").fetchall())
c.execute(f"""COPY (SELECT pname, city, ward, sum(pop) AS pop, sum(pop) FILTER (WHERE dist > 2000) AS pop_over_2km,
   round(sum(pop) FILTER (WHERE dist > 2000) / sum(pop), 4) AS share_over_2km
   FROM xm GROUP BY ALL HAVING sum(pop) FILTER (WHERE dist > 2000) > 0 ORDER BY pop_over_2km DESC LIMIT 40) TO '{OUT}/gsi_dark_municipalities.csv'""")
c.execute(f"""COPY (SELECT pname, city, ward, code, round(lon,5) lon, round(lat,5) lat, pop, round(dist) AS dist_m FROM (
   SELECT *, row_number() OVER (PARTITION BY pref ORDER BY dist DESC) rn FROM xm WHERE pop >= 10) WHERE rn = 1 ORDER BY dist_m DESC) TO '{OUT}/gsi_far_by_pref.csv'""")
c.execute(f"""COPY (SELECT pname, city, ward, sum(pop) pop, round(sum(pop) FILTER (WHERE ok_out) / sum(pop), 4) AS adaptive_outdoor_L80,
   round(sum(pop) FILTER (WHERE dist <= 1000) / sum(pop), 4) AS within_1km, round(sum(pop*n1k)/sum(pop),2) AS mean_temples_1km
   FROM xm GROUP BY ALL HAVING sum(pop) >= 100000 ORDER BY adaptive_outdoor_L80) TO '{OUT}/gsi_muni_adaptive.csv'""")
print('== done ==')
