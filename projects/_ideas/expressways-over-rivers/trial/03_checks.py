"""02 の点の表から、文書で確かめた埋め跡、オリンピック前後、開業の時期、市区町村ごとの割合を出す。

再現の手順は 01_osm.py の冒頭。引数は planet_osm_*.parquet のフォルダ (市区町村の境に使う)。
出力: research/filled-confirmed.csv、research/periods.csv、research/by-municipality.csv
"""
import importlib.util
import sys
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
import shapely

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('m', HERE / '02_measure.py')
m = importlib.util.module_from_spec(spec)
spec.loader.exec_module(m)
P = pd.read_parquet(m.CACHE / 'points.parquet')
ll = np.zeros((len(P), 2))
for c, ix in P.groupby('city').indices.items():
    t = m.pyproj.Transformer.from_crs(m.EPSG[c], 4326, always_xy=True)
    ll[ix, 0], ll[ix, 1] = t.transform(P.x.values[ix], P.y.values[ix])
P['lon'], P['lat'] = ll.T

# 文書で、川や堀を埋めた (ふたをした、干した) と確かめた所。(路線, 名前, 種類, 緯度の範囲, 経度の範囲)。出典は findings.md
CONF = [
    ('首都高速都心環状線', '楓川と築地川', '川と堀', 35.664, 35.6845, 139.763, 139.779),
    ('首都高速7号小松川線', '竪川の東側', '川と堀', 35.690, 35.697, 139.808, 139.850),
    ('首都高速9号深川線', '油堀川', '川と堀', 35.671, 35.6785, 139.789, 139.804),
    ('首都高速6号向島線', '箱崎川', '川と堀', 35.6795, 35.685, 139.782, 139.792),
    ('首都高速神奈川1号横羽線', '派大岡川', '川と堀', 35.443, 35.448, 139.632, 139.637),
    ('首都高速4号新宿線', '玉川上水', '上水', 35.666, 35.678, 139.613, 139.652),
    ('阪神高速1号環状線', '西横堀川', '川と堀', 34.670, 34.6935, 135.496, 135.4995),
    ('阪神高速1号環状線', '難波入堀川と高津入堀川', '川と堀', 34.654, 34.6668, 135.499, 135.511),
    ('阪神高速15号堺線', '十三間堀川', '川と堀', 34.600, 34.658, 135.480, 135.488),
    ('阪神高速12号守口線', '天満堀川', '川と堀', 34.692, 34.7025, 135.508, 135.5105),
    ('阪神高速2号淀川左岸線', '正蓮寺川 (地下を走る)', '川と堀', 34.679, 34.6885, 135.439, 135.463),
    ('名古屋高速都心環状線', '江川', '川と堀', 35.150, 35.183, 136.8885, 136.8935),
    ('名古屋高速6号清須線', '江川', '川と堀', 35.170, 35.183, 136.8885, 136.8925),
    ('名古屋高速4号東海線', '江川', '川と堀', 35.145, 35.156, 136.890, 136.8945),
]
P['filled'] = ''
rows = []
for tol in (15, 30):
    q = P.copy()
    if tol != 15:
        q['odist'] = np.where(q.odist <= tol, 0, q.odist)
        q['kind'] = m.classify(q)
    cand = q.kind.str.startswith('昔の').values
    for rt, nm, ty, a0, a1, o0, o1 in CONF:
        k = cand & (q.route == rt) & q.lat.between(a0, a1) & q.lon.between(o0, o1)
        if tol == 15:
            P.loc[k, 'filled'] = ty
        rows.append(dict(city=q.city[q.route == rt].iloc[0], route=rt, name=nm, type=ty, tol=tol, km=q.w[k].sum() / 1000))
F = pd.DataFrame(rows).pivot_table(index=['city', 'route', 'name', 'type'], columns='tol', values='km', sort=False).round(2)
F.to_csv(HERE.parent / 'research/filled-confirmed.csv')
print(F.to_string())
print(F.groupby(['city', 'type']).sum().to_string())
P['cls'] = np.where(P.kind == '川の上', '川の上', np.where(P.filled == '川と堀', '埋めた跡', np.where(P.kind == '川の横', '川の横', 'ほか')))
P.to_parquet(m.CACHE / 'points2.parquet')


def share(q, key):
    t = q.pivot_table(index=key, columns='cls', values='w', aggfunc='sum', fill_value=0, sort=False) / 1000
    t = t.reindex(columns=['川の上', '埋めた跡', '川の横', 'ほか'], fill_value=0)
    t.insert(0, '全長', t.sum(axis=1))
    b = q[q.kind5 == '川の上'].groupby(key).w.sum() / 1000
    t['床がかかる所も'] = b.reindex(t.index).fillna(0)
    t['川の上%'] = t['川の上'] / t['全長'] * 100
    t['上と跡%'] = (t['川の上'] + t['埋めた跡']) / t['全長'] * 100
    t['上と跡と横%'] = (t['川の上'] + t['埋めた跡'] + t['川の横']) / t['全長'] * 100
    return t.round(1)


