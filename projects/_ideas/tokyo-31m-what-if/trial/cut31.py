"""What if Tokyo's 31 m (百尺) height limit had never been lifted? Floor above 31 m in the 23 wards (PLATEAU 2025).

Data: the per-ward CSVs of projects/2026/12/16/tokyo-flat-or-tall/trial/fetch_floor_attrs.py
(REPO/tmp/.cache/tokyo-flat-or-tall/floor/131xx.csv: gml_id, height_m, storeys_above, usage, roof_area_m2,
floor_factor, far_pct, bcr_pct, lon, lat). Rows are read with read_ward of tokyo-flat-or-tall/trial/floor_area.py,
which merges the parts of one survey record (same roof_area_m2, storeys and usage within 300 m) into one.

Method, per (merged) building:
  footprint a = roof_area_m2, storeys n = storeys_above (1..120) or round(h / 3.5), factor f = floor_factor
  floor = a x n x f  (the formula of Tokyo's land-use survey, as in floor_area.py)
  floor above the line L (31 m by default), three ways:
    'prop'  storeys kept = n x L / h when h > L (the building's own storey height = h / n; h is the PLATEAU
            measured height, which includes parapets and rooftop structures, so this keeps a little less)
    'k8' / 'k9' / 'k10'  storeys kept = 8 / 9 / 10 when n exceeds it (31 m = 8 storeys of 3.9 m, as the
            百尺 offices of the 1920s-60s; 9 of 3.45 m; 10 of 3.1 m, flats)
    lost = a x f x (n - kept)
  '20m_res' variant: line 20 m where the designated coverage (bcr_pct) is below 80 % (a rough proxy for the
  old 住居地域; commercial zones are 80 %), 31 m elsewhere. Proxy only: industrial zones also have 60 %.
渋谷区 (13113) has a broken roof_area_m2 in 2025. Its total floor is the survey's (as floor_area.py) and its
lost floor is estimated: the mean lost floor per tall building, by height band, of 新宿区, 港区, 目黒区 and
品川区, times the number of 渋谷区 buildings in each band (heights are fine there).

Also: the height histogram (0.5 m bins) of all buildings and of non-residential buildings in 千代田区 and
中央区; 500 m cells with the most buildings 29-33 m high (named by the nearest station of ekidata-jp);
the buildings within 60 m of a few named old buildings (6 nearest; positions approximate).
Also the storey histograms, and the lost floor ('prop') by use and height band.

Usage: python -I cut31.py <dir of ward CSVs> <floor_area.py> <station.parquet> <out_dir>
"""
import csv
import importlib.util
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

LINE = 31.0
BANDS = ((31, 45), (45, 60), (60, 100), (100, 400))
NEIGH = ('13104', '13103', '13110', '13109')
SHIBUYA = '13113'
SHIBUYA_FLOOR = 1511.5e4 * 1.754
USE = {'共同住宅': '共同住宅', '住宅': '戸建て', '店舗等併用住宅': '併用住宅', '店舗等併用共同住宅': '併用住宅',
       '作業所併用住宅': '併用住宅', '業務施設': '事務所', '商業施設': '商業', '宿泊施設': '商業',
       '商業系複合施設': '商業', '文教厚生施設': '学校・病院', '官公庁施設': '官公庁', '運輸倉庫施設': '倉庫・運輸',
       '工場': '工場'}
WARD = {'13101': '千代田区', '13102': '中央区', '13103': '港区', '13104': '新宿区', '13105': '文京区',
        '13106': '台東区', '13107': '墨田区', '13108': '江東区', '13109': '品川区', '13110': '目黒区',
        '13111': '大田区', '13112': '世田谷区', '13113': '渋谷区', '13114': '中野区', '13115': '杉並区',
        '13116': '豊島区', '13117': '北区', '13118': '荒川区', '13119': '板橋区', '13120': '練馬区',
        '13121': '足立区', '13122': '葛飾区', '13123': '江戸川区'}
# old buildings (and a few references): name -> (lon, lat), from map positions (approximate)
PROBES = {
    '明治生命館 (1934)': (139.76180, 35.67930), '日本橋三越本店': (139.77370, 35.68570),
    '髙島屋日本橋店 (1933)': (139.77330, 35.68100), '和光本館 (1932)': (139.76510, 35.67170),
    '日本銀行本店本館': (139.77180, 35.68620), '丸ビル (2002)': (139.76390, 35.68120),
    '新丸ビル (2007)': (139.76420, 35.68330), 'KITTE (JPタワー)': (139.76470, 35.67960),
    '東京海上日動ビル本館 (1974)': (139.76290, 35.67880), '霞が関ビル (1968)': (139.74970, 35.67070),
    '野村證券本社 日本橋 (1930)': (139.77490, 35.68390), '三井本館 (1929)': (139.77300, 35.68730),
}


