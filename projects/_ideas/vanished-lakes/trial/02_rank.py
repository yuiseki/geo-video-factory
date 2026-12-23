"""明治から大正の地図で 1 km2 以上だった湖と沼を、面積の順に並べ、いまの面積と比べる。再現の手順は 01_extract.py の冒頭。

数え方 (数える前に決めた):
- 下限は 1 km2。国土地理院の面積調が湖沼の表に載せる下限と同じ。人工の湖と溜池は入れない (面積調と同じ)。
- 海とつながる潟も、面積調が湖沼として扱うので入れる。川の口と海の入り江は入れない。
- 昔の形: CODH「江戸末期湖沼データセット」の面のうち、明治から大正の地図 (旧版 5 万分の 1、輯製 20 万分の 1、
  迅速図、仮製図、正式図) か、明治より後の干拓の記録で、明治にあったと分かるもの。
- 形が大きく変わっていない湖は、同データセットに面が無い。面積調のいまの値を昔の値とみなす。
- いまの面積: 面積調 (2026-07-01)。1 km2 未満で表に無い湖は、OSM の名前つきの水面と昔の形の重なり。
- 消えた: いまの水面が昔の 10 % 未満。小さくなった: 10 % 以上 50 % 未満。残った: 50 % 以上。
- 北方領土は、昔の形を確かめられないので入れない。
出力: research/lakes.csv、tmp/.cache/vanished-lakes/lakes.gpkg
"""
import re, sys
from pathlib import Path
import geopandas as gpd, pandas as pd, shapely
HERE = Path(__file__).resolve().parent
W = HERE.parents[3] / 'tmp/.cache/vanished-lakes'
AEA = '+proj=aea +lat_1=30 +lat_2=43 +lat_0=36 +lon_0=137'

# 面はあるが数えないもの (id: 理由)。手で確かめた。
SKIP = {'05002': '1804 年の地震で隆起', '05011': '1835 年に干拓が終わる', '07010': '範囲も年も不明', '31013': '明治の地図で未確認',
        '15018': '形が推定で、明治の地図は痕跡だけ', '46020': '名前も形も推定', '45017': '川の口', '41003': '川の口', '04050': '入り江、名前は仮', '04049': '松島湾の入り江',
        '12031': '名前が無い遊水地', '12035': '名前が仮', '08054': '名前が仮', '08039': '霞ヶ浦の一部', '01237': '北方領土',
        '04008': '江戸時代の溜池', '04017': '江戸時代の溜池'}
RENAME = {'10002': ('板倉沼', '群馬県')}  # 面の場所は群馬県板倉町。データの名前「野反湖」は番号の取り違えとみられる
NORTH = {'東沸湖', '得茂別湖', '年萌湖', '東ビロク湖', 'ニキショロ湖', '一菱内湖', '蘂取沼', '内保沼', '西ビロク湖', 'ケラムイ湖', 'キモンマ沼',
         'トウロ沼', 'ラウス沼', 'キモン沼', '紗那沼', 'ノトロ湖'}
ALIAS = {'長沼（登米市）': '長沼', '鳥ノ海': '鳥の海', '八郎潟': '八郎潟調整池'}
# 面が明治より前の推定になっているものは、文書の値に替える
OLD_FIX = {'福島潟': (5.40, '新潟市 潟のデジタル博物館 (1855 年の水面 540 ha)')}
NAME_NOW = {'福島潟': ['福島潟'], '蕪栗沼': ['蕪栗沼'], '神之池': ['神之池'], '菅生沼': None, '邑知潟': ['邑知潟'], '漫湖': None, '兜沼': ['兜沼'],
            '弁天沼': ['弁天沼'], '千波湖': ['千波湖'], '曾根沼': ['曽根沼']}


def gsi_table():
    rows, pref, on = [], None, False
    for l in open(W / 'docs/menseki2026.txt', encoding='utf8'):
        if re.search(r'付1\s+湖沼面積', l): on = True
        if re.search(r'付2\s+湖沼面積', l): break
        if not on: continue
        m = re.match(r'\s*\[(.+?)\]', l)
        if m: pref = m[1]; continue
        m = re.match(r'\s*※?([^\s(]+)(?:\([^)]*\))?\s+[ぁ-んー]+(?:\([^)]*\))?\s+([\d.]+)\s', l)
        if m: rows.append((pref, m[1], float(m[2])))
    return pd.DataFrame(rows, columns=['pref', 'name', 'now'])


g = gsi_table()
print('面積調の湖沼', len(g), '北方領土', g.name.isin(NORTH).sum())
g = g[~g.name.isin(NORTH)].copy(); assert len(g) == 102, len(g)

