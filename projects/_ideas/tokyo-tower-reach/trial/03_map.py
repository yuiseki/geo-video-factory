"""確認用の地図 (reach_map.png) と、長野市湯谷までの断面 (profile_nagano.png)、人口の表 (summary.json)。

再現の手順: 01 と 02 のあと、リポジトリの根から
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
    python3 -I projects/_ideas/tokyo-tower-reach/trial/03_map.py --pref <jp-admin-2026-09 の prefectures.parquet>
電界の区切り: 0.5 mV/m (54 dBuV/m) は 1956 年の国会答弁の法定の値、0.1 mV/m (40 dBuV/m) は同じ答弁の「見られる」値。
電界は自由空間の値から回折損失を引いただけの試算で、地面の反射、混信、ビル、アンテナの向きを入れていない。
"""
import argparse
import importlib.util
import json
import math
from pathlib import Path

import duckdb
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import shapely
from matplotlib.patches import Patch

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('reach01', HERE / '01_reach.py')
m1 = importlib.util.module_from_spec(spec); spec.loader.exec_module(m1)
plt.rcParams['font.family'] = 'Noto Sans CJK JP'
E1 = "106.9+10*log10({erp})-20*log10(greatest({d},1000)/1000)-{L}"


def summary(c, p):
    e = E1.format(erp=240, d='d_tt300', L='L_tt300')
    q = lambda s: c.sql(s.format(p=p, e=e)).df()
    tot = q("""select sum(pop) filter (m_tt333>=0) tt333, sum(pop) filter (m_tt300>=0) tt300, sum(pop) filter (m_tt270>=0) tt270,
      sum(pop) filter (m_tt173>=0) tt173, sum(pop) filter (m_tt125>=0) tt125, sum(pop) filter (m_st600>=0) st600,
      sum(pop) filter ({e}>=54) e054, sum(pop) filter ({e}>=40) e040, max(d_tt300) filter (m_tt300>=0)/1000 far_km,
      max(d_tt300) filter ({e}>=54)/1000 far54_km from '{p}'""").iloc[0].to_dict()
    muni = q("""select pref, city, sum(pop) pop, round(sum(pop*d_tt300)/sum(pop)/1000,1) km,
      round(100*coalesce(sum(pop) filter (m_tt300>=0),0)/sum(pop),1) los, round(100*coalesce(sum(pop) filter (m_tt173>=0),0)/sum(pop),1) los173,
      round(100*coalesce(sum(pop) filter (m_st600>=0),0)/sum(pop),1) st, round(100*coalesce(sum(pop) filter ({e}>=54),0)/sum(pop),1) e54,
      round(100*coalesce(sum(pop) filter ({e}>=40),0)/sum(pop),1) e40
      from '{p}' where city is not null and d_tt300<210000 group by 1,2 having sum(pop)>=5000 order by km""")
    with open(HERE / 'out' / 'municipalities.csv', 'w') as f:
        muni.to_csv(f, index=False)
    pref = q("""select pref, sum(pop) pop, coalesce(sum(pop) filter (m_tt300>=0),0) los, coalesce(sum(pop) filter (m_tt173>=0),0) los173,
      coalesce(sum(pop) filter (m_st600>=0),0) st, coalesce(sum(pop) filter ({e}>=54),0) e54, coalesce(sum(pop) filter ({e}>=40),0) e40
      from '{p}' where pref in ('東京都','神奈川県','埼玉県','千葉県','茨城県','栃木県','群馬県','山梨県','静岡県','長野県','福島県','新潟県') group by 1 order by los desc""")
    rows = [json.dumps({k: (int(v) if isinstance(v, (float, np.floating, np.integer)) else v) for k, v in r.items()}, ensure_ascii=False) for r in pref.to_dict('records')]
    (HERE / 'out' / 'summary.json').write_text('{"total": ' + json.dumps({k: round(float(v), 1) for k, v in tot.items()}) + ',\n"pref": [\n' + ',\n'.join(rows) + '\n]}\n')
    print(json.dumps(tot, indent=1)); print(pref.to_string())
    print(muni[(muni['pop'] > 100000)].sort_values('st', ascending=False).assign(gain=lambda x: x.st - x.los, g2=lambda x: x.los - x.los173).sort_values('g2', ascending=False).head(14).to_string())


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--pref', required=True); a = ap.parse_args()
    c = duckdb.connect(); c.execute('set threads=2; load spatial')
    summary(c, m1.OUT / 'mesh_reach.parquet')
    z = np.load(m1.OUT / 'raster.npz')
    lon, lat, d, m, L, g = (z[k] for k in ('lon', 'lat', 'd', 'm', 'L', 'g'))
    e = 106.9 + 10 * math.log10(240) - 20 * np.log10(np.maximum(d, 1000) / 1000) - L
    land = g > 0
    img = np.full(lon.shape + (3,), (0.90, 0.94, 0.97))
    img[land] = (0.80, 0.80, 0.80)
    img[land & (e >= 40)] = (0.98, 0.93, 0.70)
    img[land & (e >= 54)] = (0.98, 0.76, 0.36)
    img[land & (m >= 0)] = (0.80, 0.24, 0.16)
    fig, ax = plt.subplots(figsize=(11, 12), dpi=110)
    ax.imshow(img, extent=(lon.min(), lon.max(), lat.min(), lat.max()), aspect=1 / math.cos(math.radians(35.8)), interpolation='nearest')
    for (w,) in c.execute(f"select st_aswkb(geometry) from '{a.pref}'").fetchall():
        for pg in shapely.get_parts(shapely.from_wkb(bytes(w))):
            if pg.area > 0.0005:
                x, y = pg.exterior.xy; ax.plot(x, y, lw=0.5, color='#333')
    for r in (100, 150):
        t = np.linspace(0, 2 * math.pi, 300)
        ax.plot(m1.TT[0] + r / 111.32 / math.cos(math.radians(m1.TT[1])) * np.cos(t), m1.TT[1] + r / 111.0 * np.sin(t), '--', lw=1, color='#246')
        ax.text(m1.TT[0] + 0.05, m1.TT[1] - r / 111.0 - 0.07, f'{r} km', color='#246', fontsize=11)
    for n, x, y in [('東京タワー', *m1.TT), ('長野市', 138.2028, 36.6751), ('宇都宮', 139.898, 36.559), ('前橋', 139.073, 36.383), ('小田原', 139.156, 35.256),
                    ('下田', 138.945, 34.680), ('甲府', 138.569, 35.667), ('秩父', 139.085, 35.999), ('西郷村', 140.058, 37.136), ('大島', 139.355, 34.75), ('いわき', 140.89, 37.06)]:
        ax.plot(x, y, 'o', ms=6, mfc='w', mec='k'); ax.text(x + 0.04, y + 0.03, n, fontsize=13, weight='bold')
    ax.set_xlim(137.6, 141.6); ax.set_ylim(33.6, 37.7)
    ax.legend(handles=[Patch(color=(0.80, 0.24, 0.16), label='東京タワーから見通せる'), Patch(color=(0.98, 0.76, 0.36), label='陰だが 0.5 mV/m 以上の試算'),
                       Patch(color=(0.98, 0.93, 0.70), label='陰だが 0.1 mV/m 以上の試算'), Patch(color=(0.8, 0.8, 0.8), label='それより弱い')], loc='lower right', fontsize=12)
    ax.set_title('東京タワーの見通しと、山を回り込む電波の試算 (送信 地上 300 m、受信 10 m、建物と混信は入れない)', fontsize=12)
    fig.savefig(HERE / 'out' / 'reach_map.png', bbox_inches='tight'); plt.close(fig)
    # 湯谷までの断面。地球の丸み (4/3 倍の半径) を持ち上げて描く
    P = json.loads((HERE / 'out' / 'profiles.json').read_text())['長野市湯谷']
    h = np.array(P['profile_m'], float); D = P['km']; x = np.linspace(0, D, h.size)
    bulge = x * (D - x) / (2 * m1.RE / 1000) * 1000
    fig, ax = plt.subplots(figsize=(14, 4.6), dpi=110)
    ax.fill_between(x, bulge, h + bulge, color='#8a7a5c'); ax.fill_between(x, 0, bulge, color='#c9d8e2')
    ax.plot([0, D], [318, h[-1] + 10], '--', color='#c33', lw=1)
    k = int(np.argmax(((h + bulge - 318) / np.maximum(x, 1))[20:]) + 20)
    ax.plot([0, x[k], D], [318, h[k] + bulge[k], h[-1] + 10], color='#e06a10', lw=2)
    ax.text(x[k], h[k] + bulge[k] + 90, f'{x[k]:.0f} km 四阿山の山頂の近く', ha='center', fontsize=12)
    ax.text(0, 500, '東京タワー', fontsize=12); ax.text(D, 1450, '長野市湯谷', ha='right', fontsize=12)
    ax.set_xlabel('東京タワーからの距離 (km)'); ax.set_ylabel('高さ (m、地球の丸みを足した)'); ax.set_ylim(0, 3600)
    fig.savefig(HERE / 'out' / 'profile_nagano.png', bbox_inches='tight')
    # 東京タワーより前 (千代田の塔、地上 約 170 m) から湯谷と下田を見る
    G, x0, y0 = m1.mosaic()
    for nm, lo, la in [('湯谷', 138.2028, 36.6751), ('下田', 138.945, 34.680)]:
        for tn, tx, ty, hh in [('千代田の塔 仮に海抜 200 m', 139.734, 35.684, 200.0), ('東京タワー', *m1.TT, 318.0)]:
            dd, mm, LL, _, ob = m1.reach(G, x0, y0, tx, ty, hh, 100.0, np.array([lo]), np.array([la]), 10.0)
            t = ob[0] / dd[0]
            print(nm, tn, round(dd[0] / 1000, 1), 'km loss', round(LL[0], 1), 'obstacle', round(ob[0] / 1000, 1), (round(tx + (lo - tx) * t, 3), round(ty + (la - ty) * t, 3)))
    print('== done ==')


if __name__ == '__main__':
    main()
