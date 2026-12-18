"""PLATEAU の LOD1 3D Tiles (b3dm) の batch table から、建物ごとの位置と高さを表にする。

データ: PLATEAU 3D Tiles (国土交通省 Project PLATEAU、api.plateauview.mlit.go.jp/datacatalog/3dtiles/<県>-bldg-lod1-<年>/tileset.json
        から辿れる市区ごとの tileset)。取得は REPO/packages/pipeline/shared_cache.py の共有キャッシュ
        (REPO/tmp/.cache/plateau-raw/) を通す。
方法: bbox に交わる葉の b3dm を取り、batch table の JSON と binary から、gml_id, _x(経度), _y(緯度),
      _zmin, _zmax (楕円体高, m), bldg:measuredHeight, 階数, 用途, 建築年を読む。Draco の形状は解かない。
      _zmax - geoid 高 = 建物の頂部の標高 (T.P.)。ジオイド高は airports.py 側で地理院のジオイド計算で入れる。
使い方:
  python3 plateau_tops.py <tileset.json URL> W S E N <out.parquet>
  例: python3 plateau_tops.py https://assets.cms.plateau.reearth.io/.../40133_chuo-ku_lod1/tileset.json 130.33 33.55 130.50 33.63 out.parquet
"""
from __future__ import annotations
import sys, json, struct
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parents[6] / 'packages' / 'pipeline'))
from plateau_pp.plateau_3d import _leaf_items, _cached_fetcher

TYPES = {'DOUBLE': 'd', 'FLOAT': 'f', 'SHORT': 'h', 'UNSIGNED_SHORT': 'H', 'BYTE': 'b', 'UNSIGNED_BYTE': 'B', 'INT': 'i', 'UNSIGNED_INT': 'I'}
WANT = {'gml_id': 'gml_id', '_x': 'lon', '_y': 'lat', '_zmin': 'zmin', '_zmax': 'zmax', 'bldg:measuredHeight': 'measured_height',
        'bldg:storeysAboveGround': 'storeys', 'bldg:usage': 'usage', 'bldg:yearOfConstruction': 'year',
        'uro:BuildingIDAttribute_uro:buildingID': 'building_id', 'city_code': 'city_code'}


def read_batch(raw: bytes) -> list[dict]:
    magic, version, length, fj, fb, bj, bb = struct.unpack_from('<4sIIIIII', raw)
    assert magic == b'b3dm'
    feat = json.loads(raw[28:28 + fj].rstrip(b' \0'))
    n = feat['BATCH_LENGTH']
    o = 28 + fj + fb
    batch = json.loads(raw[o:o + bj].rstrip(b' \0'))
    binary = raw[o + bj:o + bj + bb]
    cols = {}
    for key, name in WANT.items():
        v = batch.get(key)
        if isinstance(v, list):
            cols[name] = v
        elif isinstance(v, dict) and 'byteOffset' in v:
            code = TYPES[v['componentType']]
            cols[name] = list(struct.unpack_from('<' + code * n, binary, v['byteOffset']))
        else:
            cols[name] = [None] * n
    return [{k: cols[k][i] for k in cols} for i in range(n)]


def main():
    url, w, s, e, n, out = sys.argv[1], *map(float, sys.argv[2:6]), sys.argv[6]
    fetch0 = _cached_fetcher(None, None)

    def fetch(u, tries=4):   # 通信の一時的な失敗は間隔を空けて取り直す
        import time
        for i in range(tries):
            try:
                return fetch0(u)
            except Exception:
                if i == tries - 1:
                    raise
                time.sleep(5 * (i + 1))
    items = _leaf_items(url, [w, s, e, n], fetch)
    print(f'{len(items)} tiles', file=sys.stderr)
    rows = []
    with ThreadPoolExecutor(3) as pool:
        for recs in pool.map(lambda it: read_batch(fetch(it['uri'])), items):
            rows.extend(r for r in recs if r['lon'] is not None and w <= r['lon'] <= e and s <= r['lat'] <= n)
    import pandas as pd
    df = pd.DataFrame(rows).drop_duplicates('gml_id')
    for c in ['measured_height', 'storeys', 'year']:
        df[c] = pd.to_numeric(df[c], errors='coerce')
    df.loc[df.measured_height < 0, 'measured_height'] = None
    df.loc[df.storeys > 999, 'storeys'] = None
    df.to_parquet(out)
    print(len(df), 'buildings ->', out, file=sys.stderr)


if __name__ == '__main__':
    main()
