"""Where would the floor above 31 m go? From cut31.py's totals and tokyo-flat-or-tall's circles.

Inputs: trial/out/cut31.json (this idea) and projects/2026/12/16/tokyo-flat-or-tall/trial/out/land_by_radius.csv
(land inside a circle of radius r km around the Imperial Palace, the sea not counted).

Scenarios for the lost floor F (method 'prop'; the range of k8..k10 is also given):
 (a) rebuilt in the centre as 31 m buildings: land = F / (storeys x gross coverage). Storeys 9 (31 m / 3.45 m),
     coverage 29.0 % (千代田 27.9, 中央 28.6, 港 30.5: 東京の土地利用 令和3年, gross) and 40 % (a dense block).
 (b) spread to the edge: extra land = F / gross FAR; FAR 109.5 % (the 23 wards in PLATEAU: 688.7 km2 / 628.8 km2)
     and 53.4 % (多摩の市街化区域, 令和4年). The 23 wards (628.8 km2) as a circle of land around the palace has radius
     r0; with the extra land, r1. Same ruler as tokyo-flat-or-tall ('平屋なら半径 28.3 km').
 (c) absorbed in place: raise low buildings to 9 storeys. Footprint needed = F / (9 - n) for buildings of n storeys.
     Compared with the footprint of detached houses (PLATEAU, 62.0 km2, mostly 2 storeys).
 (d) capacity of a 31 m city: every block at 9 storeys and today's gross coverage 30.4 % holds
     628.8 x 0.304 x 9 km2 of floor.
People above the line: residential floor lost (共同住宅 + 併用住宅, 渋谷区 not included) / residential floor per
person (PLATEAU residential floor 440.2 km2 / population of the 22 wards without 渋谷区, census 2020).

Usage: python -I where_it_goes.py <cut31.json> <land_by_radius.csv> <out.json>
"""
import csv
import json
import sys

WARDS_KM2 = 628.762
POP_23 = 9_733_276   # 国勢調査 2020 区部
POP_SHIBUYA = 243_883  # 国勢調査 2020 渋谷区
RES_FLOOR_KM2 = 440.2  # tokyo-flat-or-tall floor_summary: 共同住宅 + 戸建て + 併用住宅 (渋谷区を除く)
DETACHED_FOOTPRINT_KM2 = 62.03
STOREYS = 9


def radius(land, rows):
    for (r0, l0), (r1, l1) in zip(rows, rows[1:]):
        if l0 <= land <= l1:
            return r0 + (land - l0) / (l1 - l0) * (r1 - r0)
    return None


def main(cut_json, land_csv, out):
    c = json.load(open(cut_json))
    rows = [(float(r['r_km']), float(r['land_km2'])) for r in csv.DictReader(open(land_csv))]
    t = c['totals']
    F = {m: t[f'lost_{m}'] / 1e6 for m in ('prop', 'k8', 'k9', 'k10', '20m_res')}
    floor = t['floor'] / 1e6
    res = {'floor_km2': round(floor, 1), 'lost_km2': {k: round(v, 1) for k, v in F.items()},
           'lost_share': c['lost_share']}
    f = F['prop']
    res['a_rebuild_centre_31m'] = {f'coverage {cov}': {
        'land_km2': round(f / (STOREYS * cov), 1),
        'x_chiyoda (11.36 km2)': round(f / (STOREYS * cov) / 11.362, 2),
        'range_k8_k10_km2': [round(F['k10'] / (STOREYS * cov), 1), round(F['k8'] / (STOREYS * cov), 1)]}
        for cov in (0.29, 0.40)}
    r0 = radius(WARDS_KM2, rows)
    res['b_spread'] = {'r0_km (23 wards as a land circle)': round(r0, 2)}
    for name, far in (('23区の平均 (109.5 %)', floor / WARDS_KM2), ('多摩の市街化区域 (53.4 %)', 0.534)):
        extra = f / far
        r1 = radius(WARDS_KM2 + extra, rows)
        lo, hi = F['k10'] / far, F['k8'] / far
        res['b_spread'][name] = {'extra_land_km2': round(extra, 1), 'r1_km': round(r1, 2),
                                 'delta_r_km': round(r1 - r0, 2),
                                 'delta_r_range_km': [round(radius(WARDS_KM2 + lo, rows) - r0, 2),
                                                      round(radius(WARDS_KM2 + hi, rows) - r0, 2)],
                                 'with_20m_res_delta_r_km': round(radius(WARDS_KM2 + F['20m_res'] / far, rows) - r0, 2)}
    res['c_absorb_in_place'] = {f'{n}階建てを 9 階に': {'footprint_km2': round(f / (STOREYS - n), 1),
                                                    'share_of_detached_footprint': round(f / (STOREYS - n) / DETACHED_FOOTPRINT_KM2, 3)}
                                for n in (2, 3)}
    cap = WARDS_KM2 * 0.304 * STOREYS
    res['d_capacity_31m_city_km2'] = {'capacity': round(cap, 0), 'x_today_floor': round(cap / floor, 2),
                                      'gross_far': round(0.304 * STOREYS, 2)}
    u = c['by_use']
    res_lost = (u['共同住宅']['lost_prop'] + u['併用住宅']['lost_prop']) / 1e6
    per_person = RES_FLOOR_KM2 * 1e6 / (POP_23 - POP_SHIBUYA)
    res['people_above_31m'] = {'res_floor_lost_km2': round(res_lost, 2), 'floor_per_person_m2': round(per_person, 1),
                               'people': round(res_lost * 1e6 / per_person, -3),
                               'share_of_23ward_pop': round(res_lost * 1e6 / per_person / POP_23, 3)}
    rb = c['lost_prop_by_use_band']['共同住宅']
    res['people_above_31m']['res_lost_by_height_band_km2'] = {b: round(rb.get(b, 0) / 1e6, 2) for b in
                                                              ('31-45', '45-60', '60-100', '100-400')}
    res['people_above_31m']['res_buildings_by_height_band'] = {b: rb.get('n_' + b, 0) for b in
                                                               ('31-45', '45-60', '60-100', '100-400')}
    ob = c['lost_prop_by_use_band']['事務所']
    res['office_lost_by_height_band_km2'] = {b: round(ob.get(b, 0) / 1e6, 2) for b in ('31-45', '45-60', '60-100', '100-400')}
    allb = {b: sum(v.get(b, 0) for v in c['lost_prop_by_use_band'].values()) / 1e6 for b in ('31-45', '45-60', '60-100', '100-400')}
    alln = {b: sum(v.get('n_' + b, 0) for v in c['lost_prop_by_use_band'].values()) for b in ('31-45', '45-60', '60-100', '100-400')}
    res['all_lost_by_height_band_km2'] = {b: round(v, 2) for b, v in allb.items()}
    res['all_n_by_height_band'] = alln
    text = json.dumps(res, ensure_ascii=False, indent=1)
    open(out, 'w').write(text + '\n')
    print(text)


if __name__ == '__main__':
    main(*sys.argv[1:4])
