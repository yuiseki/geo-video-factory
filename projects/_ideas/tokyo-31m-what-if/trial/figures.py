"""Figures and count sensitivity for the 31 m idea.

Reads the ward CSVs again (read_ward of tokyo-flat-or-tall/trial/floor_area.py merges the parts of one record) and
writes:
  out/counts.json          buildings over 31 / 33 / 35 m (measured height includes rooftop structures) and with
                           11 or more storeys above ground, 23 wards, merged records
  out/storeys_core.png     storey histogram, non-residential buildings of 千代田区 and 中央区 (the 9 -> 11 cliff)
  out/height_core.png      height histogram (0.5 m), same buildings, with the 31 m line
  out/lost_map.png         buildings over 31 m, dot size = height above 31 m (a draft for the thumbnail)

Usage: python -I figures.py <dir of ward CSVs> <floor_area.py> <cut31.json> <out_dir>
"""
import importlib.util
import json
import sys
from collections import defaultdict
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402

for f in font_manager.findSystemFonts():
    if 'NotoSansCJK-Regular' in f:
        font_manager.fontManager.addfont(f)
plt.rcParams['font.family'] = 'Noto Sans CJK JP'
RES = ('住宅', '共同住宅', '店舗等併用住宅', '店舗等併用共同住宅', '作業所併用住宅')


def num(s):
    try:
        return float(s)
    except (TypeError, ValueError):
        return None


def main(d, floor_area_py, cut_json, out_dir):
    spec = importlib.util.spec_from_file_location('floor_area', floor_area_py)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    out = Path(out_dir)
    cnt = defaultdict(int)
    hcore = defaultdict(int)
    pts = []
    for path in sorted(Path(d).glob('131*.csv')):
        for r in m.read_ward(path):
            h = num(r.get('height_m'))
            st = num(r.get('storeys_above'))
            if st is not None and 1 <= st <= 120 and st >= 11:
                cnt['storeys_ge_11'] += 1
            if h is None or not (0 < h < 1000):
                continue
            for lim in (31, 33, 35, 37):
                if h > lim:
                    cnt[f'h_over_{lim}'] += 1
            if path.stem in ('13101', '13102') and r.get('usage') not in RES:
                hcore[round(h * 2) / 2] += 1
            if h > 31 and num(r.get('lon')):
                pts.append((float(r['lon']), float(r['lat']), h))
    (out / 'counts.json').write_text(json.dumps(cnt, indent=1) + '\n')
    print(dict(cnt))
    c = json.load(open(cut_json))
    sc = {int(k): v for k, v in c['storeys_hist_chiyoda_chuo_nonres'].items()}
    xs = list(range(1, 21))
    fig, ax = plt.subplots(figsize=(10, 5.6), dpi=110)
    ax.bar(xs, [sc.get(x, 0) for x in xs], color=['#c0392b' if x >= 10 else '#7f8c8d' for x in xs])
    ax.set_xticks(xs)
    ax.set_xlabel('地上階数')
    ax.set_ylabel('建物の数')
    ax.set_title('千代田区と中央区の住宅でない建物の階数 (PLATEAU 2025)')
    fig.tight_layout()
    fig.savefig(out / 'storeys_core.png')
    hs = sorted(k for k in hcore if 10 <= k <= 60)
    fig, ax = plt.subplots(figsize=(10, 5.6), dpi=110)
    ax.bar(hs, [hcore[k] for k in hs], width=0.5, color='#7f8c8d')
    ax.axvline(31, color='#c0392b', lw=2)
    ax.text(31.3, max(hcore[k] for k in hs) * 0.95, '31 m (百尺)', color='#c0392b')
    ax.set_xlabel('PLATEAU の計測高さ (m、屋上の塔屋を含む)')
    ax.set_ylabel('建物の数 (0.5 m ごと)')
    ax.set_title('千代田区と中央区の住宅でない建物の高さ')
    fig.tight_layout()
    fig.savefig(out / 'height_core.png')
    fig, ax = plt.subplots(figsize=(10, 9), dpi=110)
    pts.sort(key=lambda p: p[2])
    ax.scatter([p[0] for p in pts], [p[1] for p in pts], s=[min(60, (p[2] - 31) / 3) + 0.3 for p in pts],
               c=['#c0392b' if p[2] > 100 else '#e67e22' if p[2] > 45 else '#95a5a6' for p in pts], lw=0)
    ax.set_aspect(1 / 0.81)
    ax.set_title('高さ 31 m を超える建物 (灰: 45 m まで、橙: 100 m まで、赤: 100 m 超)')
    ax.set_xticks([])
    ax.set_yticks([])
    fig.tight_layout()
    fig.savefig(out / 'lost_map.png')


if __name__ == '__main__':
    main(*sys.argv[1:5])
