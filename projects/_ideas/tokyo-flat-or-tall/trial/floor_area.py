"""Total floor area of Tokyo's 23 wards from PLATEAU LOD1 (2025), and how much land it would cover as one-storey houses.

Data: the per-ward CSVs of fetch_floor_attrs.py (or, without the factor column, those of
projects/_ideas/stack-tokyo-buildings/trial/fetch_heights.py in tmp/.cache/plateau-heights/2025/).

Method, per building:
  footprint  = roof_area_m2 (uro:buildingRoofEdgeArea, the area of the outline on the map)
  storeys    = storeys_above if it is 1..120, else round(height_m / STOREY_M) (at least 1)
  floor      = footprint x storeys x floor_factor (延べ面積換算係数; 1 when the column is absent)
PLATEAU splits one record of the urban planning survey into several building features (parts of a large
building, wings of a block), and every part carries the record's whole roof_area_m2, storeys and factor.
Summing per feature counts the record once per part (+27 % footprint in the 23 wards). Parts are therefore
merged back: features with the same roof_area_m2 string, storeys and usage that lie within 300 m of each
other count once (read_ward). With it the footprint per ward is 0.92 to 1.00 of the survey's (compare_official.py).
Buildings without a usable footprint (missing, 0, or the 1.8e308 'no value' mark) are counted and left out;
their share is reported so the total can be read as a lower bound. Sentinels for storeys (-128, 9999) count as missing.
渋谷区 (13113) in the 2025 data has a broken roof_area_m2 (median 0.79 m2, total 0.1 km2 for 41,809 buildings,
against 5.44 km2 of footprint in the survey), so its footprint and floor are replaced by the survey's values
(SUBSTITUTE, 東京の土地利用 令和3年: 1,511.5 ha x gross coverage 36.0 % and gross FAR 175.4 %); its use
breakdown is then missing from by_use.
Sensitivity: storey height 3.0 / 3.5 / 4.0 m for the buildings without storeys, and factor on / off.

Usage: python -I floor_area.py <dir of ward CSVs> [summary.json]
"""
import csv
import json
import math
import sys
from collections import defaultdict
from pathlib import Path

USE_GROUPS = {
    '住宅': '住宅 (戸建て)', '共同住宅': '共同住宅', '店舗等併用住宅': '併用住宅', '店舗等併用共同住宅': '併用住宅',
    '作業所併用住宅': '併用住宅', '業務施設': '事務所 (業務施設)', '商業施設': '商業', '宿泊施設': '商業',
    '商業系複合施設': '商業', '文教厚生施設': '学校・病院など', '官公庁施設': '官公庁', '運輸倉庫施設': '倉庫・運輸',
    '工場': '工場', '供給処理施設': 'その他', '農林漁業用施設': 'その他', '不明': '不明', '': '不明',
}
STOREY_M = (3.0, 3.5, 4.0)
STOREY_BANDS = ((1, 1), (2, 2), (3, 5), (6, 10), (11, 19), (20, 39), (40, 200))
SUBSTITUTE = {'13113': {'footprint_m2': 1511.5e4 * 0.360, 'floor_m2': 1511.5e4 * 1.754}}


def num(s):
    try:
        v = float(s)
    except (TypeError, ValueError):
        return None
    return v


def read_ward(path):
    """Rows of one ward CSV, with the parts of one survey record merged (see the docstring). Adds 'parts'."""
    groups = defaultdict(list)
    plain = []
    with open(path, encoding='utf-8') as f:
        for r in csv.DictReader(f):
            a = num(r.get('roof_area_m2'))
            if a is None or not (0 < a < 1e6) or num(r.get('lon')) is None:
                r['parts'] = 1
                plain.append(r)
                continue
            groups[(r['roof_area_m2'], r.get('storeys_above'), r.get('usage'))].append(r)
    for rows in groups.values():
        kept = []
        for r in rows:
            x, y = float(r['lon']), float(r['lat'])
            for k in kept:
                if math.hypot((x - float(k['lon'])) * 90.4, (y - float(k['lat'])) * 111.0) <= 0.3:
                    k['parts'] += 1
                    break
            else:
                r['parts'] = 1
                kept.append(r)
        plain.extend(kept)
    return plain


