"""国勢調査 2020 の 250 m メッシュ人口に、マスの平均標高 (G04-d) を付けて、低い土地に住む人を数える。

データ:
  - 国勢調査 2020 の 250 m メッシュ (4分の1地域メッシュ) T001102 人口及び世帯 (JGD2000)
    /sata_hdd_24tb/hf_data/__published/estat-census-mesh-250m-2020/data/parquet/T001102.parquet
    T001102001 が人口総数 (秘匿されない。全国の和 126,146,099 は 2020 国勢調査の総人口に一致)。
  - 国土数値情報 G04-d 標高・傾斜度5次メッシュ 2011年度版 (基準 2009-05-01、基盤地図情報 10 m DEM 由来)
    01_g04d_to_csv.py で作った REPO/tmp/.cache/lowland-population/g04d.csv
    5次メッシュと国勢調査の 4分の1地域メッシュは同じ 10 桁コード (どちらも JGD2000)。
  - 市区町村境界 /sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/municipalities.parquet
    (政令市の「union of its wards」の行は除き区の行を使う。浜松市だけは新しい区の形が無いので市の行を使う)

方法:
  1. 10 桁コードで人口と標高を結ぶ。標高が unknown のマス (DEM 欠け) の人口は別に数える。
  2. マスの平均標高で閾値 (0, 1, 2, 5, 10 m 以下) ごとに人口を足す。最低標高でも同じく数える (参考)。
  3. マスの中心点を市区町村ポリゴンに入れて、市区町村別・都道府県別に集計する。
  4. 三大湾 (東京湾、伊勢湾、大阪湾) の矩形の範囲で、0 m 以下と 1 m 以下の人口と面積を出し、
     国交省の「ゼロメートル地帯」(朔望平均満潮位以下) の公表値と比べる。
  結果は REPO/tmp/.cache/lowland-population/out/ に CSV、標準出力に要点。

使い方:
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with 'duckdb>=1.5.5' python -I trial/02_lowland_population.py <cache_dir>
"""
import sys
from pathlib import Path

import duckdb

CENSUS = "/sata_hdd_24tb/hf_data/__published/estat-census-mesh-250m-2020/data/parquet/T001102.parquet"
MUNI = "/sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/municipalities.parquet"

# 10 桁コード c からマスの中心 (度)。1 km マスは緯度 30 秒、経度 45 秒。1/2、1/4 の番号は 1=南西 2=南東 3=北西 4=北東。
def center_sql(c):
    k8 = f"({c} // 100)"
    h = f"({c} // 10 % 10)"
    q = f"({c} % 10)"
    lat = (f"({k8} // 1000000) / 1.5 + ({k8} // 1000 % 10) / 12.0 + ({k8} // 10 % 10) / 120.0"
           f" + (CASE WHEN {h} IN (3,4) THEN 1 ELSE 0 END) / 240.0"
           f" + (CASE WHEN {q} IN (3,4) THEN 1 ELSE 0 END) / 480.0 + 1.0 / 960")
    lon = (f"({k8} // 10000 % 100) + 100 + ({k8} // 100 % 10) / 8.0 + ({k8} % 10) / 80.0"
           f" + (CASE WHEN {h} IN (2,4) THEN 1 ELSE 0 END) / 160.0"
           f" + (CASE WHEN {q} IN (2,4) THEN 1 ELSE 0 END) / 320.0 + 1.0 / 640")
    return lat, lon


