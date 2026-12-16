"""Floor attributes of every building of Tokyo's 23 wards, from PLATEAU's LOD1 3D Tiles (2025).

Adapted from projects/_ideas/stack-tokyo-buildings/trial/fetch_heights.py (same catalog, same reading of the b3dm
batch table head by HTTP Range, and of the EXT_structural_metadata table of the glb wards). It adds the columns
needed for floor area: storeys below ground, the floor-area conversion factor that Tokyo's urban planning survey
uses (延べ面積換算係数, 0.8 to 1.0), and the designated floor-area and coverage ratios of the zoning.
A building can appear in more than one tile of the hierarchy, so rows are kept once per gml_id.

Floor area of a building is then roof_area_m2 (buildingRoofEdgeArea, the footprint on the map) x storeys_above
x factor; see floor_area.py.

Output: <out_dir>/<city_code>.csv with
  gml_id, city_code, height_m, storeys_above, storeys_below, usage, roof_area_m2, floor_factor,
  far_pct, bcr_pct, lon, lat

Usage: python -I fetch_floor_attrs.py <out_dir> [city_code ...]   (default: 13101 to 13123)
"""
import csv
import json
import struct
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

CATALOG = 'https://api.plateauview.mlit.go.jp/datacatalog/plateau-datasets'
WARDS = [str(c) for c in range(13101, 13124)]
FORMATS = {'BYTE': 'b', 'UNSIGNED_BYTE': 'B', 'SHORT': 'h', 'UNSIGNED_SHORT': 'H', 'INT': 'i',
           'UNSIGNED_INT': 'I', 'FLOAT': 'f', 'DOUBLE': 'd'}
UA = {'User-Agent': 'geo-video-factory research (PLATEAU attributes)'}


def get(url, byte_range=None, tries=4):
    headers = dict(UA)
    if byte_range:
        headers['Range'] = f'bytes={byte_range[0]}-{byte_range[1]}'
    for i in range(tries):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=120) as r:
                return r.read()
        except Exception:
            if i == tries - 1:
                raise
            time.sleep(2 ** i)


def lod1_tilesets(codes):
    data = json.loads(get(CATALOG))['datasets']
    out = {}
    for d in data:
        if d.get('type') == '建築物モデル' and d.get('lod') == '1' and d.get('format') == '3D Tiles' \
                and str(d.get('city_code')) in codes:
            prev = out.get(str(d['city_code']))
            if prev is None or d.get('year', 0) > prev['year']:
                out[str(d['city_code'])] = {'url': d['url'], 'year': d.get('year', 0), 'city': d.get('city')}
    return out


def contents(node, base, acc):
    uri = (node.get('content') or {}).get('uri')
    if uri:
        acc.append(base + uri)
    for child in node.get('children', []):
        contents(child, base, acc)
    return acc


COLUMNS = ('gml_id', 'city_code', 'bldg:measuredHeight', 'bldg:storeysAboveGround', 'bldg:storeysBelowGround',
           'bldg:usage', 'uro:BuildingDetailAttribute_uro:buildingRoofEdgeArea', '延べ面積換算係数',
           'uro:BuildingDetailAttribute_uro:specifiedFloorAreaRate',
           'uro:BuildingDetailAttribute_uro:specifiedBuildingCoverageRate', '_x', '_y')
META_FORMATS = {'INT8': 'b', 'UINT8': 'B', 'INT16': 'h', 'UINT16': 'H', 'INT32': 'i', 'UINT32': 'I',
                'INT64': 'q', 'UINT64': 'Q', 'FLOAT32': 'f', 'FLOAT64': 'd'}


def glb_rows(url):
    """3D Tiles 1.1 (the wards' own 2025 data): the attributes are an EXT_structural_metadata property table."""
    blob = get(url)
    json_len = struct.unpack_from('<I', blob, 12)[0]
    doc = json.loads(blob[20:20 + json_len])
    o = 20 + json_len
    bin_len = struct.unpack_from('<I', blob, o)[0]
    binary = blob[o + 8:o + 8 + bin_len]
    ext = doc['extensions']['EXT_structural_metadata']
    rows = []
    for table in ext['propertyTables']:
        n = table['count']
        cls = ext['schema']['classes'][table['class']]['properties']

        def view(i):
            bv = doc['bufferViews'][i]
            start = bv.get('byteOffset', 0)
            return binary[start:start + bv['byteLength']]

        def column(name):
            prop = table['properties'].get(name)
            if prop is None:
                return [None] * n
            kind = cls[name]
            if kind['type'] == 'STRING':
                offs_fmt = META_FORMATS[prop.get('stringOffsetType', 'UINT32')]
                offs = struct.unpack(f'<{n + 1}{offs_fmt}', view(prop['stringOffsets'])[:(n + 1) * struct.calcsize(offs_fmt)])
                data = view(prop['values'])
                return [data[offs[i]:offs[i + 1]].decode('utf-8') for i in range(n)]
            fmt = META_FORMATS[kind['componentType']]
            return list(struct.unpack(f'<{n}{fmt}', view(prop['values'])[:n * struct.calcsize(fmt)]))

        rows += list(zip(*[column(k) for k in COLUMNS]))
    return rows


def batch_rows(url):
    if url.endswith('.glb'):
        return glb_rows(url)
    head = get(url, (0, 27))
    magic, _, _, ftj, ftb, btj, btb = struct.unpack('<4sIIIIII', head)
    if magic != b'b3dm':
        raise ValueError(f'not a b3dm: {url}')
    blob = get(url, (0, 28 + ftj + ftb + btj + btb - 1))
    n = json.loads(blob[28:28 + ftj])['BATCH_LENGTH']
    o = 28 + ftj + ftb
    bt = json.loads(blob[o:o + btj])
    binary = blob[o + btj:o + btj + btb]

    def column(name):
        v = bt.get(name)
        if v is None:
            return [None] * n
        if isinstance(v, list):
            return v
        assert v['type'] == 'SCALAR', (name, v)
        fmt = FORMATS[v['componentType']]
        return list(struct.unpack_from(f'<{n}{fmt}', binary, v['byteOffset']))

    return list(zip(*[column(k) for k in COLUMNS]))


def ward(code, info, out_dir):
    base = info['url'].rsplit('/', 1)[0] + '/'
    tiles = contents(json.loads(get(info['url']))['root'], base, [])
    seen = {}
    with ThreadPoolExecutor(4) as pool:
        for rows in pool.map(batch_rows, tiles):
            for r in rows:
                seen.setdefault(r[0], r)
    path = out_dir / f'{code}.csv'
    with open(path, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['gml_id', 'city_code', 'height_m', 'storeys_above', 'storeys_below', 'usage', 'roof_area_m2',
                    'floor_factor', 'far_pct', 'bcr_pct', 'lon', 'lat'])
        w.writerows(seen.values())
    print(f'{code} {info["city"]} {info["year"]}: {len(tiles)} tiles, {len(seen)} buildings', flush=True)


def main():
    out_dir = Path(sys.argv[1])
    out_dir.mkdir(parents=True, exist_ok=True)
    codes = sys.argv[2:] or WARDS
    sets = lod1_tilesets(set(codes))
    missing = sorted(set(codes) - set(sets))
    if missing:
        raise SystemExit(f'no LOD1 tileset in the catalog for {missing}')
    for code in codes:
        if (out_dir / f'{code}.csv').exists():
            print(f'{code}: already there', flush=True)
            continue
        ward(code, sets[code], out_dir)
    print('== done ==', flush=True)


if __name__ == '__main__':
    main()
