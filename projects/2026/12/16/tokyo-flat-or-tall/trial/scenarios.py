"""The two thought experiments, from the totals of floor_area.py and the circles of land_circle.py.

(1) Flat Tokyo: lay every floor of the 23 wards on the ground as one-storey buildings. Land needed =
    total floor / gross coverage (building footprint / all land, roads and parks included). Coverages:
      100 %   floors laid edge to edge, no roads (the bare floor)
      30.4 %  today's 23 wards (東京の土地利用 令和3年 区部, gross)
      23.1 %  the urbanisation-promotion area of the Tama cities (東京の土地利用 令和4年 多摩・島しょ, gross)
      17.2 %  町田市 as a whole (same source), a suburb of detached houses
    The land is turned into the radius of a circle around the Imperial Palace that holds that much land
    (land_by_radius.csv: the sea and the area outside the municipalities do not count).
(2) Everyone in the 23 wards: residential floor needed = population x floor per person; storeys =
    that floor / footprint available. Floor per person: national 41.0 m2 (専用住宅 90.86 m2 per dwelling /
    (4.26 rooms x 0.52 persons per room)), Tokyo 32.7 m2 (64.02 / (3.16 x 0.62)), 住宅・土地統計調査 2023.

Usage: python -I scenarios.py <floor_summary.json> <out dir with land_by_radius.csv and municipality_distance.csv> <out.json>
"""
import csv
import json
import sys
from pathlib import Path

WARDS_KM2 = 628.762  # 土地利用面積 区部 令和3年 62,876.2 ha (incl. 中央防波堤)
YAMANOTE_KM2 = 0.098 * WARDS_KM2  # 山手線内側 = 約 9.8 % of the 23 wards (same report)
GROSS_COV_WARDS = 0.304
OFFICIAL_FLOOR_KM2 = 62876.2e-2 * 1.163  # the survey's floor: gross FAR 116.3 % of 62,876.2 ha
POP = {'日本の総人口 2025 (1.2 億)': 120_000_000, '日本の総人口 2025-05 確定値': 123_342_000}
FLOOR_PER_PERSON = {'全国 41.0 m2': 90.86 / (4.26 * 0.52), '東京都 32.7 m2': 64.02 / (3.16 * 0.62)}
COVERAGES = {'床を隙間なく敷く (100 %)': 1.0, '今の 23 区 (30.4 %)': 0.304, '多摩の市街化区域 (23.1 %)': 0.231,
             '町田市 (17.2 %)': 0.172}


def radius_for(land_km2, table):
    prev = None
    for r, land in table:
        if land >= land_km2:
            if prev is None:
                return r
            r0, l0 = prev
            return r0 + (r - r0) * (land_km2 - l0) / (land - l0)
        prev = (r, land)
    return None


def main(summary, circle_dir, out):
    s = json.loads(Path(summary).read_text())
    floor_km2 = s['floor_fac_m2_3.5'] / 1e6
    footprint_km2 = s['footprint_m2'] / 1e6
    with open(Path(circle_dir) / 'land_by_radius.csv') as f:
        table = [(float(r['r_km']), float(r['land_km2'])) for r in csv.DictReader(f)]
    with open(Path(circle_dir) / 'municipality_distance.csv') as f:
        dist = [(r['pref'] + r['city'] + r['ward'], float(r['distance_km'])) for r in csv.DictReader(f)]
    res = {'floor_km2': round(floor_km2, 1), 'footprint_km2': round(footprint_km2, 1), 'flat': {}, 'everyone': {}}
    for name, cov in COVERAGES.items():
        land = floor_km2 / cov
        r = radius_for(land, table)
        inside = [n for n, d in dist if r and d <= r]
        r_off = radius_for(OFFICIAL_FLOOR_KM2 / cov, table)
        res['flat'][name] = {'land_km2': round(land), 'x_23wards': round(land / WARDS_KM2, 2),
                             'radius_km': round(r, 1) if r else None,
                             'radius_km_with_survey_floor': round(r_off, 1) if r_off else None,
                             'farthest_town_halls_inside': [n for n, d in dist if r and r - 3 <= d <= r][-8:],
                             'n_municipalities_inside': len(inside)}
    for uses, keys in (('住宅だけ', ('共同住宅', '住宅 (戸建て)', '併用住宅')),
                       ('事務所と商業', ('事務所 (業務施設)', '商業'))):
        fl = sum(s['by_use'][k]['floor_m2'] for k in keys) / 1e6
        land = fl / GROSS_COV_WARDS
        res['flat'][f'{uses}を平屋に (30.4 %)'] = {'floor_km2': round(fl, 1), 'land_km2': round(land),
                                               'radius_km': round(radius_for(land, table), 1)}
    for pn, pop in POP.items():
        for fn, fpp in FLOOR_PER_PERSON.items():
            need = pop * fpp / 1e6
            res['everyone'][f'{pn} x {fn}'] = {
                'floor_needed_km2': round(need),
                'x_todays_23ward_floor': round(need / floor_km2, 2),
                'storeys_on_todays_footprints': round(need / footprint_km2, 1),
                'storeys_23wards_at_30.4pct': round(need / (WARDS_KM2 * GROSS_COV_WARDS), 1),
                'storeys_23wards_all_land': round(need / WARDS_KM2, 1),
                'storeys_yamanote_at_30.4pct': round(need / (YAMANOTE_KM2 * GROSS_COV_WARDS), 1),
                'storeys_yamanote_all_land': round(need / YAMANOTE_KM2, 1),
                'density_23wards_per_km2': round(pop / WARDS_KM2),
                'density_yamanote_per_km2': round(pop / YAMANOTE_KM2),
            }
    text = json.dumps(res, ensure_ascii=False, indent=1)
    Path(out).write_text(text + '\n', encoding='utf-8')
    print(text)


if __name__ == '__main__':
    main(*sys.argv[1:4])
