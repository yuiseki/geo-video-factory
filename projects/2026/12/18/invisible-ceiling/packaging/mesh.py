"""PLATEAU LOD1 の建物の三角形を、空港の標点を原点とする平らな座標 (東 m、北 m、標高 T.P. m) の npz にする。

    python -I mesh.py <city> <out.npz> W S E N   # city は trial/<city>_tilesets.txt か、下の FUKUOKA
実行: uv run --no-project --with numpy --with DracoPy --with pyarrow python -I mesh.py ...
      (ホストの規則: systemd-run で MemoryMax と CPUQuota を掛ける)

- タイルは trial/plateau_tops.py と同じ共有キャッシュ (REPO/tmp/.cache/plateau-raw/) から読む (取得済みなら通信しない)。
- 頂点は ECEF から緯度経度と楕円体高に戻し、x, y は trial/ceiling.py の _local (標点を原点とする正距円筒) で、
  z は楕円体高 - ジオイド高 N。N はタイルごとに「頂点の楕円体高の最小 - batch table の _zmin (T.P.) の最小」で測り、
  中央値を使う (福岡の範囲で N の揺れは 0.5 m 程度)。天井 (ceiling_tp) と同じ x, y, z で比べられる。
- 書くもの: tris (n, 3, 3) float32、bld (三角形ごとの建物の番号)、zmin と mh (三角形ごとに、その建物の batch table の
  _zmin と bldg:measuredHeight)、geoid (使った N)、origin (標点の経度緯度)、airport。
"""
from __future__ import annotations
import sys
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import numpy as np

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[5]
sys.path.insert(0, str(REPO / 'packages' / 'pipeline'))
sys.path.insert(0, str(HERE.parent / 'trial'))
from plateau_pp.plateau_3d import _leaf_items, _cached_fetcher, parse_b3dm, _parse_tile  # noqa: E402
from plateau_pp.plateau_3d import glb_chunks  # noqa: E402
from plateau_pp import glb_spatial as gs  # noqa: E402
from plateau_tops import read_batch  # noqa: E402
from ceiling import AIRPORTS, _local  # noqa: E402

B = 'https://assets.cms.plateau.reearth.io/assets'
FUKUOKA = [f'{B}/{p}/tileset.json' for p in (
    '39/0650bd-2980-4f07-8a33-ec9908ba8f80/40130_fukuoka-shi_city_2024_citygml_2_op_bldg_3dtiles_40133_chuo-ku_lod1',
    '19/b41be6-0ae1-4e9a-90b6-fe059b4d1ade/40130_fukuoka-shi_city_2024_citygml_2_op_bldg_3dtiles_40132_hakata-ku_lod1',
    'd4/f3cdf5-d809-4f78-97c8-26d5b8874d2b/40130_fukuoka-shi_city_2024_citygml_2_op_bldg_3dtiles_40137_sawara-ku_lod1',
    'c4/b21110-51c3-4e3b-9e72-7bdbfdd45a41/40130_fukuoka-shi_city_2024_citygml_2_op_bldg_3dtiles_40134_minami-ku_lod1',
    'd2/833c4a-acbd-476c-8fe7-c0cde4d9d579/40130_fukuoka-shi_city_2024_citygml_2_op_bldg_3dtiles_40131_higashi-ku_lod1',
    'c2/716542-908e-46dc-958e-3670dc503372/40130_fukuoka-shi_city_2024_citygml_2_op_bldg_3dtiles_40136_jonan-ku_lod1')]
AIRPORT_OF = {'fukuoka': 'RJFF', 'sendai': 'RJSS'}


def glb_parts_ids(payload, rtc):
    """plateau_mesh.glb_parts と同じ (ECEF の頂点、面) に、頂点ごとの _BATCHID を添える。"""
    import DracoPy
    doc, binary, _ = glb_chunks(payload)
    mats = gs._mesh_world_matrices(doc)
    rtc = np.asarray(rtc, float)
    for index, mesh in enumerate(doc.get('meshes', [])):
        for prim in mesh.get('primitives', []):
            ext = (prim.get('extensions') or {}).get('KHR_draco_mesh_compression')
            if ext:
                view = doc['bufferViews'][ext['bufferView']]
                start = view.get('byteOffset', 0)
                dm = DracoPy.decode(binary[start:start + view['byteLength']])
                pos = np.asarray(dm.points, np.float64).reshape(-1, 3)
                faces = np.asarray(dm.faces, np.int64).reshape(-1, 3)
                uid = ext['attributes'].get('_BATCHID')
                ids = np.asarray(dm.get_attribute_by_unique_id(uid)['data']).reshape(-1) if uid is not None else np.full(len(pos), -1)
            else:
                pos = np.array(gs._accessor_values(doc, binary, prim['attributes']['POSITION']), np.float64)
                faces = (np.array(gs._accessor_values(doc, binary, prim['indices']), np.int64).reshape(-1, 3)
                         if 'indices' in prim else np.arange(len(pos)).reshape(-1, 3))
                a = prim['attributes'].get('_BATCHID')
                ids = np.array(gs._accessor_values(doc, binary, a)).reshape(-1) if a is not None else np.full(len(pos), -1)
            for mat in mats.get(index) or [gs._identity_mat4()]:
                m4 = np.array(mat)
                w = pos @ m4[:3, :3].T + m4[:3, 3]
                yield np.c_[rtc[0] + w[:, 0], rtc[1] - w[:, 2], rtc[2] + w[:, 1]], faces, ids.astype(np.int64)


