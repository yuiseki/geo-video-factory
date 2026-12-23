"""役場、学校、駅のいちばん高い所と、昔の鉱山の街の高さ。

再現: 01_towns.py の冒頭の RUN で動かす。先に tmp/.cache/highest-towns/p29/ へ国土数値情報の次の zip を置く。
  学校 P29-23 (09、10、19、20、21、22 の 6 県。人が標高 1,000 m より上に千人規模で住む県と、その隣)、鉄道 N02-24
  役場は tmp/.cache/shinkansen-station-offset/p05/ の P05-22 (47 都道府県)
標高: 国土地理院の標高タイル (dem5a_png の z15、無ければ dem_png の z14)。点のまわり 60 m の中央値。
出力: 標準出力と research/facilities.csv
"""
import io
import json
import math
import sys
import time
import urllib.request
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image

REPO = Path(__file__).resolve().parents[4]
C = REPO / 'tmp/.cache/highest-towns'
G = REPO / 'tmp/.cache/gsi'
RES = Path(__file__).resolve().parents[1] / 'research'
memo = {}


def tile(kind, z, x, y):
    k = (kind, z, x, y)
    if k not in memo:
        p = G / kind / str(z) / str(x) / f'{y}.png'
        if not p.exists():
            p.parent.mkdir(parents=True, exist_ok=True)
            try:
                b = urllib.request.urlopen(f'https://cyberjapandata.gsi.go.jp/xyz/{kind}/{z}/{x}/{y}.png', timeout=30).read()
            except urllib.error.HTTPError as e:
                if e.code != 404:
                    raise
                b = b''
            p.write_bytes(b)
            time.sleep(.15)
        b = p.read_bytes()
        if not b:
            memo[k] = None
        else:
            a = np.asarray(Image.open(io.BytesIO(b)).convert('RGB')).astype(int)
            v = a[..., 0] * 65536 + a[..., 1] * 256 + a[..., 2]
            memo[k] = np.where(v == 8388608, np.nan, np.where(v > 8388608, v - 16777216, v) * .01)
    return memo[k]


def elev(lat, lon, rad=60):
    for kind, z in (('dem5a_png', 15), ('dem_png', 14)):
        n = 2 ** z * 256
        px = (lon + 180) / 360 * n
        py = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
        m = 40075016 * math.cos(math.radians(lat)) / n
        w = max(1, int(rad / m))
        v = []
        for yy in range(int(py) - w, int(py) + w + 1, max(1, w // 4)):
            for xx in range(int(px) - w, int(px) + w + 1, max(1, w // 4)):
                t = tile(kind, z, xx // 256, yy // 256)
                v.append(np.nan if t is None else t[yy % 256, xx % 256])
        if np.isfinite(v).mean() > .5:
            return round(float(np.nanmedian(v)), 1)
    return float('nan')


def feats(z, suffix):
    with zipfile.ZipFile(z) as f:
        nm = [n for n in f.namelist() if n.endswith(suffix)][0]
        return json.loads(f.read(nm).decode('utf-8'))['features']


def coarse(df):
    """250 m マスの平均標高で当たりを付ける。"""
    g = pd.read_csv(REPO / 'tmp/.cache/lowland-population/g04d.csv', dtype={'code10': str}, usecols=['code10', 'elev_mean'])
    g = g.dropna().set_index('code10').elev_mean

    def code(la, lo):
        r, c = int(la * 480), int((lo - 100) * 320)
        q1, q2 = (r // 2 % 2) * 2 + c // 2 % 2 + 1, (r % 2) * 2 + c % 2 + 1
        return f'{r // 320:02d}{c // 320:02d}{r % 320 // 40}{c % 320 // 40}{r % 40 // 4}{c % 40 // 4}{q1}{q2}'
    df['e0'] = [g.get(code(a, b), np.nan) for a, b in zip(df.lat, df.lon)]
    return df


def main():
    out = []
    # 役場 (P05_002 = 1 は本庁)
    r = []
    for z in sorted((REPO / 'tmp/.cache/shinkansen-station-offset/p05').glob('P05-22_*.zip')):
        for f in feats(z, '.geojson'):
            p = f['properties']
            if p['P05_002'] == '1':
                lo, la = f['geometry']['coordinates']
                r.append(dict(kind='役場', name=p['P05_003'], addr=p['P05_004'], lat=la, lon=lo))
    d = coarse(pd.DataFrame(r))
    print('本庁', len(d))
    out.append(d.nlargest(14, 'e0'))
    ci = d[d.name.str.contains('市役所|市本庁|市庁')].nlargest(6, 'e0').assign(kind='市役所')
    out.append(ci)
    # 学校
    r = []
    for z in sorted((C / 'p29').glob('P29*.zip')):
        for f in feats(z, '.geojson'):
            p = f['properties']
            lo, la = f['geometry']['coordinates'][:2]
            r.append(dict(kind='学校' + str(p.get('P29_003')), name=p.get('P29_004'), addr=p.get('P29_005'), lat=la, lon=lo, closed=p.get('P29_007')))
    d = coarse(pd.DataFrame(r))
    print(d.kind.value_counts().to_string())
    for k in ('16001', '16002', '16003', '16004', '16007', '16012'):
        out.append(d[d.kind == '学校' + k].nlargest(5, 'e0'))
    # 駅
    r = []
    for f in feats(C / 'p29/N02-24.zip', 'Station.geojson'):
        p = f['properties']
        c = np.array(f['geometry']['coordinates'])
        lo, la = c[len(c) // 2]
        r.append(dict(kind='駅', name=p['N02_005'], addr=p['N02_004'] + ' ' + p['N02_003'], typ=p['N02_001'], lat=la, lon=lo))
    d = coarse(pd.DataFrame(r))
    print('駅の区分', d.typ.value_counts().to_dict())
    out.append(d.nlargest(40, 'e0'))
    # 昔の鉱山の街 (代表の 1 点。座標は国土地理院の地図で読んだ、街の跡のおおよその中心)
    old = [('小串鉱山', 36.6133, 138.4650), ('松尾鉱山 緑ヶ丘', 39.9380, 140.9360), ('旧別子 (小学校跡のあたり)', 33.8690, 133.3130),
           ('東平', 33.8790, 133.3170)]
    print(pd.DataFrame([dict(n=n, e=elev(a, b)) for n, a, b in old]).to_string())
    x = pd.concat(out)
    x['e'] = [elev(a, b) for a, b in zip(x.lat, x.lon)]
    x = x.sort_values(['kind', 'e'], ascending=[True, False])
    print(x[['kind', 'name', 'addr', 'e0', 'e', 'lat', 'lon', 'typ']].to_string(index=False))
    x[['kind', 'name', 'addr', 'e']].to_csv(RES / 'facilities.csv', index=False)


if __name__ == '__main__':
    main()
