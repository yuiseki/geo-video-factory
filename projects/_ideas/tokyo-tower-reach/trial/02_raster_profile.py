"""東京タワーからの受信の強さの格子と、名前を出す場所の断面、条件を変えたときの人口。

再現の手順: 01_reach.py を先に走らせる。そのあと、リポジトリの根から
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
    python3 -I projects/_ideas/tokyo-tower-reach/trial/02_raster_profile.py
出力: tmp/.cache/tokyo-tower-reach/raster.npz、trial/out/profiles.json、trial/out/sensitivity.json
"""
import importlib.util
import json
import math
from pathlib import Path

import duckdb
import numpy as np

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('reach01', HERE / '01_reach.py')
m1 = importlib.util.module_from_spec(spec); spec.loader.exec_module(m1)

POINTS = {  # 名前: (経度, 緯度)
    '長野市湯谷': (138.2028, 36.6751), '長野駅': (138.189, 36.643), '宇都宮駅': (139.898, 36.559),
    '小田原駅': (139.156, 35.256), '茅ヶ崎駅': (139.406, 35.330), '下田駅': (138.945, 34.680),
    '熱海駅': (139.077, 35.104), '秩父駅': (139.085, 35.999), '西郷村の最遠のメッシュ': (140.057813, 37.136458),
    '甲府駅': (138.569, 35.667), '前橋駅': (139.073, 36.383), '大島町元町': (139.355, 34.750), '湘南平 (平塚中継局)': (139.290, 35.311),
    '富士見町 (長野)': (138.241, 35.912),
}


def field(L, d, erp_kw):
    """自由空間の電界 (dBuV/m) から回折損失を引いた値。地面の反射は入れない。"""
    return 106.9 + 10 * math.log10(erp_kw) - 20 * np.log10(np.maximum(d, 1000) / 1000) - L


def main():
    m1.nb.set_num_threads(3)
    g, x0, y0 = m1.mosaic()
    x, y, h, f = m1.CASES['tt300']
    res = 0.0125
    lon, lat = np.meshgrid(np.arange(137.2, 142.0, res), np.arange(37.9, 33.0, -res))
    d, m, L, gr, _ = m1.reach(g, x0, y0, x, y, h, f, lon.ravel(), lat.ravel(), 10.0)
    np.savez_compressed(m1.OUT / 'raster.npz', lon=lon, lat=lat, d=d.reshape(lon.shape), m=m.reshape(lon.shape),
                        L=L.reshape(lon.shape), g=gr.reshape(lon.shape))
    out = {}
    for name, (plo, pla) in POINTS.items():
        # 周り 2 km で最も有利な点も調べる (屋根や裏山を選べる受信者に近い)
        ox, oy = np.meshgrid(np.linspace(-0.022, 0.022, 33), np.linspace(-0.018, 0.018, 33))
        lo = np.concatenate([[plo], plo + ox.ravel()]); la = np.concatenate([[pla], pla + oy.ravel()])
        d, m, L, gr, ob = m1.reach(g, x0, y0, x, y, h, f, lo, la, 10.0)
        e = field(L, d, 240)
        b = int(np.argmax(e))
        t = ob[0] / d[0]
        out[name] = dict(km=round(d[0] / 1000, 1), ground=round(gr[0]), margin_m=round(m[0]), loss_db=round(L[0], 1), e_dbuv=round(float(e[0]), 1),
                         obstacle_km=round(ob[0] / 1000, 1), obstacle=[round(x + (plo - x) * t, 3), round(y + (pla - y) * t, 3)],
                         best2km=dict(lon=round(lo[b], 4), lat=round(la[b], 4), ground=round(gr[b]), margin_m=round(m[b]), e_dbuv=round(float(e[b]), 1)))
        n = 600
        ts = np.linspace(0, 1, n)
        out[name]['profile_m'] = [round(float(m1.height(g, x0, y0, x + (plo - x) * s, y + (pla - y) * s))) for s in ts]
        print(name, {k: v for k, v in out[name].items() if k != 'profile_m'}, flush=True)
    (HERE / 'out').mkdir(exist_ok=True)
    (HERE / 'out' / 'profiles.json').write_text('{\n' + ',\n'.join(f'{json.dumps(k, ensure_ascii=False)}: {json.dumps(v, ensure_ascii=False)}' for k, v in out.items()) + '\n}\n')
    # 条件を変える。01 の main とちがい、市区町村は要らないので人口だけ数える
    c = duckdb.connect(); c.execute('set threads=2')
    df = c.sql(f"select lon, lat, pop from '{m1.OUT}/mesh_reach.parquet' where d_tt300 < 200000").df()
    lo = df.lon.to_numpy(); la = df.lat.to_numpy(); p = df['pop'].to_numpy()
    sens = {}
    for name, hrx in [('受信 4 m', 4.0), ('受信 20 m', 20.0)]:
        _, m, _, _, _ = m1.reach(g, x0, y0, x, y, h, f, lo, la, hrx)
        sens[name] = int(p[m >= 0].sum()); print(name, sens[name], flush=True)
    # 地球の半径の倍率は numba の定数なので、読み直して変える
    src = (HERE / '01_reach.py').read_text()
    for name, k in [('半径 1 倍 (曲がりなし)', '1.0'), ('半径 1.6 倍 (曲がりが強い日)', '1.6')]:
        ns = {'__name__': 'x', '__file__': str(HERE / '01_reach.py')}
        exec(compile(src.replace('6371000.0 * 4 / 3', f'6371000.0 * {k}'), 'reach', 'exec'), ns)
        ns['nb'].set_num_threads(3)
        _, m, _, _, _ = ns['reach'](g, x0, y0, x, y, h, f, lo, la, 10.0)
        sens[name] = int(p[m >= 0].sum()); print(name, sens[name], flush=True)
    (HERE / 'out' / 'sensitivity.json').write_text(json.dumps(sens, ensure_ascii=False, indent=1) + '\n')
    print('== done ==')


if __name__ == '__main__':
    main()
