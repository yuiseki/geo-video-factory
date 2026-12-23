"""街の確かめ直し。01_towns.py のあと、同じ RUN で動かす。

  land    標高ごとの陸の広さ、平らなマス (平均傾斜 5 度未満) の広さ、そこに住む人の密度
  profile 高い街の住民の中身 (男の割合、1 人世帯、産業)。施設の寮や駐屯地が街に見えていないかを確かめる
  dem     高い街のマスを、いまの標高タイル (03_facilities.py の tile) で測り直す
  region  地方ごとのいちばん高い街と、諏訪湖の水面の高さで起きる段
"""
import os
import sys
import zipfile
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
REPO = Path(__file__).resolve().parents[4]
C = REPO / 'tmp/.cache/highest-towns'
H = os.environ['HF_DATA'] + '/estat-census-mesh-250m-2020/data/parquet'


def slopes():
    f = C / 'slope.parquet'
    if not f.exists():
        import struct
        ks, es, ss = [], [], []
        for z in sorted((REPO / 'tmp/.cache/lowland-population/g04d_zip').glob('*.zip')):
            with zipfile.ZipFile(z) as zf:
                for n in zf.namelist():
                    if not n.lower().endswith('.dbf'):
                        continue
                    b = zf.read(n)
                    nr, hl, rl = struct.unpack('<xxxxIHH', b[:12])
                    pos, off, fl = 32, 1, {}
                    while b[pos] != 0x0D:
                        fl[b[pos:pos + 11].split(b'\0')[0].decode()] = (off, b[pos + 16])
                        off += b[pos + 16]
                        pos += 32
                    a = np.frombuffer(b, 'S1', nr * rl, hl).reshape(nr, rl)
                    col = lambda k: np.char.strip(np.ascontiguousarray(a[:, fl[k][0]:fl[k][0] + fl[k][1]]).view(f'S{fl[k][1]}').ravel().astype(str))
                    ks.append(col('G04d_001'))
                    es.append(pd.to_numeric(pd.Series(col('G04d_002')), errors='coerce').values)
                    ss.append(pd.to_numeric(pd.Series(col('G04d_010')), errors='coerce').values)
        pd.DataFrame(dict(k=np.concatenate(ks), e=np.concatenate(es), s=np.concatenate(ss))).dropna(subset=['e']).drop_duplicates('k').to_parquet(f)
    return pd.read_parquet(f)


