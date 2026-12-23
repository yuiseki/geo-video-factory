"""数えた峠 (A と B) の旧道が、いま何の道かを調べる。手順は rules.py の冒頭。
- 道の種類: 国土地理院のベクトルタイル (ズーム 14) の道路中心線 (RdCL) の vt_rdctg。旧道の線の、峠から前後 1.5 km の 9 点でいちばん近い線を見て、多い種類を採る。
- 通行の制限、冬の閉鎖: OSM のタグ (2026-08-31)。使い方: 先に ids.txt を書き、osmium getid で線を抜く (この中で実行する)。
出力: today.pkl、画面へ集計"""
import gzip
import importlib
import math
import pickle
import re
import subprocess
import sys
import time
import urllib.error
import urllib.request
from collections import Counter
from pathlib import Path

import mapbox_vector_tile as M
import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
T = importlib.import_module('05_tally')
REPO = Path(__file__).resolve().parents[4]
C, HW = T.C, REPO / 'tmp/.cache/roadless-prefecture-borders/hw.osm.pbf'
N = 2 ** 14


def tile(x, y):
    p = C / 'bv14' / f'{x}_{y}.pbf'
    if not p.exists():
        p.parent.mkdir(exist_ok=True)
        try:
            b = urllib.request.urlopen(f'https://cyberjapandata.gsi.go.jp/xyz/optimal_bvmap-v1/14/{x}/{y}.pbf', timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code != 404:
                raise
            b = b''
        p.write_bytes(b)
        time.sleep(0.05)
    b = p.read_bytes()
    if b[:2] == b'\x1f\x8b':
        b = gzip.decompress(b)
    return M.decode(b, default_options=dict(y_coord_down=True)).get('RdCL') if b else None


def category(lon, lat):
    X, Y = (lon + 180) / 360 * N, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * N
    d = tile(int(X), int(Y))
    if not d:
        return None
    px, py = (X % 1) * d['extent'], (Y % 1) * d['extent']
    m = 40075016 * math.cos(math.radians(lat)) / N / d['extent']
    best = (30, None)
    for f in d['features']:
        g = f['geometry']
        for c in (g['coordinates'] if g['type'] == 'MultiLineString' else [g['coordinates']]):
            a = np.array(c, float)
            if len(a) < 2:
                continue
            v = a[1:] - a[:-1]
            t = np.clip(((px - a[:-1, 0]) * v[:, 0] + (py - a[:-1, 1]) * v[:, 1]) / ((v ** 2).sum(1) + 1e-9), 0, 1)
            k = np.hypot(a[:-1, 0] + t * v[:, 0] - px, a[:-1, 1] + t * v[:, 1] - py).min() * m
            if k < best[0]:
                best = (k, (f['properties'].get('vt_rdctg'), f['properties'].get('vt_rnkwidth'), f['properties'].get('vt_code')))
    return best[1]


def main():
    ids = sorted({w for r in T.S for w in r['old_w']})
    (C / 'ids.txt').write_text('\n'.join(f'w{i}' for i in ids))
    subprocess.run(['osmium', 'getid', '-O', '-i', str(C / 'ids.txt'), str(HW), '-o', str(C / 'old.opl')], check=False)
    unq = lambda s: re.sub(r'%([0-9a-f]+)%', lambda m: chr(int(m[1], 16)), s)
    tags = {}
    for l in open(C / 'old.opl'):
        if l[0] == 'w':
            m = re.search(r' T(\S*)', l)
            tags[int(l.split(' ', 1)[0][1:])] = {unq(k): unq(v) for k, v in (x.split('=', 1) for x in m[1].split(',') if '=' in x)}
    out = {}
    for r in T.S:
        a = np.array(r['old'])
        s = np.r_[0, np.cumsum(np.hypot(np.diff(a[:, 0]) * 91000, np.diff(a[:, 1]) * 111000))]
        q = r['pts'][0]
        k = int(np.argmin(np.hypot((a[:, 0] - q[0]) * 91, (a[:, 1] - q[1]) * 111)))
        cat = [category(float(np.interp(s[k] + o, s, a[:, 0])), float(np.interp(s[k] + o, s, a[:, 1]))) for o in range(-1200, 1201, 300) if 0 <= s[k] + o <= s[-1]]
        c = Counter(x[0] for x in cat if x)
        L = {}
        for w, p0, p1 in zip(r['old_w'], r['old'], r['old'][1:]):
            L[w] = L.get(w, 0) + math.hypot((p0[0] - p1[0]) * 91000, (p0[1] - p1[1]) * 111000)
        t = [tags.get(w, {}) for w in L]
        ban = sum(L[w] for w in L if any(tags.get(w, {}).get(x) in ('no', 'private', 'permit', 'forestry', 'agricultural') for x in ('access', 'motor_vehicle', 'vehicle', 'motorcar')))
        win = any(re.search('snow|Nov|Dec|Jan|winter|冬', ' '.join(f'{a}={b}' for a, b in x.items() if 'conditional' in a or 'seasonal' in a or 'note' in a or 'description' in a or 'winter' in a or 'opening' in a)) or x.get('seasonal') not in (None, 'no') for x in t)
        old = any('旧' in x.get('name', '') + x.get('alt_name', '') + x.get('old_name', '') + x.get('official_name', '') for x in t)
        out[id(r)] = None
        r['today'], r['ban_m'], r['winter'], r['kyu_name'] = (c.most_common(1)[0][0] if c else None), ban, win, old
        r['width'] = Counter(x[1] for x in cat if x).most_common(1)[0][0] if c else None
        r['names'] = sorted({x.get('name') for x in t if x.get('name')})
    pickle.dump(T.S, open(C / 'today.pkl', 'wb'))
    for g in ('A', 'B'):
        S = T.F if g == 'A' else [r for r in T.S if r['grade'][0] == g]
        print(g, len(S), 'いまの種類', Counter(r['today'] for r in S), '幅', Counter(r['width'] for r in S))
        print('  通行止めの印 200 m 以上', sum(r['ban_m'] > 200 for r in S), '冬の閉鎖の印', sum(r['winter'] for r in S), [r['name'] for r in S if r['winter']], [r['name'] for r in S if r['ban_m'] > 200], '名前に旧', sum(r['kyu_name'] for r in S))


main()
