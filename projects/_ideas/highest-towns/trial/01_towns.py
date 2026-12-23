"""250 m マスの人口に標高を重ね、高い所にある街と、標高ごとの人口を出す。

再現 (リポジトリの根で。HF_DATA に手元のデータセットの置き場を入れる):
  RUN="systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- uv run --no-project --managed-python -p 3.12 \
       --with duckdb --with numpy --with pandas --with pyarrow --with scipy --with shapely --with pillow --with matplotlib python -I"
  $RUN projects/_ideas/highest-towns/trial/01_towns.py
順番: 01_towns.py → 02_check.py (region、land、profile、dem) → 03_facilities.py → 04_figures.py → 05_paddies.py
先に ../../lowland-population/trial/01_g04d_to_csv.py で g04d.csv を作る。
入力: estat-census-mesh-250m-2020 の T001102、国土数値情報 G04-d (250 m マスの平均標高)、jp-admin-2026-09
決め方は 00_rules.md。
出力: tmp/.cache/highest-towns/mesh.parquet、towns.csv、research/bands.csv、research/prefectures.csv
"""
import os
from pathlib import Path

import duckdb
import numpy as np
import pandas as pd
import shapely
from scipy import ndimage

REPO = Path(__file__).resolve().parents[4]
H = os.environ['HF_DATA']
C = REPO / 'tmp/.cache/highest-towns'
RES = Path(__file__).resolve().parents[1] / 'research'
con = duckdb.connect()
con.execute("set memory_limit='2GB'; set threads=2")


def wmedian(v, w):
    o = np.argsort(v)
    c = np.cumsum(w[o])
    return v[o][np.searchsorted(c, c[-1] / 2)]


