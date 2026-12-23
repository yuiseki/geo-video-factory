"""国道のトンネル (50 m 以上の線) から 2.5 km 以内の、国土地理院のベクトルタイル (ズーム 14) を 1 枚ずつ取り、種別 332 (峠など) の注記を集める。
タイルそのものは残さず、注記だけを names.jsonl に書き足す (途中で止めても続きから動く)。
出典: 国土地理院 最適化ベクトルタイル (optimal_bvmap-v1)。地理院タイルの利用規約で、出典を書けば使える。"""
import gzip
import json
import math
import pickle
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

import mapbox_vector_tile as M

REPO = Path(__file__).resolve().parents[4]
C = REPO / 'tmp/.cache/bypassed-passes'
Z, N = 14, 2 ** 14
KM = 2.5
tun = [t for t in pickle.load(open(C / 'nat_tunnels.pkl', 'rb')) if t[3] >= 0.05]


def ll(lon, lat):
    return (lon + 180) / 360 * N, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * N


need = set()
for t in tun:
    for lon, lat in t[4:7]:
        x, y = ll(lon, lat)
        r = KM / (40075 * math.cos(math.radians(lat)) / N)
        for i in range(int(x - r), int(x + r) + 1):
            for j in range(int(y - r), int(y + r) + 1):
                need.add((i, j))
print('要るタイル', len(need), flush=True)
if '--dry' in sys.argv:
    sys.exit()
out = C / 'names.jsonl'
done = {tuple(json.loads(s)['t']) for s in open(out)} if out.exists() else set()
f = open(out, 'a')
for k, (x, y) in enumerate(sorted(need - done)):
    b = None
    for a in range(5):
        try:
            q = urllib.request.Request(f'https://cyberjapandata.gsi.go.jp/xyz/optimal_bvmap-v1/{Z}/{x}/{y}.pbf', headers={'User-Agent': 'geo-video-factory/1.0'})
            b = urllib.request.urlopen(q, timeout=30).read()
            break
        except urllib.error.HTTPError as e:
            if e.code == 404:
                b = b''
                break
            time.sleep(3 * a + 3)
        except OSError:
            time.sleep(3 * a + 3)
    if b is None:
        raise RuntimeError((x, y))
    r = []
    if b:
        if b[:2] == b'\x1f\x8b':
            b = gzip.decompress(b)
        d = M.decode(b, default_options=dict(y_coord_down=True)).get('Anno')
        for g in (d or {}).get('features', []):
            p, e, c = g['properties'], d['extent'], g['geometry']['coordinates']
            if g['geometry']['type'] == 'Point' and p.get('vt_code') == 332 and 0 <= c[0] < e and 0 <= c[1] < e:
                X, Y = (x + c[0] / e) / N, (y + c[1] / e) / N
                r.append([p['vt_text'], round(X * 360 - 180, 6), round(math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * Y)))), 6)])
    f.write(json.dumps(dict(t=[x, y], n=r), ensure_ascii=False) + '\n')
    if k % 500 == 0:
        f.flush()
        print(k, flush=True)
    time.sleep(0.03)
print('== done ==', flush=True)