def ecef_to_geodetic(p):
    a, f = 6378137.0, 1 / 298.257222101
    e2 = f * (2 - f); b = a * (1 - f); ep2 = (a * a - b * b) / (b * b)
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    r = np.hypot(x, y)
    th = np.arctan2(z * a, r * b)
    lat = np.arctan2(z + ep2 * b * np.sin(th) ** 3, r - e2 * a * np.cos(th) ** 3)
    n = a / np.sqrt(1 - e2 * np.sin(lat) ** 2)
    h = r / np.cos(lat) - n
    return np.degrees(np.arctan2(y, x)), np.degrees(lat), h


def main():
    city, out = sys.argv[1], sys.argv[2]
    bbox = [float(v) for v in sys.argv[3:7]]
    urls = FUKUOKA if city == 'fukuoka' else [l.strip() for l in (HERE.parent / 'trial' / f'{city}_tilesets.txt').read_text().split('\n') if l.strip()]
    ap = AIRPORTS[AIRPORT_OF[city]]
    fetch = _cached_fetcher(None, None)
    items = [it for u in urls for it in _leaf_items(u, bbox, fetch)]
    print(f'{len(items)} tiles', file=sys.stderr)

    def one(it):
        raw = fetch(it['uri'])
        rows = read_batch(raw)
        zmin = [r['zmin'] for r in rows if r['zmin'] is not None]
        glb, _, rtc, _ = _parse_tile(raw, it['uri'])
        parts = []
        for ecef, faces, ids in glb_parts_ids(glb, rtc):
            lon, lat, h = ecef_to_geodetic(ecef)
            x, y = _local(ap, lon, lat)
            parts.append((np.c_[x, y, h].astype(np.float64)[faces], lon[faces[:, 0]], lat[faces[:, 0]], ids[faces[:, 0]]))
        if not parts:
            return None
        tris = np.concatenate([p[0] for p in parts])
        lon = np.concatenate([p[1] for p in parts]); lat = np.concatenate([p[2] for p in parts])
        bid = np.concatenate([p[3] for p in parts])
        # 建物ごとの属性: 底面の標高 _zmin (T.P.) と計測高さ。どちらかが無い建物は nan
        zb = np.array([r['zmin'] if r['zmin'] is not None else np.nan for r in rows], float)
        mh = np.array([r['measured_height'] if r['measured_height'] not in (None, -9999) else np.nan for r in rows], float)
        ok = (bid >= 0) & (bid < len(rows))
        a_zmin = np.where(ok, zb[np.clip(bid, 0, len(rows) - 1)], np.nan)
        a_mh = np.where(ok, mh[np.clip(bid, 0, len(rows) - 1)], np.nan)
        gid = np.where(ok, bid, -1) + 0   # タイルの中の番号。タイルをまたいで一意にするのは main で
        keep = (lon >= bbox[0]) & (lon <= bbox[2]) & (lat >= bbox[1]) & (lat <= bbox[3])
        n = tris[:, :, 2].min() - min(zmin) if zmin else np.nan
        return tris[keep], n, gid[keep], a_zmin[keep], a_mh[keep]

    with ThreadPoolExecutor(6) as ex:
        res = [r for r in ex.map(one, items) if r is not None]
    ns = np.array([r[1] for r in res]); ns = ns[np.isfinite(ns)]
    geoid = float(np.median(ns))
    print(f'geoid N median {geoid:.2f} m (p10 {np.percentile(ns, 10):.2f}, p90 {np.percentile(ns, 90):.2f}, {len(ns)} tiles)', file=sys.stderr)
    tris = np.concatenate([r[0] for r in res])
    tris[:, :, 2] -= geoid
    # 建物の番号をタイルをまたいで一意にする
    off, bld = 0, []
    for r in res:
        g = r[2]
        bld.append(np.where(g >= 0, g + off, -1))
        off += (g.max() + 1) if len(g) else 0
    bld = np.concatenate(bld)
    np.savez_compressed(out, tris=tris.astype(np.float32), bld=bld.astype(np.int64),
                        zmin=np.concatenate([r[3] for r in res]).astype(np.float32),
                        mh=np.concatenate([r[4] for r in res]).astype(np.float32),
                        geoid=geoid, origin=np.array(ap['arp']), airport=AIRPORT_OF[city])
    print(f'{len(tris)} triangles -> {out}', file=sys.stderr)
    print('== done ==')


if __name__ == '__main__':
    main()