print(share(P, 'city').to_string())
print(share(P.assign(a='全国'), 'a').to_string())
# 1964 年 10 月のオリンピックまでに開いた首都高
r, la, lo = P.route, P.lat, P.lon
og = ((r == '首都高速1号羽田線') & (la > 35.5545) | (r == '首都高速1号上野線') & (la < 35.6895) | (r == '首都高速4号新宿線') & (lo > 139.686)
      | (r == '首都高速3号渋谷線') & (lo > 139.711)
      | (r == '首都高速都心環状線') & ~((lo < 139.7520) & (la > 35.650) & (la < 35.6645)))
# 1957 年の都の計画 (8 路線、62.5 km、うち河川 25.5 km) と同じ端から端まで (国会での説明の起点と終点にほぼ合わせた)
plan = ((r == '首都高速1号羽田線') & (la > 35.612) | r.isin(['首都高速1号上野線', '首都高速2号目黒線', '首都高速7号小松川線', '首都高速都心環状線'])
        | (r == '首都高速3号渋谷線') & (lo > 139.697) | (r == '首都高速4号新宿線') & (lo > 139.677)
        | (r == '首都高速5号池袋線') & (la < 35.735) | (r == '首都高速6号向島線') & (la < 35.722))
print(share(P[plan].assign(a='1957 年の計画と同じ範囲'), 'a').to_string())
Y = dict(zip("""首都高速1号上野線 首都高速1号羽田線 首都高速都心環状線 首都高速2号目黒線 首都高速3号渋谷線 首都高速4号新宿線 首都高速5号池袋線
首都高速神奈川1号横羽線 阪神高速1号環状線 阪神高速11号池田線 阪神高速12号守口線 阪神高速3号神戸線 阪神高速13号東大阪線 阪神高速14号松原線
阪神高速15号堺線 阪神高速17号西大阪線 首都高速6号向島線 首都高速7号小松川線 首都高速神奈川2号三ツ沢線 阪神高速16号大阪港線 阪神高速4号湾岸線
首都高速湾岸線 首都高速中央環状線 首都高速9号深川線 首都高速神奈川3号狩場線 首都高速狩場線 首都高速6号三郷線 首都高速川口線 首都高速神奈川5号大黒線
阪神高速7号北神戸線 名古屋高速3号大高線 名古屋高速都心環状線 名古屋高速2号東山線 名古屋高速1号楠線 名古屋高速5号万場線 福岡都市高速1号香椎線
福岡都市高速環状線 福岡都市高速4号粕屋線 福岡都市高速3号空港線 北九州都市高速1号線 北九州都市高速2号線 北九州都市高速3号線 北九州都市高速4号線
広島高速1号線""".split(), [1963, 1962, 1962, 1967, 1964, 1964, 1967, 1968, 1964, 1965, 1968, 1966, 1970, 1970, 1970, 1970, 1971, 1971, 1972, 1974, 1974,
                            1976, 1982, 1980, 1984, 1984, 1985, 1987, 1989, 1985, 1979, 1985, 1986, 1988, 1986, 1980, 1983, 1982, 1989, 1980, 1980, 1980,
                            1958, 1986]))
y = P.route.map(Y).fillna(2000)
P['時期'] = np.select([y <= 1970, y <= 1990], ['1 1970年まで', '2 1971〜1990年'], '3 1991年から')
s = pd.concat([share(P[og].assign(時期='0 首都高のうち 1964年10月までに開いた区間'), '時期'),
               share(P[(P.city == '東京圏') & ~og].assign(時期='0 首都高のうち そのあとに開いた区間'), '時期'), share(P, '時期').sort_index(),
               share(P[P.city.isin(['東京圏', '大阪・神戸'])].assign(時期=lambda d: '東京と大阪だけ ' + d['時期']), '時期').sort_index()])
s.to_csv(HERE.parent / 'research/periods.csv')
print(s.to_string())
con = duckdb.connect()
con.execute("set memory_limit='2GB'; set threads=2")
A = con.execute(f"""select name, way from '{sys.argv[1]}/planet_osm_polygon.parquet' where boundary='administrative'
  and admin_level in ('7','8') and name is not null and regexp_matches(name,'[市区町村]$')""").df()
g = shapely.from_wkb([bytes(b) for b in A.way])
x = np.radians(P.lon) * 6378137
yy = 6378137 * np.arctanh(np.sin(np.radians(P.lat)))
i, j = shapely.STRtree(g).query(shapely.points(x, yy), 'within')
area = shapely.area(g)
o = np.argsort(-area[j], kind='stable')      # 小さい区を後から上書きする
P['muni'] = ''
P.loc[P.index[i[o]], 'muni'] = A.name.values[j[o]]
M = share(P[P.muni != ''], ['city', 'muni'])
M = M[M['全長'] >= 3].sort_values('上と跡%', ascending=False)
M.to_csv(HERE.parent / 'research/by-municipality.csv')
print(M.head(16).to_string())
