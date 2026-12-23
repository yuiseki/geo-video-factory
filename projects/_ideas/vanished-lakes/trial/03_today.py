"""消えた湖と小さくなった湖の跡地 (昔の形から、いまの水面を引いた所) の土地利用、人口、名前。再現の手順は 01_extract.py の冒頭。

- 土地利用: 国土数値情報 土地利用細分メッシュ 2021 年度 (約 100 m、CC BY 4.0)。l03b/<1次メッシュ>.zip
- 人口: 2020 年国勢調査 250 m メッシュ (T001102)。マスの面積のうち昔の形に入る割合で分ける (本命)。
  中心が入るマスだけ (center)、全部入るマスだけ (inside)、少しでも入るマス全部 (touch) を幅として出す。
- 名前: OSM の駅、バス停、学校、地名。昔の形から 3 km までで、湖の名前を含むもの。
出力: research/today.csv、標準出力
"""
import os, zipfile
from pathlib import Path
import duckdb, geopandas as gpd, numpy as np, pandas as pd, shapely
HERE = Path(__file__).resolve().parent; REPO = HERE.parents[3]
W = REPO / 'tmp/.cache/vanished-lakes'
HF = Path(os.environ.get('HF_DATA', '../../hf_data/__published')); HF = HF if HF.is_absolute() else REPO / HF
AEA = '+proj=aea +lat_1=30 +lat_2=43 +lat_0=36 +lon_0=137'
KIND = {'0100': '田', '0200': '畑など', '0500': '森林', '0600': '荒れ地と湿原', '0700': '建物', '0901': '道路', '0902': '鉄道', '1000': '工場や公園などの用地',
        '1100': '川と湖', '1400': '海浜', '1500': '海', '1600': 'ゴルフ場'}

t = gpd.read_file(W / 'lakes.gpkg'); t = t[t.cls != '残った'].copy()
STEM = {'巨椋池': {'巨椋'}, '放生津潟': {'放生津'}, '鎧潟': {'鎧郷', '鎧潟'}, '大中の湖': {'大中'}, '新沼浦': {'新沼'}, '赤麻沼': {'赤麻'}, '長都沼': {'長都'}, '仏沼': {'仏沼'}, '千波湖': {'千波'}, '印旛沼': {'印旛'},
        '浮島沼': {'浮島'}, '板倉沼': {'板倉'}, '今江潟': {'今江'}, '長井戸沼': {'長井戸'}, '八沢浦': {'八沢'}, '井田川浦': {'井田川'}, '河北潟': {'河北'}, '越名沼': {'越名'}, '大宝沼': {'大宝'}, '内浪逆浦': {'浪逆'}, '遠浅沼': {'遠浅'}, '馬追沼': {'馬追'}}
g4 = t.to_crs(6668)


def m1(b):
    return {f'{int(y * 1.5)}{int(x) - 100}' for x in (b[0], b[2]) for y in (b[1], b[3])}


use = {i: {} for i in t.index}
need = {}
for i, geo in g4.geometry.items():
    for m in m1(geo.bounds): need.setdefault(m, []).append(i)
for m, ids in sorted(need.items()):
    f = W / f'l03b/{m}.zip'
    ex = W / 'l03b/ex'; ex.mkdir(exist_ok=True); shp = ex / f'{m}.shp'
    if not shp.exists():
        with zipfile.ZipFile(f) as z:  # 中の名前の区切りが \\ の物があるので、必要な 3 つだけ名前を付け直して取り出す
            for n in z.namelist():
                if n[-4:] in ('.shx', '.dbf', '.shp'): (ex / f'{m}{n[-4:]}').write_bytes(z.read(n))
    for i in ids:
        geo = g4.geometry[i]
        d = gpd.read_file(shp, bbox=tuple(geo.bounds), encoding='cp932')
        col = [c for c in d.columns if c.startswith('L03b_002')][0]
        b = d.bounds; d = d[gpd.points_from_xy((b.minx + b.maxx) / 2, (b.miny + b.maxy) / 2).within(geo)]
        for k, n in d[col].astype(str).value_counts().items(): use[i][k] = use[i].get(k, 0) + n


