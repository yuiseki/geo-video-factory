"""Municipalities and prefectures split between seas, where each prefectural capital's rain goes, and Nagano's rivers.

Data:   watershed.py の出力、jp-admin-2026-09 の municipalities.parquet (政令市は市全体の行 = ward が空の行)、
        国勢調査 2020 の 1 km メッシュ T001100。
Method: 日本全体の 3 次メッシュ (約 1 km) の中心を作り、lookup で海を引く (陸だけ残す)。中心が入る市区町村を
        DuckDB spatial で決め、市区町村ごとに海別のメッシュ数 (= 約 km2) と人口を足す。
        県庁所在地は、その市の rep_lon/rep_lat (市役所付近の代表点) の海と出口の座標。
        長野県は、県内のメッシュの出口を 3 km 以内でまとめ、出口ごとの面積を出す (川の名前は出口の位置から人が付ける)。
Output: trial/out/munis.json と標準出力
Usage:  systemd-run ... uv run --no-project --with 'duckdb>=1.5.5' --with numpy --with matplotlib python -I munis.py
"""
import json
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from lookup import load_all, lookup, SIDE  # noqa: E402
from seas import NAMES  # noqa: E402
from sea_totals import load_census  # noqa: E402
from basins import hav  # noqa: E402

MUNI = '/sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/municipalities.parquet'
CAPITALS = ['札幌市', '青森市', '盛岡市', '仙台市', '秋田市', '山形市', '福島市', '水戸市', '宇都宮市', '前橋市', 'さいたま市',
            '千葉市', '新宿区', '横浜市', '新潟市', '富山市', '金沢市', '福井市', '甲府市', '長野市', '岐阜市', '静岡市', '名古屋市',
            '津市', '大津市', '京都市', '大阪市', '神戸市', '奈良市', '和歌山市', '鳥取市', '松江市', '岡山市', '広島市', '山口市',
            '徳島市', '高松市', '松山市', '高知市', '福岡市', '佐賀市', '長崎市', '熊本市', '大分市', '宮崎市', '鹿児島市', '那覇市']


def mesh_grid():
    lats = np.arange(24.0, 45.75, 1 / 120) + 1 / 240
    lons = np.arange(122.5, 149.0, 1 / 80) + 1 / 160
    LON, LAT = np.meshgrid(lons, lats)
    return LON.ravel(), LAT.ravel()


def code_of(lon, lat):
    p = np.floor(lat * 1.5).astype(np.int64)
    u = np.floor(lon - 100).astype(np.int64)
    q = np.floor((lat * 1.5 - p) * 8).astype(np.int64)
    r = np.floor((lon - 100 - u) * 8).astype(np.int64)
    s = np.floor(((lat * 1.5 - p) * 8 - q) * 10).astype(np.int64)
    t = np.floor(((lon - 100 - u) * 8 - r) * 10).astype(np.int64)
    return p * 1000000 + u * 10000 + q * 1000 + r * 100 + s * 10 + t