def main(d, out=None):
    s = defaultdict(float)
    by_use = defaultdict(lambda: defaultdict(float))
    by_ward = defaultdict(lambda: defaultdict(float))
    factor_hist = defaultdict(float)
    by_band = defaultdict(lambda: defaultdict(float))
    for path in sorted(Path(d).glob('131*.csv')):
        if path.stem in SUBSTITUTE:
            sub = SUBSTITUTE[path.stem]
            s['footprint_m2'] += sub['footprint_m2']
            for sm in STOREY_M:
                s[f'floor_raw_m2_{sm}'] += sub['floor_m2']
                s[f'floor_fac_m2_{sm}'] += sub['floor_m2']
            by_ward[path.stem].update(n=0, footprint_m2=sub['footprint_m2'], floor_m2=sub['floor_m2'], substituted=1)
            continue
        for r in read_ward(path):
            s['buildings'] += 1
            s['features'] += r['parts']
            a = num(r.get('roof_area_m2'))
            if a is None or not (0 < a < 1e6):
                s['no_footprint'] += 1
                continue
            h = num(r.get('height_m'))
            st = num(r.get('storeys_above'))
            has_st = st is not None and 1 <= st <= 120
            fac = num(r.get('floor_factor')) if 'floor_factor' in r else 1.0
            if fac is None or not (0 < fac <= 1.5):
                fac = 1.0
                s['no_factor'] += 1
            use = USE_GROUPS.get(r.get('usage') or '', 'その他')
            s['footprint_m2'] += a
            for sm in STOREY_M:
                if has_st:
                    n = st
                elif h is not None and 0 < h < 1000:
                    n = max(1, round(h / sm))
                else:
                    n = 1
                s[f'floor_raw_m2_{sm}'] += a * n
                s[f'floor_fac_m2_{sm}'] += a * n * fac
            if not has_st:
                s['no_storeys'] += 1
                s['no_storeys_footprint_m2'] += a
            n35 = st if has_st else (max(1, round(h / 3.5)) if h is not None and 0 < h < 1000 else 1)
            fl = a * n35 * fac
            band = next(b for b in STOREY_BANDS if b[0] <= n35 <= b[1])
            by_band[f'{band[0]}-{band[1]}']['n'] += 1
            by_band[f'{band[0]}-{band[1]}']['floor_m2'] += fl
            s['storeys_sum'] += n35
            factor_hist[fac] += a * n35
            u = by_use[use]
            u['n'] += 1
            u['footprint_m2'] += a
            u['floor_m2'] += fl
            w = by_ward[r['city_code']]
            w['n'] += 1
            w['footprint_m2'] += a
            w['floor_m2'] += fl
            if n35 == 1:
                s['one_storey_n'] += 1
                s['one_storey_footprint_m2'] += a
    res = {k: round(v, 1) for k, v in s.items()}
    res['by_use'] = {k: {kk: round(vv, 1) for kk, vv in v.items()} for k, v in
                     sorted(by_use.items(), key=lambda x: -x[1]['floor_m2'])}
    res['by_ward'] = {k: {kk: round(vv, 1) for kk, vv in v.items()} for k, v in sorted(by_ward.items())}
    res['by_storeys'] = {k: {kk: round(vv, 1) for kk, vv in by_band[f'{a}-{b}'].items()}
                         for a, b in STOREY_BANDS for k in [f'{a}-{b}']}
    res['mean_storeys_per_building'] = round(s['storeys_sum'] / (s['buildings'] - s['no_footprint']), 2)
    tot = sum(factor_hist.values())
    res['floor_share_by_factor'] = {str(k): round(v / tot, 4) for k, v in sorted(factor_hist.items())}
    text = json.dumps(res, ensure_ascii=False, indent=1)
    if out:
        Path(out).write_text(text + '\n', encoding='utf-8')
    print(text)


if __name__ == '__main__':
    main(*sys.argv[1:3])