p = gpd.read_file(W / 'codh/lake_polygon.geojson').to_crs(AEA)
p['geometry'] = p.buffer(0); p['old'] = p.area / 1e6
o = pd.read_parquet(W / 'osm/poly.parquet')
o = o[(o['natural'] == 'water') | (o.waterway == 'riverbank')]
o = gpd.GeoDataFrame(o, geometry=shapely.from_wkb(o.way), crs=3857).to_crs(AEA); o['geometry'] = o.buffer(0)

rec, used, skipped = [], set(), []
for r in p[p.old >= 1].itertuples():
    name, pref = RENAME.get(r.id, (r.name, r.pref))
    if r.id in SKIP: skipped.append((name, pref, round(r.old, 2), SKIP[r.id])); continue
    q = g[g.name == ALIAS.get(name, name)]
    if name == '長沼' and pref == '千葉県': q = q[:0]  # 宮城県の長沼と同じ名前
    old, osrc = OLD_FIX.get(name, (r.old, 'CODH'))
    if len(q):
        assert len(q) == 1, name
        now, src = q.now.iloc[0], '面積調'; used.add(q.index[0])
    else:
        h = o[o.intersects(r.geometry)]
        if name in NAME_NOW and NAME_NOW[name]: h = h[h.name.isin(NAME_NOW[name])]
        elif name not in NAME_NOW: h = h[~h.water.isin(['river', 'canal', 'ditch', 'drain', 'stream', 'reservoir', 'basin', 'pond', 'wastewater', 'moat'])]
        now = shapely.union_all(h.geometry.values).intersection(r.geometry).area / 1e6; src = 'OSM'
    rec.append(dict(id=r.id, name=name, pref=pref, old=old, now=now, src=src, old_src=osrc, geometry=r.geometry))
for i, r in g[~g.index.isin(used)].iterrows():
    rec.append(dict(id='', name=r['name'], pref=r.pref, old=r.now, now=r.now, src='面積調', old_src='面積調 (形が大きく変わっていない)', geometry=None))
t = gpd.GeoDataFrame(rec, crs=AEA).sort_values('old', ascending=False).reset_index(drop=True)
t['ratio'] = t.now / t.old
t['cls'] = pd.cut(t.ratio, [-1, .1, .5, 99], labels=['消えた', '小さくなった', '残った'], right=False).astype(str)
t['rank'] = t.index + 1
print(t[t.cls != '残った'][['rank', 'name', 'pref', 'old', 'now', 'ratio', 'cls', 'src']].round(2).to_string())
print(t[(t.cls == '残った') & (t.old_src == 'CODH')][['rank', 'name', 'old', 'now', 'ratio']].round(2).to_string())
for th in (1, 2, 3, 4, 5, 10):
    s = t[t.old >= th]; print('下限', th, '全部', len(s), s.cls.value_counts().to_dict())
s = t[t.old_src != '面積調 (形が大きく変わっていない)']
print('面積の誤差で動く幅: 昔の値が 1 割小さいと消えた', ((s.old * .9 >= 1) & (s.cls == '消えた')).sum(), ' 溜池も数えると +2')
c = gpd.read_file(W / 'codh/lake_point.geojson').set_index('id')
v = t[t.cls == '消えた']
has = {i: [k for k in ('50000', '200000') if i in c.index and str(c.loc[i, k] or '').strip() not in ('', 'nan', 'None')] for i in v.id}
print('消えた湖のうち、旧 5 万に名前', sum('50000' in h for h in has.values()), '輯製 20 万に名前', sum('200000' in h for h in has.values()), 'どちらかに名前', sum(bool(h) for h in has.values()),
      'どちらにも無い', [n for i, n in zip(v.id, v.name) if not has[i]])
print('点だけで面が無く、面積調にも無い (面積が分からず、数えていない)', len(c[~c.index.isin(p.id) & ~c.name.isin(g.name)]), '点の全部', len(c))
print('合計の面積 昔', t.old.sum().round(1), 'いま', t.now.sum().round(1), '琵琶湖を除く減り', (t.old - t.now)[t.name != '琵琶湖'].sum().round(1))
print('数えなかった物'); [print('  ', *s) for s in sorted(skipped, key=lambda s: -s[2])]
t.to_file(W / 'lakes.gpkg')
f = HERE.parent / 'research/facts.csv'
out = t.drop(columns='geometry').round({'old': 2, 'now': 2, 'ratio': 3})
if f.exists(): out = out.merge(pd.read_csv(f, dtype=str), on=['name', 'pref'], how='left')
out.to_csv(HERE.parent / 'research/lakes.csv', index=False)