def main():
    cache = Path(sys.argv[1])
    out = cache / "out"
    out.mkdir(exist_ok=True)
    con = duckdb.connect()
    con.execute("SET memory_limit='3GB'; SET threads=2;")
    con.execute("INSTALL spatial; LOAD spatial;")
    con.execute(f"""
      CREATE TABLE g AS SELECT code10::BIGINT AS c, elev_mean, elev_max, elev_min
      FROM read_csv('{cache / 'g04d.csv'}', types={{'code10':'VARCHAR','elev_mean':'DOUBLE','elev_max':'DOUBLE','elev_min':'DOUBLE'}})
    """)
    con.execute(f"""
      CREATE TABLE p AS SELECT row_number() OVER () AS rid, prefecture, KEY_CODE::BIGINT AS c, T001102001::BIGINT AS pop
      FROM '{CENSUS}'
    """)
    lat, lon = center_sql("c")
    con.execute(f"""
      CREATE TABLE m AS
      SELECT p.rid, p.prefecture, p.c, p.pop, g.elev_mean, g.elev_max, g.elev_min, {lat} AS lat, {lon} AS lon
      FROM p LEFT JOIN g USING (c)
    """)
    con.execute(f"CREATE TABLE gc AS SELECT c, elev_mean, {lat} AS lat, {lon} AS lon FROM g")
    tot, nomatch_pop, unknown_pop = con.execute("""
      SELECT sum(pop), sum(pop) FILTER (WHERE c NOT IN (SELECT c FROM g)),
             sum(pop) FILTER (WHERE elev_mean IS NULL)
      FROM m
    """).fetchall()[0]
    print(f"total_pop={tot:,} no_g04d_row={nomatch_pop or 0:,} elev_unknown(incl no row)={unknown_pop or 0:,}")

    print("== 全国 (平均標高 / 最低標高 で閾値以下のマスの人口) ==")
    for th in (-2, -1, 0, 1, 2, 3, 5, 10, 20, 50, 100):
        a, b, n = con.execute(f"""
          SELECT sum(pop) FILTER (WHERE elev_mean <= {th}), sum(pop) FILTER (WHERE elev_min <= {th}),
                 count(*) FILTER (WHERE elev_mean <= {th})
          FROM m""").fetchall()[0]
        print(f"  <= {th:>4} m: mean {a or 0:>12,} ({(a or 0) / tot * 100:5.2f}%)  min {b or 0:>12,}  meshes(mean) {n:,}")

    # 市区町村
    con.execute(f"""
      CREATE TABLE mu AS SELECT code5, pref, name, population AS muni_pop, geometry
      FROM '{MUNI}' WHERE geometry IS NOT NULL AND (geometry_source <> 'union of its wards'
        -- 浜松市は 2024 年の区の再編で新しい区の形が無いので、市の形を使う
        OR city IN (SELECT city FROM '{MUNI}' WHERE geometry_source = 'none' AND city IS NOT NULL))
    """)
    con.execute("""
      CREATE TABLE mm0 AS
      SELECT m.*, mu.code5, mu.pref, mu.name, mu.muni_pop
      FROM m LEFT JOIN mu ON ST_Intersects(mu.geometry, ST_Point(m.lon, m.lat))
    """)
    # 境界上の点は 2 つの市区町村に入るので 1 つに絞る。中心が海や境界の外に出るマス (海岸線のマス) は、
    # 0.03 度以内でいちばん近い市区町村に入れる。
    con.execute("""
      CREATE TABLE near AS
      SELECT u.rid, arg_min(mu.code5, ST_Distance(mu.geometry, ST_Point(u.lon, u.lat)) + CASE WHEN mu.code5[1:2] = u.prefecture THEN 0 ELSE 1 END) AS code5
      FROM (SELECT DISTINCT rid, prefecture, lon, lat FROM mm0 WHERE code5 IS NULL) u
      JOIN mu ON ST_DWithin(mu.geometry, ST_Point(u.lon, u.lat), 0.03)
      GROUP BY u.rid
    """)
    con.execute("""
      CREATE TABLE mm AS
      WITH a AS (SELECT * EXCLUDE (code5, pref, name, muni_pop),
                        coalesce(mm0.code5, (SELECT code5 FROM near WHERE near.rid = mm0.rid)) AS code5
                 FROM mm0 QUALIFY row_number() OVER (PARTITION BY rid ORDER BY (mm0.code5[1:2] = mm0.prefecture) DESC, mm0.code5) = 1)
      SELECT a.*, mu.pref, mu.name, mu.muni_pop FROM a LEFT JOIN (SELECT code5, pref, name, muni_pop FROM mu) mu USING (code5)
    """)
    dup, miss = con.execute("""
      SELECT (SELECT count(*) FROM mm) - (SELECT count(*) FROM m),
             sum(pop) FILTER (WHERE code5 IS NULL) FROM mm""").fetchall()[0]
    print(f"point-in-polygon: duplicated rows={dup}, pop with no municipality={miss or 0:,}")

    con.execute(f"""
      COPY (
        SELECT pref, sum(pop) AS pop,
          sum(pop) FILTER (WHERE elev_mean <= 0) AS le0, sum(pop) FILTER (WHERE elev_mean <= 1) AS le1,
          sum(pop) FILTER (WHERE elev_mean <= 2) AS le2, sum(pop) FILTER (WHERE elev_mean <= 5) AS le5,
          sum(pop) FILTER (WHERE elev_mean <= 10) AS le10,
          round(sum(pop * elev_mean) / sum(pop) FILTER (WHERE elev_mean IS NOT NULL), 2) AS popw_mean_elev
        FROM mm GROUP BY pref ORDER BY le0 DESC NULLS LAST
      ) TO '{out / 'by_pref.csv'}' (HEADER)
    """)
    con.execute(f"""
      COPY (
        SELECT code5, pref, name, any_value(muni_pop) AS muni_pop, sum(pop) AS mesh_pop,
          sum(pop) FILTER (WHERE elev_mean <= 0) AS le0, sum(pop) FILTER (WHERE elev_mean <= 1) AS le1,
          sum(pop) FILTER (WHERE elev_mean <= 2) AS le2, sum(pop) FILTER (WHERE elev_mean <= 5) AS le5,
          sum(pop) FILTER (WHERE elev_mean <= 10) AS le10,
          round(sum(pop * elev_mean) / sum(pop) FILTER (WHERE elev_mean IS NOT NULL), 2) AS popw_mean_elev,
          round(min(elev_mean), 2) AS min_mesh_mean
        FROM mm GROUP BY ALL ORDER BY le0 DESC NULLS LAST
      ) TO '{out / 'by_muni.csv'}' (HEADER)
    """)
    con.execute(f"""
      COPY (SELECT c, pop, elev_mean, elev_min, elev_max, lat, lon, pref, name FROM mm
            WHERE pop > 0 ORDER BY elev_mean NULLS LAST LIMIT 300)
      TO '{out / 'lowest_meshes.csv'}' (HEADER)
    """)
    con.execute(f"COPY (SELECT c, prefecture, pop, elev_mean, elev_min, lat, lon, code5, pref, name FROM mm) TO '{out / 'mesh_pop_elev.parquet'}'")

    print("== 三大湾 (矩形)、平均標高 <= 0 / <= 1 m の人口と面積 (1 マス 0.0625 km2 として概算) ==")
    bays = {
        "東京湾 (東京・千葉・埼玉・神奈川の湾奥)": (139.55, 35.40, 140.15, 35.95),
        "伊勢湾 (濃尾平野)": (136.45, 34.85, 136.95, 35.35),
        "大阪湾 (大阪・尼崎)": (135.25, 34.55, 135.65, 34.85),
    }
    for nm, (x0, y0, x1, y1) in bays.items():
        r = con.execute(f"""
          SELECT sum(pop) FILTER (WHERE elev_mean <= 0), count(*) FILTER (WHERE elev_mean <= 0),
                 sum(pop) FILTER (WHERE elev_mean <= 1), count(*) FILTER (WHERE elev_mean <= 1),
                 sum(pop) FILTER (WHERE elev_mean <= 2), count(*) FILTER (WHERE elev_mean <= 2)
          FROM mm WHERE lon BETWEEN {x0} AND {x1} AND lat BETWEEN {y0} AND {y1}""").fetchall()[0]
        ar = con.execute(f"""
          SELECT count(*) FILTER (WHERE elev_mean <= 0) * 0.0625, count(*) FILTER (WHERE elev_mean <= 1) * 0.0625
          FROM gc WHERE lon BETWEEN {x0} AND {x1} AND lat BETWEEN {y0} AND {y1}""").fetchall()[0]
        print(f"     land area mean<=0: {ar[0]:.0f} km2, mean<=1: {ar[1]:.0f} km2")
        print(f"  {nm}: <=0 pop {r[0] or 0:,} (populated meshes {r[1]:,}), <=1 pop {r[2] or 0:,} ({r[3]:,}), <=2 pop {r[4] or 0:,} ({r[5]:,})")


if __name__ == "__main__":
    main()