def num(s):
    try:
        return float(s)
    except (TypeError, ValueError):
        return None


def load_read_ward(path):
    spec = importlib.util.spec_from_file_location('floor_area', path)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.read_ward


def band_of(h):
    return next((f'{a}-{b}' for a, b in BANDS if a < h <= b), None)


def main(d, floor_area_py, station_pq, out_dir):
    read_ward = load_read_ward(floor_area_py)
    out = Path(out_dir)
    out.mkdir(parents=True, exist_ok=True)
    meths = ('prop', 'k8', 'k9', 'k10', '20m_res')
    tot = defaultdict(float)
    by_ward = defaultdict(lambda: defaultdict(float))
    by_use = defaultdict(lambda: defaultdict(float))
    by_band = defaultdict(lambda: defaultdict(float))  # neighbours, for 渋谷区
    shib_band = defaultdict(float)
    hist_all = defaultdict(int)
    hist_core = defaultdict(int)
    cells = defaultdict(lambda: defaultdict(int))
    tall_points = []
    probes = {k: [] for k in PROBES}
    tower = defaultdict(float)
    st_all = defaultdict(int)
    st_core = defaultdict(int)
    use_band = defaultdict(lambda: defaultdict(float))
    for path in sorted(Path(d).glob('131*.csv')):
        code = path.stem
        for r in read_ward(path):
            h = num(r.get('height_m'))
            if h is None or not (0 < h < 1000):
                h = None
            lon, lat = num(r.get('lon')), num(r.get('lat'))
            if h is not None:
                hist_all[round(h * 2) / 2] += 1
                if code in ('13101', '13102') and r.get('usage') not in ('住宅', '共同住宅', '店舗等併用住宅',
                                                                         '店舗等併用共同住宅', '作業所併用住宅'):
                    hist_core[round(h * 2) / 2] += 1
                if lon is not None:
                    key = (int(lon / 0.00625), int(lat / (0.00416667)))  # ~ 500 m cells (1/2 of a 1 km mesh)
                    cells[key]['all'] += 1
                    if 29 <= h <= 33:
                        cells[key]['h29_33'] += 1
                    if h > LINE:
                        cells[key]['over31'] += 1
                if lon is not None:
                    for name, (px, py) in PROBES.items():
                        dd = math.hypot((lon - px) * 90.4, (lat - py) * 111.0) * 1000
                        if dd < 60:
                            probes[name].append((round(dd), h, r.get('storeys_above'), r.get('usage')))
            a = num(r.get('roof_area_m2'))
            has_a = a is not None and 0 < a < 1e6
            st = num(r.get('storeys_above'))
            n = st if (st is not None and 1 <= st <= 120) else (max(1, round(h / 3.5)) if h else 1)
            fac = num(r.get('floor_factor'))
            if fac is None or not (0 < fac <= 1.5):
                fac = 1.0
            use = USE.get(r.get('usage') or '', 'その他・不明')
            if st is not None and 1 <= st <= 120:
                st_all[int(st)] += 1
                if code in ('13101', '13102') and use not in ('共同住宅', '戸建て', '併用住宅'):
                    st_core[int(st)] += 1
            over = h is not None and h > LINE
            w = by_ward[code]
            if over:
                w['n_over31'] += 1
                tot['n_over31'] += 1
                if not has_a:
                    tot['n_over31_no_footprint'] += 1
                if n >= 20:
                    tot['n_over31_20storeys'] += 1
                for lim in (45, 60, 100, 150, 200):
                    if h > lim:
                        tot[f'n_over{lim}'] += 1
                if lon is not None and has_a:
                    tall_points.append((lon, lat, h))
            if h is not None and h > 20:
                tot['n_over20'] += 1
            if code == SHIBUYA:
                if over:
                    shib_band[band_of(h)] += 1
                continue
            if not has_a:
                continue
            floor = a * n * fac
            lost = {}
            lost['prop'] = a * fac * (n - n * LINE / h) if over else 0.0
            for k in (8, 9, 10):
                lost[f'k{k}'] = a * fac * (n - k) if n > k else 0.0
            line2 = 20.0 if (num(r.get('bcr_pct')) or 80) < 80 else LINE
            lost['20m_res'] = a * fac * (n - n * line2 / h) if (h is not None and h > line2) else 0.0
            tot['floor'] += floor
            w['floor'] += floor
            u = by_use[use]
            u['floor'] += floor
            if over:
                u['n_over31'] += 1
            for m in meths:
                tot[f'lost_{m}'] += lost[m]
                w[f'lost_{m}'] += lost[m]
                u[f'lost_{m}'] += lost[m]
            if over:
                use_band[use][band_of(h)] += lost['prop']
                use_band[use]['n_' + band_of(h)] += 1
            if code in NEIGH and over:
                b = by_band[band_of(h)]
                b['n'] += 1
                for m in meths:
                    b[f'lost_{m}'] += lost[m]
            if over and r.get('usage') in ('共同住宅', '店舗等併用共同住宅'):
                tower['n_over31'] += 1
                tower['floor'] += floor
                tower['lost_prop'] += lost['prop']
                if n >= 20:
                    tower['n_20storeys'] += 1
                    tower['floor_20storeys'] += floor
    # 渋谷区 estimate
    shib = defaultdict(float)
    for bnd, cnt in shib_band.items():
        b = by_band[bnd]
        for m in meths:
            shib[f'lost_{m}'] += cnt * b[f'lost_{m}'] / b['n']
    by_ward[SHIBUYA]['floor'] = SHIBUYA_FLOOR
    for m in meths:
        by_ward[SHIBUYA][f'lost_{m}'] = shib[f'lost_{m}']
        tot[f'lost_{m}'] += shib[f'lost_{m}']
    tot['floor'] += SHIBUYA_FLOOR
    res = {'line_m': LINE, 'totals': {k: round(v, 1) for k, v in tot.items()},
           'lost_share': {m: round(tot[f'lost_{m}'] / tot['floor'], 4) for m in meths},
           'shibuya_estimate': {'n_by_band': dict(shib_band), **{k: round(v) for k, v in shib.items()}},
           'neighbour_bands': {k: {kk: round(vv) for kk, vv in v.items()} for k, v in by_band.items()},
           'by_ward': {WARD[c]: {**{k: round(v) for k, v in w.items()},
                                 'lost_share_prop': round(w['lost_prop'] / w['floor'], 4) if w['floor'] else None}
                       for c, w in sorted(by_ward.items())},
           'by_use': {k: {**{kk: round(vv) for kk, vv in v.items()},
                          'lost_share_prop': round(v['lost_prop'] / v['floor'], 4)}
                      for k, v in sorted(by_use.items(), key=lambda x: -x[1]['lost_prop'])},
           'lost_prop_by_use_band': {k: {kk: round(vv) for kk, vv in v.items()} for k, v in use_band.items()},
           'storeys_hist_all': {k: st_all[k] for k in range(1, 61) if st_all.get(k)},
           'storeys_hist_chiyoda_chuo_nonres': {k: st_core[k] for k in range(1, 61) if st_core.get(k)},
           'residential_over31': {k: round(v) for k, v in tower.items()},
           'probes': {k: sorted(v)[:6] for k, v in probes.items()}}
    # cells with most 29-33 m buildings, named by nearest station
    import duckdb
    st = duckdb.connect().execute(f"""select station_name, lon, lat from '{station_pq}'
        where pref_cd = 13 and e_status = 0 group by all""").fetchall()

    def near(lon, lat):
        return min(st, key=lambda s: (s[1] - lon) ** 2 * 0.66 + (s[2] - lat) ** 2)[0]

    top = sorted(cells.items(), key=lambda x: -x[1]['h29_33'])[:20]
    res['cells_29_33'] = [{'station': near((k[0] + 0.5) * 0.00625, (k[1] + 0.5) * 0.00416667),
                           'lon': round((k[0] + 0.5) * 0.00625, 4), 'lat': round((k[1] + 0.5) * 0.00416667, 4),
                           **v, 'share_29_33_of_over20': None} for k, v in top]
    top2 = sorted(cells.items(), key=lambda x: -x[1]['over31'])[:10]
    res['cells_over31'] = [{'station': near((k[0] + 0.5) * 0.00625, (k[1] + 0.5) * 0.00416667), **v}
                           for k, v in top2]
    with open(out / 'height_hist.csv', 'w', newline='') as f:
        wr = csv.writer(f)
        wr.writerow(['h_m', 'n_all', 'n_chiyoda_chuo_nonres'])
        for hh in sorted(set(hist_all) | set(hist_core)):
            if 10 <= hh <= 80:
                wr.writerow([hh, hist_all.get(hh, 0), hist_core.get(hh, 0)])
    with open(out / 'tall_points.csv', 'w', newline='') as f:
        wr = csv.writer(f)
        wr.writerow(['lon', 'lat', 'h'])
        wr.writerows((round(x, 6), round(y, 6), hh) for x, y, hh in tall_points)
    text = json.dumps(res, ensure_ascii=False, indent=1)
    (out / 'cut31.json').write_text(text + '\n', encoding='utf-8')
    print(text)


if __name__ == '__main__':
    main(*sys.argv[1:5])
