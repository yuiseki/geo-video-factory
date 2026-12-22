"""Gradient breakdown, Minetti-equivalent flat distance and record paces for each Hakone Ekiden leg.

データ: REPO/tmp/.cache/hakone-ekiden-terrain/profile.parquet (profile.py の出力、20 m ごと、100 m 移動平均の標高)
      区間記録は二次資料 (spocale の一覧、2026 年大会後) の値を下の RECORDS に写したもの。公式で照合すること。
方法:
  - 勾配 i は 200 m 窓 (前後 100 m) の差分。勾配の帯ごとの距離の割合を出す。
  - Minetti et al. 2002 (J Appl Physiol 93:1039) の走行のエネルギーコストの式
    Cr(i) = 155.4 i^5 - 30.4 i^4 - 43.3 i^3 + 46.3 i^2 + 19.5 i + 3.6 [J/kg/m] を 20 m ごとに足し、
    平地 (3.6) で割って「平地に換算した距離」を出す。式はトレッドミルの一定勾配で測ったもので、レースの速度の予測ではない。
  - 5 区の 1 km ごとの標高と勾配、6 区 (逆向き) も同じ。
  - 区間記録の 1 km あたりのペースと、換算距離で割ったペース。
使い方: systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
        uv run --no-project --with numpy --with pyarrow python -I analyze.py
"""
from pathlib import Path
import numpy as np, pyarrow.parquet as pq

HERE = Path(__file__).resolve().parent
CACHE = next(p for p in HERE.parents if (p / 'AGENTS.md').exists()) / 'tmp/.cache/hakone-ekiden-terrain'
OFFICIAL = {1: 21.3, 2: 23.1, 3: 21.4, 4: 20.9, 5: 20.8, 6: 20.8, 7: 21.3, 8: 21.4, 9: 23.1, 10: 23.0}
RECORDS = {1: '1:00:28', 2: '1:05:09', 3: '59:25', 4: '1:00:00', 5: '1:07:16', 6: '56:47', 7: '1:00:43', 8: '1:03:45', 9: '1:07:15', 10: '1:07:31'}


def cr(i):
    return 155.4 * i**5 - 30.4 * i**4 - 43.3 * i**3 + 46.3 * i**2 + 19.5 * i + 3.6


def sec(t):
    p = [int(x) for x in t.split(':')]
    return p[0] * 3600 + p[1] * 60 + p[2] if len(p) == 3 else p[0] * 60 + p[1]


def pace(s_per_km):
    return f'{int(s_per_km // 60)}:{s_per_km % 60:04.1f}'


def main():
    t = pq.read_table(CACHE / 'profile.parquet').to_pydict()
    s, z, leg = np.array(t['cum_m']), np.array(t['z']), np.array(t['leg'])
    g = np.gradient(z, s)  # local
    k = 5
    g200 = np.full_like(z, np.nan); g200[k:-k] = (z[2 * k:] - z[:-2 * k]) / (s[2 * k:] - s[:-2 * k])
    g200 = np.where(np.isnan(g200), g, g200)
    legs = {}
    for L in range(1, 6):
        m = leg == L
        legs[L] = (s[m] - s[m][0], z[m], g200[m])
    s5, z5, g5 = legs[5]
    legs[6] = (s5[-1] - s5[::-1], z5[::-1], -g5[::-1])
    for L, src in ((7, 4), (8, 3), (9, 2)):
        a, b, c = legs[src]; legs[L] = (a[-1] - a[::-1], b[::-1], -c[::-1])
    legs[10] = legs[1]  # 日本橋の回り道 (+1.7 km) は平地。標高は 1 区とほぼ同じとみなす
    print('== 勾配の帯ごとの距離の割合と、Minetti の式で平地に換算した距離 ==')
    eq = {}
    for L in range(1, 11):
        a, b, c = legs[L]
        n = len(c)
        bands = [(-1, -0.05), (-0.05, -0.02), (-0.02, 0.02), (0.02, 0.05), (0.05, 0.08), (0.08, 1)]
        share = [((c >= lo) & (c < hi)).sum() / n * 100 for lo, hi in bands]
        e = (cr(np.clip(c, -0.45, 0.45)) * 20).sum() / 3.6 / 1000
        e_scaled = e * OFFICIAL[L] / (n * 20 / 1000)
        eq[L] = e_scaled
        rp = sec(RECORDS[L]) / OFFICIAL[L]
        print(f'leg {L:>2}: {OFFICIAL[L]:4.1f} km  <-5% {share[0]:4.1f}  -5~-2 {share[1]:4.1f}  flat {share[2]:4.1f}  2~5 {share[3]:4.1f}  5~8 {share[4]:4.1f}  >8% {share[5]:4.1f}  '
              f'flat-equiv {e_scaled:5.1f} km ({e_scaled/OFFICIAL[L]*100:5.1f}%)  record {RECORDS[L]} = {pace(rp)}/km  per equiv km {pace(sec(RECORDS[L])/e_scaled)}')
    print('\n== 5 区の 1 km ごと (km, 標高, その 1 km の勾配) ==')
    for km in range(0, 21):
        i = np.searchsorted(s5, km * 1000); j = min(np.searchsorted(s5, (km + 1) * 1000), len(s5) - 1)
        if i >= len(s5) - 1:
            break
        print(f'  {km:2d}-{km+1:2d} km  z {z5[i]:6.1f} -> {z5[j]:6.1f}  grade {(z5[j]-z5[i])/(s5[j]-s5[i])*100:+5.1f}%')
    print('\n== 往路の累積の登り ==')
    tot = 0
    for L in range(1, 6):
        b = legs[L][1]; d = np.diff(b); up = d[d > 0].sum(); tot += up
        print(f'  leg {L}: up {up:5.0f} m')
    print(f'  total up {tot:.0f} m; leg5 share {np.diff(legs[5][1]).clip(0).sum()/tot*100:.0f}% of climbing in {20.8/107.5*100:.0f}% of distance')
    print('\n== 名の付いた坂 (200 m 窓の最大と、坂全体) ==')
    for name, L, lo, hi in (('権太坂 (2 区)', 2, 13000, 16500), ('戸塚の最後の 3 km (2 区)', 2, 20000, 23100), ('遊行寺坂 (3 区)', 3, 4500, 7000),
                            ('小田原の最後 (4 区)', 4, 17000, 21000), ('湯本-宮ノ下 (5 区)', 5, 2800, 10000)):
        a, b, c = legs[L]; m = (a >= lo) & (a <= hi)
        print(f'  {name}: z {b[m].min():.0f}-{b[m].max():.0f} m, max200 {c[m].max()*100:+.1f}%, min200 {c[m].min()*100:+.1f}%')
    # 5 区のうち平均 5% 以上が続く最長の区間
    up = g5 > 0.05
    best = cur = 0
    for v in up:
        cur = cur + 1 if v else 0; best = max(best, cur)
    print(f'\n5 区で 5% 超の上りが途切れず続く最長: {best*20/1000:.2f} km;  5 区の 5% 超の合計 {up.sum()*20/1000:.1f} km')
    # 重力に逆らう仕事
    m = 60.0
    print(f'60 kg が 5 区で持ち上げる位置エネルギー (累積の登り {np.diff(z5).clip(0).sum():.0f} m): {m*9.81*np.diff(z5).clip(0).sum()/1000:.0f} kJ = {m*9.81*np.diff(z5).clip(0).sum()/4184:.0f} kcal')


if __name__ == '__main__':
    main()