def mesh(k):
    la, lo = int(k[:2]) / 1.5 + int(k[4]) / 12 + int(k[6]) / 120, int(k[2:4]) + 100 + int(k[5]) / 8 + int(k[7]) / 80
    h, w = 1 / 240, 1 / 160
    for d in k[8:]:
        d = int(d) - 1; la += h * (d // 2); lo += w * (d % 2); h /= 2; w /= 2
    return shapely.box(lo, la, lo + 2 * w, la + 2 * h)


con = duckdb.connect()
pq = HF / 'estat-census-mesh-250m-2020/data/parquet/T001102.parquet'
pre = tuple(sorted(need))
c = con.execute(f"select distinct KEY_CODE k, try_cast(T001102001 as int) p from '{pq}' where substr(KEY_CODE,1,4) in {pre} and try_cast(T001102001 as int)>0").df()
c = c.groupby('k').p.max().reset_index()  # 測地系の違う 2 つの表が入っていても 1 マス 1 回だけにする
c = gpd.GeoDataFrame(c, geometry=[mesh(k) for k in c.k], crs=6668).to_crs(AEA)
print('250 m のマス', len(c), '人口', c.p.sum())
tree = c.sindex
pt = pd.read_parquet(W / 'osm/point.parquet'); pt = gpd.GeoDataFrame(pt, geometry=gpd.points_from_xy(pt.x, pt.y), crs=3857).to_crs(AEA)
po = pd.read_parquet(W / 'osm/poly.parquet'); po = po[po.amenity.isin(['school', 'university', 'college']) & po.name.notna()]
po = gpd.GeoDataFrame(po, geometry=shapely.from_wkb(po.way), crs=3857).to_crs(AEA)
rows = []
for i, r in t.iterrows():
    h = c.iloc[tree.query(r.geometry, predicate='intersects')]
    a = h.intersection(r.geometry).area / h.area
    u = use[i]; n = sum(u.values()); dry = n - u.get('1100', 0)
    top = sorted(((KIND.get(k, k), v) for k, v in u.items() if k != '1100'), key=lambda x: -x[1])[:4]
    key = r['name'].split('（')[0].replace('ヶ', 'ケ')
    keys = {key} | STEM.get(key, set()) | ({key[:-2]} if key.endswith('内湖') else set())
    near = r.geometry.buffer(3000); nm = set()
    for q, lab in ((pt, ''), (po, '')):
        s = q[q.within(near)]
        for x in s.itertuples():
            if any(k in x.name for k in keys):
                kind = '駅' if getattr(x, 'railway', None) else ('学校' if x.amenity else ('バス停' if getattr(x, 'highway', None) else '地名'))
                nm.add(f'{kind}:{x.name}({r.geometry.distance(x.geometry) / 1000:.1f}km)')
    rows.append(dict(name=r['name'], pref=r.pref, cls=r.cls, old=round(r.old, 2), dry_km2=round(dry * r.geometry.area / 1e6 / n, 2),
                     pop=round((a * h.p).sum()), pop_center=int(h.p[h.centroid.within(r.geometry)].sum()), pop_inside=int(h.p[a > .999].sum()), pop_touch=int(h.p.sum()),
                     use=' '.join(f'{k}{v / max(dry, 1):.0%}' for k, v in top), names=' '.join(sorted(nm)), **{'n_' + KIND.get(k, k): v for k, v in u.items()}))
d = pd.DataFrame(rows).fillna(0)
d.drop(columns=[c for c in d if c.startswith('n_')]).to_csv(HERE.parent / 'research/today.csv', index=False)
for k, s in d.groupby('cls'):
    n = s[[c for c in d if c.startswith('n_') and c != 'n_川と湖']].sum(); print(k, len(s), '人口', s['pop'].sum(), s.pop_center.sum(), s.pop_inside.sum(), s.pop_touch.sum(), '|', (n / n.sum()).sort_values(ascending=False).round(3).to_dict())
print(d[['name', 'cls', 'old', 'dry_km2', 'pop', 'pop_inside', 'pop_touch', 'use', 'names']].to_string())