def land():
    g = slopes()
    k = g.k.str
    r = k[0:2].astype(int) * 320 + k[4].astype(int) * 40 + k[6].astype(int) * 4
    g['km2'] = .2313 * .3479 * np.cos(np.radians(r / 480))
    g['flat'] = g.s < 5
    p = pd.read_parquet(C / 'mesh.parquet', columns=['k', 'p', 'e'])
    g = g.merge(p[['k', 'p']], on='k', how='left').fillna({'p': 0})
    print('陸 (標高のあるマス)', round(g.km2.sum()), 'km2、平ら', round(g[g.flat].km2.sum()))
    for h in (100, 300, 500, 1000, 1500):
        q = g[g.e > h]
        print(f'{h} m より上: 陸の {q.km2.sum() / g.km2.sum() * 100:.1f}%、人の {q.p.sum() / g.p.sum() * 100:.3f}%、平らな土地 {q[q.flat].km2.sum():.0f} km2 ({q[q.flat].km2.sum() / q.km2.sum() * 100:.1f}%)')
    g['b'] = pd.cut(g.e, [-100, 100, 200, 300, 400, 500, 600, 700, 800, 900, 1000, 1200, 1500, 2000, 4000])
    t = g.groupby('b', observed=True).apply(lambda q: pd.Series(dict(land=q.km2.sum(), flat=q[q.flat].km2.sum(), people=q.p.sum(), on_flat=q[q.flat].p.sum())))
    t['人/平地km2'] = t.on_flat / t.flat
    t['平地に住む%'] = t.on_flat / t.people * 100
    print(t.round(1).to_string())
    # 600 m より上の平らな土地のかたまり
    from scipy import ndimage
    q = g[(g.flat) & (g.e > 700)].copy()
    k = q.k.str
    i = lambda a, b: k[a:b].astype(int).values
    q1, q2 = i(8, 9) - 1, i(9, 10) - 1
    q['r'] = i(0, 2) * 320 + i(4, 5) * 40 + i(6, 7) * 4 + (q1 // 2) * 2 + q2 // 2
    q['c'] = i(2, 4) * 320 + i(5, 6) * 40 + i(7, 8) * 4 + (q1 % 2) * 2 + q2 % 2
    m = np.zeros((q.r.max() - q.r.min() + 1, q.c.max() - q.c.min() + 1), bool)
    m[q.r - q.r.min(), q.c - q.c.min()] = True
    lab, _ = ndimage.label(m)
    q['l'] = lab[q.r - q.r.min(), q.c - q.c.min()]
    t = q.groupby('l').agg(km2=('km2', 'sum'), people=('p', 'sum'), e=('e', 'median'), r=('r', 'mean'), c=('c', 'mean')).nlargest(18, 'km2')
    t['lat'], t['lon'] = t.r / 480, 100 + t.c / 320
    print('700 m より上の平らな土地のかたまり\n', t.drop(columns=['r', 'c']).round(3).to_string())


def profile():
    d = pd.read_parquet(C / 'mesh.parquet')
    con = duckdb.connect()
    con.execute("set memory_limit='2GB'; set threads=2")
    s = lambda t, n: f"sum(try_cast({t}{n:03d} as int))"
    a = con.sql(f"""select KEY_CODE k, {s('T001102', 2)} male, {s('T001102', 16)} a20, {s('T001102', 19)} a65, {s('T001102', 34)} hh, {s('T001102', 35)} gh, {s('T001102', 36)} h1
                    from '{H}/T001102.parquet' group by 1""").df()
    b = con.sql(f"""select KEY_CODE k, {s('T001185', 4)} wk, {s('T001185', 16)} agri, {s('T001185', 31)} mfg, {s('T001185', 58)} hotel, {s('T001185', 76)} gov
                    from '{H}/T001185.parquet' group by 1""").df()
    d = d.merge(a, on='k', how='left').merge(b, on='k', how='left')
    t = pd.read_csv(C / 'towns.csv')
    from importlib import import_module
    T = import_module('01_towns')
    for tag, th in (('1000/km2', 63), ('300/km2', 19)):
        lab = T.towns(d, th)
        top = t[(t.density == tag)].head(20)
        r = []
        for x in top.itertuples():
            q = d[lab == x.l]
            z = q[['p', 'male', 'a65', 'hh', 'gh', 'h1', 'wk', 'agri', 'mfg', 'hotel', 'gov']].sum()
            r.append(dict(name=x.names[:26], pop=x.pop, elev=x.elev, male=z.male / z.p * 100, a65=z.a65 / z.p * 100, one=z.h1 / z.gh * 100,
                          per_hh=z.p / z.hh, agri=z.agri / z.wk * 100, mfg=z.mfg / z.wk * 100, hotel=z.hotel / z.wk * 100, gov=z.gov / z.wk * 100))
        print(tag, '\n', pd.DataFrame(r).round(1).to_string(index=False))


def dem():
    from importlib import import_module
    F, T = import_module('03_facilities'), import_module('01_towns')
    d = pd.read_parquet(C / 'mesh.parquet')
    t = pd.read_csv(C / 'towns.csv')
    lab = T.towns(d, 63)
    for x in t[t.density == '1000/km2'].head(17).itertuples():
        q = d[lab == x.l]
        if len(q) > 80:
            q = q.sample(80, random_state=1)
        e = np.array([F.elev(a, b, 100) for a, b in zip(q.lat, q.lon)])
        ok = np.isfinite(e)
        print(x.names[:28], x.pop, 'G04-d', x.elev, 'いまのタイル', round(T.wmedian(e[ok], q.p.values[ok]), 1), '差の中央値', round(np.median(e[ok] - q.e.values[ok]), 1), flush=True)


def region():
    d = pd.read_parquet(C / 'mesh.parquet')
    t = pd.read_csv(C / 'towns.csv')
    t['pref'] = t.names.str.extract(r'^(北海道|東京都|京都府|大阪府|.{2,3}県)', expand=False)
    for tag in ('1000/km2', '300/km2'):
        for n in (1000, 5000):
            q = t[(t.density == tag) & (t['pop'] >= n)].drop_duplicates('pref')
            print(tag, n, '\n', q[['pref', 'elev', 'pop', 'names']].to_string(index=False))
    ok = d.dropna(subset=['e'])
    print('10 m ごと 700-900 m')
    s = ok[(ok.e >= 700) & (ok.e < 900)]
    print(s.groupby((s.e // 10 * 10).astype(int)).p.sum().to_string())
    print('750-770 m の市町村', s[(s.e >= 750) & (s.e < 770)].groupby('muni').p.sum().nlargest(6).to_dict())
    tot = ok.p.sum()
    o = ok.sort_values('e', ascending=False)
    print('上から 1%、0.1%、1 万人目の標高', [round(o.e.values[np.searchsorted(o.p.cumsum().values, v)], 1) for v in (tot * .01, tot * .001, 10000)])
    v = ok[ok.e > 1000]
    print('1000 m 超: マス', len(v), ' 長野の割合', v[v.pref == '長野県'].p.sum() / v.p.sum())
    # 1,000 m より上は、街か、散らばった集落か
    for th in (63, 19):
        print('1000 m 超で密度', th, '以上のマスに住む人', v[v.p >= th].p.sum())


if __name__ == '__main__':
    {'land': land, 'profile': profile, 'dem': dem, 'region': region}[sys.argv[1]]()