def load():
    d = con.sql(f"""
      with p as (select KEY_CODE k, sum(try_cast(T001102001 as int)) p
                 from '{H}/estat-census-mesh-250m-2020/data/parquet/T001102.parquet' group by 1)
      select p.k, p.p, g.elev_mean e, g.elev_max emax, g.elev_min emin
      from p left join read_csv('{REPO}/tmp/.cache/lowland-population/g04d.csv', all_varchar=false,
                                types={{'code10':'VARCHAR'}}) g on p.k = g.code10
      where p.p > 0""").df()
    k = d.k.str
    i = lambda a, b: k[a:b].astype(int).values
    q1, q2 = i(8, 9) - 1, i(9, 10) - 1
    d['r'] = i(0, 2) * 320 + i(4, 5) * 40 + i(6, 7) * 4 + (q1 // 2) * 2 + q2 // 2   # 南から数えた行 (7.5 秒)
    d['c'] = i(2, 4) * 320 + i(5, 6) * 40 + i(7, 8) * 4 + (q1 % 2) * 2 + q2 % 2      # 西から数えた列 (11.25 秒)
    d['lat'] = (d.r + .5) / 480
    d['lon'] = 100 + (d.c + .5) / 320
    return d


def label_muni(d):
    m = con.sql(f"select * from '{H}/jp-admin-2026-09/data/municipalities.parquet'").df()
    print(m.columns.tolist())
    m = m[m.geometry.notna()].reset_index(drop=True)
    geo = shapely.from_wkb([bytes(x) for x in m.geometry])
    t = shapely.STRtree(geo)
    pt = shapely.points(d.lon, d.lat)
    a, b = t.query(pt, predicate='within')
    s = np.full(len(d), -1)
    s[a] = b
    miss = np.where(s < 0)[0]
    s[miss] = t.nearest(pt[miss])
    return m, s


def towns(d, th, conn=np.ones((3, 3))):
    r0, c0 = d.r.min(), d.c.min()
    g = np.zeros((d.r.max() - r0 + 1, d.c.max() - c0 + 1), 'int32')
    x = d[d.p >= th]
    g[x.r - r0, x.c - c0] = 1
    lab, n = ndimage.label(g, conn)
    return pd.Series(lab[d.r - r0, d.c - c0], index=d.index)


def summarise(d, lab):
    x = d[lab > 0].assign(l=lab[lab > 0]).dropna(subset=['e'])
    out = []
    for l, q in x.groupby('l'):
        P = q.p.sum()
        if P < 1000:
            continue
        e = q.e.values
        nm = q.groupby('muni').p.sum().sort_values(ascending=False)
        top = q.loc[q.p.idxmax()]
        out.append(dict(l=l, pop=int(P), elev=wmedian(e, q.p.values), mean=np.average(e, weights=q.p), lo=e.min(), hi=e.max(),
                        km2=round(len(q) * .2313 * .3479 * np.cos(np.radians(q.lat.mean())), 1), names=' '.join(f'{a}{b}' for a, b in nm.head(3).items()),
                        lat=round(np.average(q.lat, weights=q.p), 4), lon=round(np.average(q.lon, weights=q.p), 4)))
    return pd.DataFrame(out).sort_values('elev', ascending=False)


if __name__ == '__main__':
    d = load()
    print('マス', len(d), '人口', d.p.sum(), '標高なしの人', d[d.e.isna()].p.sum())
    m, s = label_muni(d)
    d['pref'] = m.pref.values[s]
    d['muni'] = (m.pref + m.city + m.ward.fillna('')).values[s]
    d.to_parquet(C / 'mesh.parquet')

    # 標高ごとの人口
    ok = d.dropna(subset=['e'])
    T = ok.p.sum()
    print('\n== h より高い所に住む人 ==')
    for h in (10, 50, 100, 200, 300, 400, 500, 600, 700, 800, 900, 1000, 1100, 1200, 1300, 1400, 1500, 1800, 2000):
        v = ok[ok.e > h].p.sum()
        print(h, f'{v:,}', f'{v / T * 100:.3f}%')
    b = ok.assign(b=(ok.e // 50 * 50).astype(int)).groupby('b').p.agg(['sum', 'size']).rename(columns={'sum': 'people', 'size': 'cells'})
    b.to_csv(RES / 'bands.csv')
    print(b[b.index >= 300].to_string())
    g = ok.groupby('pref')
    f = pd.DataFrame({'people': g.p.sum(), 'median_m': g.apply(lambda q: round(wmedian(q.e.values, q.p.values), 1)),
                      **{f'over{h}': g.apply(lambda q, h=h: int(q[q.e > h].p.sum())) for h in (100, 300, 500, 1000)}})
    for h in (100, 300, 500, 1000):
        f[f'pct{h}'] = (f[f'over{h}'] / f.people * 100).round(2)
    f.sort_values('median_m', ascending=False).to_csv(RES / 'prefectures.csv')
    print(f.sort_values('median_m', ascending=False).head(12).to_string())
    print(f.sort_values('over1000', ascending=False).head(10)[['over1000', 'pct1000', 'over500', 'pct500']].to_string())
    print('1000 m 超の市区町村', ok[ok.e > 1000].groupby('muni').p.sum().sort_values(ascending=False).head(25).to_string())
    g = ok.groupby('muni')
    mm = pd.DataFrame({'p': g.p.sum(), 'med': g.apply(lambda q: wmedian(q.e.values, q.p.values))}).sort_values('med', ascending=False)
    print('市町村の住民の中央値\n', mm.head(20).to_string())

    # 街
    allt = []
    for tag, th in (('1000/km2', 63), ('300/km2', 19), ('4000/km2', 250)):
        t = summarise(d, towns(d, th)).assign(density=tag)
        allt.append(t)
        for n in (10000, 5000, 1000):
            print(f'\n== 密度 {tag} 人口 {n} 以上 (全国 {(t["pop"] >= n).sum()}) ==')
            print(t[t['pop'] >= n].head(20 if n == 1000 else 14)[['pop', 'elev', 'lo', 'hi', 'km2', 'names', 'lat', 'lon']].to_string(index=False))
    pd.concat(allt).to_csv(C / 'towns.csv', index=False)

    # 別の順位: h より高いマスだけで N 人以上が続く、いちばん高い h
    print('\n== h より高いマスだけで続く街 (密度 1000/km2) ==')
    for N in (10000, 5000, 1000):
        seen = []
        for h in range(1600, 300, -10):
            x = d[(d.e > h)].reset_index(drop=True)
            if x.p.sum() < N:
                continue
            l = towns(x, 63)
            s2 = x[l > 0].groupby(l[l > 0]).agg(p=('p', 'sum'), lat=('lat', 'mean'), lon=('lon', 'mean'), muni=('muni', lambda q: q.mode()[0]))
            for z in s2[s2.p >= N].itertuples():
                if all(abs(z.lat - a) + abs(z.lon - b) > .08 for a, b in seen):
                    seen.append((z.lat, z.lon))
                    print(N, len(seen), h, z.p, z.muni, round(z.lat, 3), round(z.lon, 3))
            if len(seen) >= 10:
                break
