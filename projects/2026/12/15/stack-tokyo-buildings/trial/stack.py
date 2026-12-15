"""Stack every building of Tokyo's 23 wards on top of each other: how high does the tower reach?

Reads the per-ward CSVs written by fetch_heights.py and prints the total height, how it compares with landmarks,
what the tower is made of (count and height by height band and by use), and the wards.

Usage: python stack.py <dir of ward CSVs> [summary.json]
"""
import csv
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

LANDMARKS_M = [  # height above the ground, or altitude
    ('東京タワー', 333), ('東京スカイツリー', 634), ('富士山', 3_776), ('エベレスト', 8_849),
    ('宇宙の入口 (カーマン線)', 100_000), ('国際宇宙ステーション (ISS)', 400_000),
    ('地球の直径', 12_742_000), ('GPS 衛星', 20_200_000), ('静止衛星', 35_786_000), ('月', 384_400_000),
]
BANDS = [(0, 10), (10, 20), (20, 31), (31, 60), (60, 100), (100, 200), (200, 10_000)]


def load(d):
    rows = []
    for path in sorted(Path(d).glob('131*.csv')):
        with open(path, encoding='utf-8') as f:
            for r in csv.DictReader(f):
                h = float(r['height_m']) if r['height_m'] not in ('', 'None') else None
                rows.append((r['city_code'], h, r['usage'], r['roof_area_m2']))
    return rows


def main(d, out=None):
    rows = load(d)
    valid = [r for r in rows if r[1] is not None and 0 < r[1] < 1000]
    bad = len(rows) - len(valid)
    total = sum(r[1] for r in valid)
    s = {'buildings': len(rows), 'with_height': len(valid), 'without_usable_height': bad, 'total_m': round(total, 1),
         'mean_m': round(total / len(valid), 2), 'landmarks': {}, 'bands': {}, 'usage_top': [], 'wards': {}}
    for name, m in LANDMARKS_M:
        s['landmarks'][name] = round(total / m, 3)
    for lo, hi in BANDS:
        sel = [r[1] for r in valid if lo <= r[1] < hi]
        s['bands'][f'{lo}-{hi}'] = {'n': len(sel), 'sum_km': round(sum(sel) / 1000, 1), 'share': round(sum(sel) / total, 3)}
    by_use = defaultdict(float)
    for r in valid:
        by_use[r[2] or '(なし)'] += r[1]
    s['usage_top'] = [(u, round(v / 1000, 1), round(v / total, 3)) for u, v in sorted(by_use.items(), key=lambda x: -x[1])[:10]]
    n_by_ward = Counter(r[0] for r in valid)
    h_by_ward = defaultdict(float)
    for r in valid:
        h_by_ward[r[0]] += r[1]
    s['wards'] = {c: {'n': n_by_ward[c], 'sum_km': round(h_by_ward[c] / 1000, 1)} for c in sorted(n_by_ward)}
    heights = sorted((r[1] for r in valid), reverse=True)
    acc, half = 0.0, None
    for i, h in enumerate(heights):
        acc += h
        if acc >= total / 2:
            half = i + 1
            break
    s['tallest_m'] = heights[:5]
    s['buildings_for_half_from_the_tallest'] = half
    text = json.dumps(s, ensure_ascii=False, indent=1)
    if out:
        Path(out).write_text(text + '\n', encoding='utf-8')
    print(text)


if __name__ == '__main__':
    main(*sys.argv[1:3])
