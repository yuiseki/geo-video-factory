"""PLATEAU++ の範囲 (manifest.json と models/*.glb、見た目は焼き込み済み) を pyvista のメッシュにする。

座標は packaging/scene.py と同じ (空港の標点を原点とする x 東、y 北、z は T.P.)。GLB の頂点は RTC 中心からの
ECEF のずれで、glTF の Y-up の順 (ecef = rtc + (x, -z, y))。PLATEAU の建物の高さは楕円体高なので、
福岡のジオイド高 (mesh.py で測った中央値 32.55 m) を引く。補った建物 (proxy) は、PLATEAU++ v0.3.0 までは
東京のジオイド高 36.7 m で楕円体高にしていたので、その版の範囲ではその分を引く (v0.3.1 で直った)。

    load(box_dir) -> [(pv.PolyData (tcoords と 'rgb' つき), np.ndarray 画像 or None, kind), ...]
"""
from __future__ import annotations

import io
import json
import struct
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'packaging'))
sys.path.insert(0, str(HERE.parent / 'trial'))
from ceiling import AIRPORTS, _local  # noqa: E402

GEOID_FUKUOKA = 32.55
GEOID_PP_PROXY = 36.7       # PLATEAU++ v0.3.0 までの補完の建物 (東京の値)
_CT = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}
_N = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}


def ecef_to_geodetic(p):
    a, f = 6378137.0, 1 / 298.257222101
    e2 = f * (2 - f); b = a * (1 - f); ep2 = (a * a - b * b) / (b * b)
    x, y, z = p[:, 0], p[:, 1], p[:, 2]
    r = np.hypot(x, y)
    th = np.arctan2(z * a, r * b)
    lat = np.arctan2(z + ep2 * b * np.sin(th) ** 3, r - e2 * a * np.cos(th) ** 3)
    n = a / np.sqrt(1 - e2 * np.sin(lat) ** 2)
    return np.degrees(np.arctan2(y, x)), np.degrees(lat), r / np.cos(lat) - n


def _glb(path: Path):
    b = path.read_bytes()
    n = struct.unpack('<I', b[12:16])[0]
    doc = json.loads(b[20:20 + n])
    m = struct.unpack('<I', b[20 + n:24 + n])[0]
    return doc, b[28 + n:28 + n + m]


def _acc(doc, binary, i):
    a = doc['accessors'][i]
    v = doc['bufferViews'][a['bufferView']]
    dt = np.dtype(_CT[a['componentType']])
    k = _N[a['type']]
    start = v.get('byteOffset', 0) + a.get('byteOffset', 0)
    stride = v.get('byteStride', 0)
    if stride and stride != dt.itemsize * k:
        raw = np.frombuffer(binary, np.uint8, count=stride * a['count'], offset=start).reshape(-1, stride)
        out = raw[:, :dt.itemsize * k].copy().view(dt).reshape(-1, k)
    else:
        out = np.frombuffer(binary, dt, count=a['count'] * k, offset=start).reshape(-1, k)
    if a.get('normalized'):
        out = out.astype(np.float32) / np.iinfo(dt).max
    return out


