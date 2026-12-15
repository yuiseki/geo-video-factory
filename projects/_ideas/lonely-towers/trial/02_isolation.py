"""全国の高い建物 (OSM で推定 60 m 以上) について、孤立の度合いを 2 つの物差しで測る。

データ: 01_osm_heights.py の osm_bldg_heights.parquet (高さか階数のタグのある 470 万件) と、
        osm-japan-src-2026-08 の planet_osm_polygon.parquet の全建物 (約 3000 万件、高さの無いものを含む)。
物差し:
  A. 「近い仲間までの距離」 d_half: その建物の半分以上の高さの建物 (タグのある建物のうち) がいちばん近くで何 km 先か。
     同じ建物の部品を数えないように、150 m 以内は除く。
  B. 「周りとの比」 ratio_1km / ratio_3km: H ÷ 周り (150 m〜1 km、150 m〜3 km) の全建物の高さの 95 パーセンタイル。
     高さのタグが無い建物は 2 階建て (6 m) と置く。
候補の重複 (同じ塔が複数の多角形) は 150 m 以内で最も高いもの 1 つに寄せる。
出力: REPO/tmp/.cache/lonely-towers/isolation.parquet と trial/out/isolation_top.csv
使い方: systemd-run ... uv run --no-project --with 'duckdb>=1.5.5' python -I trial/02_isolation.py
"""
import duckdb
SRC = '/sata_hdd_24tb/hf_data/__published/osm-japan-src-2026-08/data/parquet/planet_osm_polygon.parquet'
C = '/home/yuiseki/Workspaces/repos/__yuiseki/geo-video-factory/tmp/.cache/lonely-towers'
H = f'{C}/osm_bldg_heights.parquet'
OUTCSV = '/home/yuiseki/Workspaces/repos/__yuiseki/geo-video-factory/projects/_ideas/lonely-towers/trial/out/isolation_top.csv'
c = duckdb.connect()
c.execute("SET memory_limit='3500MB'; SET threads=2; SET preserve_insertion_order=false;")
# 局所の平面座標 (m): 経度は緯度35度付近の補正ではなく各点の cos(lat) を使う
c.execute(f"""CREATE TABLE h AS SELECT osm_id, name, building, part, levels, height, start_date, lon, lat, h_est,
  lon*111320*cos(radians(lat)) AS X, lat*110950 AS Y FROM '{H}' WHERE h_est BETWEEN 3 AND 700""")
c.execute("""CREATE TABLE cand0 AS SELECT * FROM h WHERE h_est >= 60 AND part IS NULL""")
# 150 m 以内でより高いもの (同じ高さなら osm_id の小さいもの) がある候補を落とす
c.execute("""CREATE TABLE cand AS SELECT a.* FROM cand0 a WHERE NOT EXISTS (
  SELECT 1 FROM cand0 b WHERE b.osm_id<>a.osm_id AND abs(b.X-a.X)<150 AND abs(b.Y-a.Y)<150
   AND (b.X-a.X)^2+(b.Y-a.Y)^2 < 150^2 AND (b.h_est>a.h_est OR (b.h_est=a.h_est AND b.osm_id<a.osm_id)))""")
print('cand', c.execute('select count(*) from cand').fetchall())
# A: 半分以上の高さの建物までの最短距離 (30 km まで)
c.execute("""CREATE TABLE tall AS SELECT osm_id, X, Y, h_est FROM h WHERE h_est >= 30""")
c.execute("""CREATE TABLE da AS SELECT a.osm_id, min(sqrt((b.X-a.X)^2+(b.Y-a.Y)^2)) AS d_half
  FROM cand a JOIN tall b ON b.h_est >= a.h_est/2 AND abs(b.X-a.X)<30000 AND abs(b.Y-a.Y)<30000
  AND (b.X-a.X)^2+(b.Y-a.Y)^2 > 150^2 GROUP BY a.osm_id""")
# B: 周りの全建物。タグの無い建物は 6 m。セル 3 km で結合する
c.execute(f"""CREATE TABLE allb AS
  WITH p AS (SELECT osm_id, (bbox.xmin+bbox.xmax)/2 AS mx, (bbox.ymin+bbox.ymax)/2 AS my FROM '{SRC}' WHERE building IS NOT NULL),
  q AS (SELECT osm_id, mx/6378137.0*180/pi() AS lon, (2*atan(exp(my/6378137.0))-pi()/2)*180/pi() AS lat FROM p)
  SELECT q.osm_id, q.lon*111320*cos(radians(q.lat)) AS X, q.lat*110950 AS Y, coalesce(h.h_est, 6.0) AS hh
  FROM q LEFT JOIN h USING (osm_id)""")
c.execute("""CREATE TABLE allc AS SELECT X, Y, hh, floor(X/3000)::BIGINT cx, floor(Y/3000)::BIGINT cy FROM allb""")
c.execute("DROP TABLE allb")
c.execute("""CREATE TABLE cc AS SELECT a.osm_id, a.X, a.Y, floor(a.X/3000)::BIGINT+dx cx, floor(a.Y/3000)::BIGINT+dy cy
  FROM cand a, range(-1,2) t1(dx), range(-1,2) t2(dy)""")
c.execute("""CREATE TABLE nb AS SELECT cc.osm_id, sqrt((b.X-cc.X)^2+(b.Y-cc.Y)^2) AS d, b.hh FROM cc JOIN allc b USING (cx, cy)
  WHERE (b.X-cc.X)^2+(b.Y-cc.Y)^2 BETWEEN 150^2 AND 3000^2""")
c.execute("""CREATE TABLE db AS SELECT osm_id,
  quantile_cont(hh, 0.95) FILTER (d<=1000) AS p95_1km, count(*) FILTER (d<=1000) AS n_1km,
  quantile_cont(hh, 0.95) AS p95_3km, count(*) AS n_3km, max(hh) FILTER (d<=1000) AS max_1km FROM nb GROUP BY osm_id""")
c.execute(f"""COPY (SELECT cand.osm_id, name, building, levels, height, start_date, round(lon,5) lon, round(lat,5) lat, h_est,
  round(coalesce(d_half, 30000)/1000, 2) AS d_half_km, p95_1km, n_1km, p95_3km, n_3km, max_1km,
  round(h_est/greatest(p95_1km,6),1) ratio_1km, round(h_est/greatest(p95_3km,6),1) ratio_3km
  FROM cand LEFT JOIN da USING (osm_id) LEFT JOIN db USING (osm_id)) TO '{C}/isolation.parquet' (FORMAT parquet)""")
c.execute(f"COPY (SELECT * FROM '{C}/isolation.parquet' ORDER BY d_half_km DESC) TO '{OUTCSV}' (HEADER)")
for r in c.execute(f"SELECT name,building,h_est,d_half_km,ratio_1km,ratio_3km,lon,lat FROM '{C}/isolation.parquet' ORDER BY d_half_km DESC LIMIT 40").fetchall(): print(r)