def main():
    import duckdb
    regions = load_all()
    lon, lat = mesh_grid()
    sea, outlet, names, _, _ = lookup(regions, lon, lat)
    land = sea > 0
    lon, lat, sea, outlet, names = lon[land], lat[land], sea[land], outlet[land], names[land]
    codes = code_of(lon, lat)
    # outlet coordinates
    olon = np.zeros(len(lon))
    olat = np.zeros(len(lon))
    for name, reg in regions.items():
        m = names == name
        olon[m] = reg.coast_lon[outlet[m] - 1]
        olat[m] = reg.coast_lat[outlet[m] - 1]
    ccode, cpref, cpop = load_census()
    popmap = dict(zip(ccode.tolist(), cpop.tolist()))
    pop = np.array([popmap.get(int(c), 0) for c in codes])
    print('grid land meshes', len(lon), 'population matched', pop.sum(), 'of', cpop.sum())

    con = duckdb.connect()
    con.execute('install spatial; load spatial')
    con.execute('create table pts as select * from (select unnest(?) as i, unnest(?) as lon, unnest(?) as lat)',
                [list(range(len(lon))), lon.tolist(), lat.tolist()])
    con.execute(f"""create table mu as select code5, pref, coalesce(county,'') as county, city, name, rep_lon, rep_lat,
                    geometry as g, bbox from '{MUNI}' where ward is null or ward = ''""")
    rows = con.execute("""select p.i, m.code5 from pts p join mu m
                          on p.lon between m.bbox.xmin and m.bbox.xmax and p.lat between m.bbox.ymin and m.bbox.ymax
                          and ST_Contains(m.g, ST_Point(p.lon, p.lat))""").fetchall()
    mcode = np.array([''] * len(lon), dtype=object)
    for i, c in rows:
        mcode[i] = c
    meta = {r[0]: r[1:] for r in con.execute('select code5, pref, county, city, name, rep_lon, rep_lat from mu').fetchall()}
    side = np.array([SIDE[int(s)] for s in sea])

    munis = []
    for c in sorted(set(mcode) - {''}):
        m = mcode == c
        a = {NAMES[k]: int((m & (sea == k)).sum()) for k in NAMES if (m & (sea == k)).any()}
        p = {NAMES[k]: int(pop[m & (sea == k)].sum()) for k in NAMES if (m & (sea == k)).any()}
        aA, aB = int((m & (side == 'A')).sum()), int((m & (side == 'B')).sum())
        pA, pB = int(pop[m & (side == 'A')].sum()), int(pop[m & (side == 'B')].sum())
        munis.append({'code5': c, 'pref': meta[c][0], 'name': meta[c][3], 'area_by_sea': a, 'pop_by_sea': p,
                      'area_A': aA, 'area_B': aB, 'pop_A': pA, 'pop_B': pB})
    split = [x for x in munis if min(x['area_A'], x['area_B']) >= 1]
    split_pop = [x for x in munis if min(x['pop_A'], x['pop_B']) >= 100]
    balanced = sorted(split_pop, key=lambda x: -min(x['pop_A'], x['pop_B']) / max(x['pop_A'] + x['pop_B'], 1))[:20]
    biggest_minor = sorted(split_pop, key=lambda x: -min(x['pop_A'], x['pop_B']))[:20]
    multi_sea = [x for x in munis if len(x['area_by_sea']) >= 3]

    caps = []
    for name in CAPITALS:
        hit = [k for k, v in meta.items() if v[3] == name or v[3] + v[2] == name]
        if name == '新宿区':
            r = con.execute(f"select rep_lon, rep_lat from '{MUNI}' where name = '新宿区'").fetchone()
            rl, rt = r
        else:
            rl, rt = meta[hit[0]][4], meta[hit[0]][5]
        s, o, n, _, _ = lookup(regions, np.array([rl]), np.array([rt]))
        reg = regions[n[0]]
        caps.append({'city': name, 'sea': NAMES.get(int(s[0]), '?'),
                     'outlet': [round(float(reg.coast_lon[o[0] - 1]), 3), round(float(reg.coast_lat[o[0] - 1]), 3)],
                     'straight_km_to_outlet': round(float(hav(rl, rt, reg.coast_lon[o[0] - 1], reg.coast_lat[o[0] - 1])), 1)})

    # Nagano: outlets grouped within 3 km
    nag = np.array([meta.get(c, ('',))[0] == '長野県' for c in mcode])
    groups = []
    ol, ot, ss = olon[nag], olat[nag], sea[nag]
    left = np.ones(len(ol), bool)
    while left.any():
        # seed = most common outlet among the remaining
        rem = np.nonzero(left)[0]
        key = np.round(ol[rem], 2) * 1000 + np.round(ot[rem], 2)
        u, cnt = np.unique(key, return_counts=True)
        seed = rem[np.nonzero(key == u[np.argmax(cnt)])[0][0]]
        g = left & (hav(ol, ot, ol[seed], ot[seed]) < 3)
        groups.append({'outlet': [round(float(ol[seed]), 3), round(float(ot[seed]), 3)], 'sea': NAMES[int(ss[seed])],
                       'nagano_km2': int(g.sum())})
        left &= ~g
    res = {'n_munis': len(munis), 'n_split_area': len(split), 'n_split_pop100': len(split_pop),
           'balanced_split': balanced, 'biggest_minor_side': biggest_minor, 'three_or_more_seas': multi_sea,
           'capitals': caps, 'nagano_outlets': groups,
           'pref_area_by_sea': {}}
    for pf in sorted({v[0] for v in meta.values()}):
        m = np.array([meta.get(c, ('',))[0] == pf for c in mcode])
        res['pref_area_by_sea'][pf] = {NAMES[k]: int((m & (sea == k)).sum()) for k in NAMES if (m & (sea == k)).any()}
    (HERE / 'out/munis.json').write_text(json.dumps(res, ensure_ascii=False, indent=1))
    print('munis', len(munis), 'split by area', len(split), 'split with >=100 people each side', len(split_pop))
    for x in balanced[:12]:
        print(' balanced', x['pref'], x['name'], 'pop A/B', x['pop_A'], x['pop_B'], 'area A/B', x['area_A'], x['area_B'])
    for x in biggest_minor[:12]:
        print(' minor', x['pref'], x['name'], 'pop A/B', x['pop_A'], x['pop_B'])
    for x in multi_sea:
        print(' 3seas', x['pref'], x['name'], x['area_by_sea'], x['pop_by_sea'])
    for c in caps:
        print(' cap', c)
    for g in groups[:15]:
        print(' nagano', g)
    for pf in ('長野県', '岐阜県', '群馬県', '滋賀県', '奈良県', '栃木県', '埼玉県', '山梨県', '岩手県', '福島県', '広島県', '熊本県', '宮崎県'):
        print(' pref', pf, res['pref_area_by_sea'].get(pf))


if __name__ == '__main__':
    main()