def load(box: Path, ap=AIRPORTS['RJFF']):
    import pyvista as pv
    man = json.loads((box / 'manifest.json').read_text())
    old_proxy = man.get('plateau_pp', {}).get('version') == '0.3.0'
    parts = []
    for tile in man['tiles']:
        path = box / tile['glb']
        if tile.get('kind') == 'city-shadow' or 'city-shadow' in path.name:
            continue                              # 影は地面にかける幕で、形ではない (plateau_mesh.py と同じく外す)
        kind = 'proxy' if tile.get('kind') == 'city-proxy' or 'proxy' in path.name else 'plateau'
        doc, binary = _glb(path)
        imgs = []
        for im in doc.get('images', []):
            v = doc['bufferViews'][im['bufferView']]
            data = binary[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]
            imgs.append(np.asarray(Image.open(io.BytesIO(data)).convert('RGB')))
        rtc = np.array(tile['rtc'])
        geoid = GEOID_PP_PROXY if kind == 'proxy' and old_proxy else GEOID_FUKUOKA
        for mesh in doc['meshes']:
            for prim in mesh['primitives']:
                at = prim['attributes']
                p = _acc(doc, binary, at['POSITION']).astype(np.float64)
                ecef = rtc + np.c_[p[:, 0], -p[:, 2], p[:, 1]]
                lon, lat, h = ecef_to_geodetic(ecef)
                x, y = _local(ap, lon, lat)
                pts = np.c_[x, y, h - geoid]
                if prim.get('mode', 4) != 4:
                    continue                      # 三角形だけ (線や点は描かない)
                idx = (_acc(doc, binary, prim['indices']).reshape(-1, 3).astype(np.int64) if 'indices' in prim
                       else np.arange(len(pts)).reshape(-1, 3))
                poly = pv.PolyData(pts, np.c_[np.full(len(idx), 3), idx].ravel())
                if 'COLOR_0' in at:
                    c = _acc(doc, binary, at['COLOR_0'])[:, :3]
                    c = c if c.dtype != np.float32 or c.max() > 1.001 else c * 255
                    poly.point_data['rgb'] = np.clip(c, 0, 255).astype(np.uint8)
                img = None
                mat = doc['materials'][prim['material']] if 'material' in prim else {}
                tex = mat.get('pbrMetallicRoughness', {}).get('baseColorTexture')
                if tex is not None and 'TEXCOORD_0' in at:
                    uv = _acc(doc, binary, at['TEXCOORD_0']).astype(np.float32).copy()
                    uv[:, 1] = 1 - uv[:, 1]       # glTF は上が v=0、VTK は下が v=0
                    poly.active_texture_coordinates = uv
                    img = imgs[doc['textures'][tex['index']]['source']]
                poly.point_data['bid'] = _acc(doc, binary, at['_BATCHID'])[:, 0].astype(np.int32) if '_BATCHID' in at \
                    else np.zeros(len(pts), np.int32)
                parts.append((poly, img, kind, tile.get('ids', [])))
    return parts


def building_tops(parts):
    """建物ごとの頂部 (T.P.) と中心 (x, y)。建物は部品をまたいでもタイルの ID (無ければ (部品, _BATCHID)) でまとめる。"""
    top, sx, sy, sn = {}, {}, {}, {}
    for pi, (poly, _, _, ids) in enumerate(parts):
        tri = poly.faces.reshape(-1, 4)[:, 1:]
        v = poly.points[tri]
        b = poly.point_data['bid'][tri[:, 0]]
        order = np.argsort(b, kind='stable')
        ub, start = np.unique(b[order], return_index=True)
        for u, s, e in zip(ub, start, list(start[1:]) + [len(order)]):
            vv = v[order[s:e]].reshape(-1, 3)
            k = ids[u] if u < len(ids) else (pi, int(u))
            top[k] = max(top.get(k, -1e9), float(vv[:, 2].max()))
            sx[k] = sx.get(k, 0.0) + float(vv[:, 0].sum()); sy[k] = sy.get(k, 0.0) + float(vv[:, 1].sum())
            sn[k] = sn.get(k, 0) + len(vv)
    keys = list(top)
    return (keys, np.array([top[k] for k in keys]), np.array([sx[k] / sn[k] for k in keys]),
            np.array([sy[k] / sn[k] for k in keys]))


def find_box(bbox, version='0.3.1'):
    """PLATEAU++ の範囲を bbox_degrees で探す (作った範囲の鍵はハッシュなので)。"""
    root = HERE.parents[5] / 'tmp' / '.cache' / 'plateau-pp' / f'v{version}' / 'boxes'
    for m in sorted(root.glob('*/manifest.json')):
        if [round(v, 6) for v in json.loads(m.read_text())['bbox_degrees']] == [round(v, 6) for v in bbox]:
            return m.parent
    raise FileNotFoundError(f'PLATEAU++ v{version} {bbox} がまだ無い')
