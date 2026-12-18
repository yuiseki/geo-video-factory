"""PLATEAU の建物の頂部の標高を、空港の制限表面 (ceiling.py) と比べる。

データ: plateau_tops.py が書いた REPO/tmp/.cache/invisible-ceiling/bldg/<prefix>_*.parquet
方法: 頂部の標高 top = zmin (LOD1 の底面の標高, T.P.) + bldg:measuredHeight (計測高さ = 地盤から最も高い部分まで)。
      measuredHeight が無いときは zmax。天井 = ceiling_tp。余裕 margin = 天井 - top。
      標点からの距離 250 m ごとに、高さ 20 m 以上の建物の頂部の 99 パーセンタイルと最大を、天井と並べる。
      天井を 1 m 以上超える建物を、特例承認・データの誤り・標高の差の候補として書き出す。
使い方: python3 analyze.py RJFF fukuoka   (out/ に CSV と PNG、標準出力に要約)
"""
from __future__ import annotations
import sys, glob
from pathlib import Path
import numpy as np, pandas as pd
sys.path.insert(0, str(Path(__file__).parent))
from ceiling import AIRPORTS, ceiling_tp, distance_m

CACHE = Path(__file__).resolve().parents[6] / 'tmp/.cache/invisible-ceiling/bldg'
OUT = Path(__file__).parent / 'out'


def load(prefix):
    files = [f for f in sorted(glob.glob(str(CACHE / f'{prefix}_*.parquet'))) if Path(f).stat().st_size > 100]   # 5 バイトの印は取得を飛ばした区
    df = pd.concat([pd.read_parquet(f) for f in files]).drop_duplicates('gml_id')
    df['top'] = np.where(df.measured_height.notna(), df.zmin + df.measured_height, df.zmax)
    df['h'] = df.top - df.zmin
    return df


def main():
    code, prefix = sys.argv[1], sys.argv[2]
    ap = AIRPORTS[code]
    df = load(prefix)
    c, s = ceiling_tp(ap, df.lon.values, df.lat.values)
    df['ceiling'] = c; df['surface'] = s; df['dist'] = distance_m(ap, df.lon.values, df.lat.values)
    df['margin'] = df.ceiling - df.top
    df = df[np.isfinite(df.ceiling)]
    OUT.mkdir(exist_ok=True)
    print(f'{ap["name"]}: 天井の下の建物 {len(df)} 棟')
    tall = df[(df.h >= 20) & (df.zmin < df.ceiling)]
    print(f'高さ 20 m 以上: {len(tall)} 棟。余裕 (天井 - 頂部) の分布 (m):')
    print(tall.margin.describe(percentiles=[.01, .05, .1, .25, .5]).round(1).to_string())
    for lo, hi in [(-1e9, -1), (-1, 0), (0, 3), (3, 6), (6, 10), (10, 20), (20, 1e9)]:
        n = ((tall.margin >= lo) & (tall.margin < hi)).sum()
        print(f'  余裕 {lo:>6.0f}..{hi:<6.0f}: {n} 棟')
    df['kind'] = np.where(df.margin >= -1, '天井の下', np.where(df.zmin >= df.ceiling - 1, '地面が天井より上 (地形)', '建物が天井を突き抜け'))
    print(df[df.margin < -1].kind.value_counts().to_string())
    over = df[(df.margin < -1) & (df.kind == '建物が天井を突き抜け')].sort_values('margin')
    over[['building_id', 'lat', 'lon', 'zmin', 'measured_height', 'top', 'ceiling', 'margin', 'surface', 'dist', 'storeys', 'usage', 'year']].to_csv(OUT / f'{prefix}_over_ceiling.csv', index=False)
    print(f'建物そのものが天井を 1 m 以上超える: {len(over)} 棟 (上位 15)')
    print(over.head(15)[['lat', 'lon', 'measured_height', 'top', 'ceiling', 'margin', 'surface', 'storeys', 'usage']].round(1).to_string())
    # 距離ごとの断面
    bins = np.arange(0, 24001, 250)
    df['bin'] = pd.cut(df.dist, bins, labels=bins[:-1])
    g = df[(df.h >= 20) & (df.zmin < df.ceiling - 1)].groupby('bin', observed=True).agg(n=('top', 'size'), top99=('top', lambda v: np.percentile(v, 99)), topmax=('top', 'max'),
                                                         ceil_min=('ceiling', 'min'), ceil_med=('ceiling', 'median'))
    g.to_csv(OUT / f'{prefix}_profile.csv')
    df[['building_id', 'lat', 'lon', 'zmin', 'measured_height', 'top', 'ceiling', 'margin', 'surface', 'dist', 'storeys', 'usage', 'year', 'kind']].to_parquet(
        CACHE.parent / f'{prefix}_margin.parquet')
    print(g.head(60).round(1).to_string())


if __name__ == '__main__':
    main()
