"""Compare the PLATEAU footprint and floor totals per ward with Tokyo's land-use survey (令和 3 年, 区部).

Official per ward: 土地利用面積 (ha, 表-1), gross building coverage (%) and gross floor-area ratio (%), from
東京の土地利用 令和3年東京都区部「Ⅱ 計量・解析」 (https://www.toshiseibi.metro.tokyo.lg.jp/seisaku/tochi_c/tochi_kekka_r3.html).
Official footprint = area x gross coverage; official floor = area x gross FAR.

Usage: python -I compare_official.py <floor_summary.json>   (the output of floor_area.py)
"""
import json
import sys

# code: (name, land-use area ha, gross coverage %, gross FAR %)
OFFICIAL = {
    '13101': ('千代田区', 1136.2, 27.9, 292.9), '13102': ('中央区', 1045.4, 28.6, 295.7),
    '13103': ('港区', 2098.5, 30.5, 263.8), '13104': ('新宿区', 1828.5, 37.8, 200.0),
    '13105': ('文京区', 1138.3, 38.6, 177.0), '13106': ('台東区', 1007.8, 37.2, 171.6),
    '13107': ('墨田区', 1371.1, 33.7, 147.8), '13108': ('江東区', 4482.5, 21.8, 106.5),
    '13109': ('品川区', 2344.0, 30.4, 138.8), '13110': ('目黒区', 1475.9, 39.1, 126.0),
    '13111': ('大田区', 6315.6, 25.0, 78.5), '13112': ('世田谷区', 5808.0, 33.6, 93.5),
    '13113': ('渋谷区', 1511.5, 36.0, 175.4), '13114': ('中野区', 1557.5, 39.9, 120.6),
    '13115': ('杉並区', 3390.0, 36.4, 94.6), '13116': ('豊島区', 1298.4, 39.9, 161.5),
    '13117': ('北区', 2056.6, 29.1, 103.7), '13118': ('荒川区', 1024.2, 34.2, 124.6),
    '13119': ('板橋区', 3213.9, 31.9, 103.2), '13120': ('練馬区', 4818.5, 31.6, 83.9),
    '13121': ('足立区', 5320.1, 26.6, 77.1), '13122': ('葛飾区', 3480.8, 27.4, 73.0),
    '13123': ('江戸川区', 4865.0, 25.6, 80.3),
}
WARDS_TOTAL = (62876.2, 30.4, 116.3)


def main(path):
    s = json.load(open(path))
    tf = tl = of = ol = 0.0
    for code, (name, ha, cov, far) in OFFICIAL.items():
        w = s['by_ward'].get(code)
        if not w:
            continue
        off_fp, off_fl = ha * cov / 100 / 100, ha * far / 100 / 100  # km2
        p_fp, p_fl = w['footprint_m2'] / 1e6, w['floor_m2'] / 1e6
        tf += p_fp
        tl += p_fl
        of += off_fp
        ol += off_fl
        print(f'{name}\tfootprint {p_fp:.2f} / {off_fp:.2f} km2 = {p_fp / off_fp:.2f}\tfloor {p_fl:.2f} / {off_fl:.2f} km2 = {p_fl / off_fl:.2f}')
    print(f'wards present\tfootprint {tf:.1f} / {of:.1f} = {tf / of:.3f}\tfloor {tl:.1f} / {ol:.1f} = {tl / ol:.3f}')
    ha, cov, far = WARDS_TOTAL
    print(f'official 23 wards: footprint {ha * cov / 1e4:.1f} km2, floor {ha * far / 1e4:.1f} km2')


if __name__ == '__main__':
    main(sys.argv[1])
