"""もしも、中村川の上の首都高 (神奈川3号狩場線) を川の横へずらしたら、いまの建物に何軒当たるか。仮の計算。

再現の手順は 01_osm.py の冒頭。引数は planet_osm_*.parquet のフォルダ。
川の上の区間 (両方向) の線を、川と直角に 30 m から 100 m までずらし、幅 18 m (4 車線) の帯に触れる建物を数える。
建物は、いまの OpenStreetMap。造った当時の建物ではない。学校や寺も 1 軒と数える。
比べるために、ずらさない場合 (川の上のまま) も同じ方法で数える。
出力: research/what-if.csv
"""
import importlib.util
import sys
from pathlib import Path

import duckdb
import pandas as pd
import shapely

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('m', HERE / '02_measure.py')
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
P = pd.read_parquet(m.CACHE / 'points.parquet')
q = P[(P.route == '首都高速神奈川3号狩場線') & (P.kind == '川の上') & (P.rname == '中村川')]
one = max((d for _, d in q.groupby('line')), key=len).sort_values('at')
ln = shapely.LineString(one[['x', 'y']].values).simplify(3)
b = shapely.bounds(m.proj('東京圏', True)(ln.buffer(200)))
con = duckdb.connect()
con.execute("set memory_limit='2GB'; set threads=2")
B = con.execute(f"""select osm_id, building, name, way from '{sys.argv[1]}/planet_osm_polygon.parquet' where building is not null
  and building not in ('roof','no') and bbox.xmax>{b[0]} and bbox.xmin<{b[2]} and bbox.ymax>{b[1]} and bbox.ymin<{b[3]}""").df()
g = m.proj('東京圏')(m.geoms(B.way))
g, B = g[shapely.area(g) >= 20], B[shapely.area(g) >= 20]
print('線の長さ', round(ln.length), 'm、まわり 200 m の建物', len(g), '建物が地面を占める割合',
      round(shapely.area(shapely.intersection(shapely.unary_union(g), ln.buffer(100))) / ln.buffer(100).area, 3))
R = []
for off in (0, 30, 40, 50, 60, 70, 80, 90, 100):
    for s in ((1, -1) if off else (1,)):
        c = shapely.offset_curve(ln, off * s, join_style='mitre', mitre_limit=2) if off else ln
        hit = shapely.intersects(g, c.buffer(9, cap_style='flat'))
        R.append(dict(ずらす=off * s, 側='川の上' if not off else '北' if c.centroid.y > ln.centroid.y else '南', 長さ=round(c.length), 建物=int(hit.sum())))
R = pd.DataFrame(R)
R.to_csv(HERE.parent / 'research/what-if.csv', index=False)
print(R.to_string(index=False))
print('ずらした場合の幅', R[R.ずらす != 0].建物.min(), '〜', R[R.ずらす != 0].建物.max(), '中央値', R[R.ずらす != 0].建物.median())
