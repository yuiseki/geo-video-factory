"""Building heights of Kyoto, Osaka and Fukuoka from PLATEAU LOD1 3D Tiles (one CSV per ward).

Data: the PLATEAU data catalog (REPO/tmp/.cache/catalogs/plateau/datasets.json), type 建築物モデル, LOD1,
format 3D Tiles, newest year per ward. Every b3dm tile is fetched whole through the shared cache
(packages/pipeline/shared_cache.py cached_fetch into tmp/.cache/plateau-raw/), so no tile is downloaded twice
across projects. Only the batch table is read: gml_id, bldg:measuredHeight, bldg:storeysAboveGround, bldg:usage,
totalFloorArea, the centre (_x, _y) and the bounding box (_xmin.._ymax, degrees). A building found in more than
one tile is kept once (by gml_id).

Output: REPO/tmp/.cache/height-cliffs/cities/<ward_code>.csv with
  gml_id, city_code, height_m, storeys_above, usage, total_floor_m2, bbox_area_m2, lon, lat

Usage (from anywhere):
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    python3 -I fetch_city_heights.py 26100 27100 40130
"""
import csv
import hashlib
import json
import math
import struct
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPO / 'packages' / 'pipeline'))
from shared_cache import cached_fetch, plateau_raw_dir  # noqa: E402

OUT = REPO / 'tmp' / '.cache' / 'height-cliffs' / 'cities'
CATALOG = REPO / 'tmp' / '.cache' / 'catalogs' / 'plateau' / 'datasets.json'
FORMATS = {'BYTE': 'b', 'UNSIGNED_BYTE': 'B', 'SHORT': 'h', 'UNSIGNED_SHORT': 'H', 'INT': 'i',
           'UNSIGNED_INT': 'I', 'FLOAT': 'f', 'DOUBLE': 'd'}
UA = {'User-Agent': 'geo-video-factory research (PLATEAU attributes)'}


def raw_get(url, tries=4):
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=180) as r:
                return r.read()
        except Exception:
            if i == tries - 1:
                raise
            time.sleep(2 ** i)


get = cached_fetch(raw_get, plateau_raw_dir())
COLS = ('gml_id', 'bldg:measuredHeight', 'bldg:storeysAboveGround', 'bldg:usage',
        'uro:BuildingDetailAttribute_uro:totalFloorArea', '_x', '_y', '_xmin', '_xmax', '_ymin', '_ymax')


def contents(node, base, acc):
    uri = (node.get('content') or {}).get('uri')
    if uri:
        acc.append(base + uri)
    for c in node.get('children', []):
        contents(c, base, acc)
    return acc


def rows(url):
    b = get(url)
    magic, _, _, ftj, ftb, btj, btb = struct.unpack_from('<4sIIIIII', b)
    if magic != b'b3dm':
        raise ValueError(url)
    o = 28 + ftj + ftb
    n = json.loads(b[28:28 + ftj])['BATCH_LENGTH']
    bt = json.loads(b[o:o + btj])
    binary = b[o + btj:o + btj + btb]

    def col(k):
        v = bt.get(k)
        if v is None:
            return [None] * n
        if isinstance(v, list):
            return v
        return list(struct.unpack_from(f'<{n}{FORMATS[v["componentType"]]}', binary, v['byteOffset']))
    return list(zip(*[col(k) for k in COLS]))


def main():
    codes = set(sys.argv[1:])
    ds = json.loads(CATALOG.read_text())
    ds = ds['datasets'] if isinstance(ds, dict) else ds
    sets = {}
    for d in ds:
        if d.get('type') == '建築物モデル' and d.get('lod') == '1' and d.get('format') == '3D Tiles' \
                and str(d.get('city_code')) in codes:
            key = d['url'].split('3dtiles_')[1][:5]
            if key not in sets or d.get('year', 0) > sets[key]['year']:
                sets[key] = {'url': d['url'], 'year': d.get('year', 0), 'city': str(d['city_code'])}
    OUT.mkdir(parents=True, exist_ok=True)
    for ward, info in sorted(sets.items()):
        path = OUT / f'{ward}.csv'
        if path.exists():
            print(ward, 'already there', flush=True)
            continue
        base = info['url'].rsplit('/', 1)[0] + '/'
        tiles = contents(json.loads(get(info['url']))['root'], base, [])
        seen = {}
        with ThreadPoolExecutor(4) as pool:
            for rs in pool.map(rows, tiles):
                for r in rs:
                    seen.setdefault(r[0], r)
        tmp = path.with_suffix('.part')
        with open(tmp, 'w', newline='', encoding='utf-8') as f:
            w = csv.writer(f)
            w.writerow(['gml_id', 'city_code', 'height_m', 'storeys_above', 'usage', 'total_floor_m2',
                        'bbox_area_m2', 'lon', 'lat'])
            for g, h, s, u, tfa, x, y, x0, x1, y0, y1 in seen.values():
                area = None
                if None not in (x0, x1, y0, y1):
                    area = round((x1 - x0) * 111320 * math.cos(math.radians(y)) * (y1 - y0) * 110940, 1)
                w.writerow([g, ward, h, s, u, tfa, area, x, y])
        tmp.replace(path)
        print(f'{ward} {info["year"]}: {len(tiles)} tiles, {len(seen)} buildings', flush=True)
    print('== done ==', flush=True)


if __name__ == '__main__':
    main()
