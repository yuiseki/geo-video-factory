"""位置の決まったスキー場の、低い所、高い所、高低差、斜面の向き、距離を測る。

標高: 国土地理院 地理院タイル dem_png (ズーム 14、DEM10B)。1 枚ずつ間をあけて取り、REPO/tmp/.cache/gsi/dem_png に置く。
リフト: 手元の OSM (ODbL) の chair_lift、gondola、t-bar など。廃止のタグの付いた線も使う。
  リフトの両端の標高から、低い所と高い所を出す。リフトの上から下への向きを、長さで重みを付けて平均し、斜面の向きにする。
記事の値: ウィキペディアの基礎情報の最高地点と最低地点 (二次資料)。営業中の所で、自分で測った値と比べて使えるかを確かめる。
距離: 東京、大阪、名古屋駅とインターチェンジ (国土数値情報 N06-25 の接合部、CC BY 4.0) への直線距離。
出力: cache/measured.json
"""
import json, re, math, csv, sys, time, urllib.request, urllib.error, collections
from pathlib import Path
import numpy as np
from PIL import Image
from shapely.geometry import shape
sys.path.insert(0, str(Path(__file__).parent))
REPO = Path(__file__).resolve().parents[4]; C = REPO / 'tmp/.cache/vanished-ski-resorts'
T = REPO / 'tmp/.cache/gsi/dem_png'; Z = 14
LIFT = {'chair_lift', 'gondola', 'mixed_lift', 't-bar', 'j-bar', 'platter', 'drag_lift', 'rope_tow', 'magic_carpet', 'yes', 'cable_car'}
DEAD = ('disused:', 'abandoned:', 'removed:', 'razed:', 'was:', 'demolished:')
_t = {}


def tile(x, y):
    if (x, y) not in _t:
        p = T / f'{Z}/{x}/{y}.png'
        if not p.exists():
            for a in range(4):
                try:
                    d = urllib.request.urlopen(urllib.request.Request(f'https://cyberjapandata.gsi.go.jp/xyz/dem_png/{Z}/{x}/{y}.png', headers={'User-Agent': 'geo-video-factory/1.0'}), timeout=60).read(); break
                except urllib.error.HTTPError as e:
                    if e.code == 404: d = b''; break
                    time.sleep(3)
                except Exception: time.sleep(3)
            p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(d); time.sleep(.05)
        if p.stat().st_size == 0: _t[x, y] = None
        else:
            a = np.array(Image.open(p).convert('RGB')).astype(np.int64); v = a[..., 0] * 65536 + a[..., 1] * 256 + a[..., 2]
            _t[x, y] = np.where(v == 2 ** 23, np.nan, np.where(v > 2 ** 23, v - 2 ** 24, v) * .01)
    return _t[x, y]


def px(lat, lon):
    n = 256 * 2 ** Z
    return (lon + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n


def h(lat, lon):
    x, y = px(lat, lon); t = tile(int(x // 256), int(y // 256))
    return float('nan') if t is None else float(t[int(y % 256), int(x % 256)])


def patch(lat, lon, r):
    """点のまわり r m の標高と、1 画素の長さ (m)"""
    m = 156543.03 * math.cos(math.radians(lat)) / 2 ** Z; k = int(r / m); x, y = px(lat, lon); x, y = int(x), int(y)
    o = np.full((2 * k + 1, 2 * k + 1), np.nan)
    for tx in range((x - k) // 256, (x + k) // 256 + 1):
        for ty in range((y - k) // 256, (y + k) // 256 + 1):
            t = tile(tx, ty)
            if t is None: continue
            X0, Y0 = max(tx * 256, x - k), max(ty * 256, y - k); X1, Y1 = min(tx * 256 + 256, x + k + 1), min(ty * 256 + 256, y + k + 1)
            o[Y0 - y + k:Y1 - y + k, X0 - x + k:X1 - x + k] = t[Y0 - ty * 256:Y1 - ty * 256, X0 - tx * 256:X1 - tx * 256]
    return o, m


def km(a, b, c, d):
    p, q = math.radians(a), math.radians(c)
    return 12742 * math.asin(math.sqrt(math.sin((q - p) / 2) ** 2 + math.cos(p) * math.cos(q) * math.sin(math.radians(d - b) / 2) ** 2))


def info(head, k):
    m = re.search(r'\|\s*' + k + r'\s*=\s*([^\n]*)', head)
    if not m: return None
    v = re.sub(r'<!--.*?-->|<ref.*', '', m[1]); v = re.sub(r'(?<=\d)[,，](?=\d)', '', v); v = re.search(r'\d{2,4}', v)
    return int(v[0]) if v else None


INDOOR = {'カムイ竜ヶ崎スノーボードパーク', 'ららぽーとスキードームSSAWS', 'スキーイングイン津田沼', '豊島園インドアスキー場', 'スノーヴァ溝の口', 'スノーヴァ新横浜', 'スノーヴァ羽島', 'つま恋 ※夏季', '比叡山人工スキー場', 'アクロス重信 ※西日本唯一の屋内スキー場', 'アクロス重信', 'ビッグエア福岡', '雷山人工スキー場', '阿蘇山人工スキー場', 'とぼね人工スキー場', '軽井沢スケートセンタースノーボードパーク', '箱根ピクニックガーデン・スノーボードパーク', '千間台スキー場'}
HEAD = re.compile('方面$|^Mt.Naeba$')
FIX_CLOSED = {'赤沢スキー場', 'アルペンローズスキー場', '大岡山キッズパーク', '名色スキー場', '五ヶ瀬ハイランドスキー場'}   # 「いまの一覧」に残っているが、同じ行に閉鎖と書かれている。五ヶ瀬は 2026 年 7 月に廃止を表明
BAD = {296, 380, 610, 692, 798}   # 地名の一致が別の場所と見られるので位置を使わない
EXACT = {'千畑スキー場': (39.4852, 140.6506), 'スノーワールドタザワ': (39.7428, 140.7283), '田沢湖高原アッスルスキー場': (39.7781, 140.7654)}


def main():
    from pref import pref_of
    pages = json.loads((C / 'wp_pages.json').read_text()); coarse = json.loads((C / 'coarse.json').read_text())
    addr = {int(r['id']): r for r in csv.DictReader(open(Path(__file__).with_name('sites_address.csv')))}
    S = []
    for r in json.loads((C / 'located.json').read_text()):
        if r['name'] in INDOOR or HEAD.search(r['name']) or 'クロスカントリー' in r['name']: continue
        st = 'closed' if r['name'] in FIX_CLOSED else r['state']
        yr = min((y for y in r['years'] if y >= 1940), default=None) if st == 'closed' else None
        if r['name'].startswith('五ヶ瀬'): yr = 2026
        s = dict(id=r['id'], name=r['name'], pref=r['pref'] or '北海道', state=st, year=yr, prec='exact')
        if r.get('src'): s.update(lat=r['lat'], lon=r['lon'], src=r['src'])
        elif r['name'] in EXACT: s.update(lat=EXACT[r['name']][0], lon=EXACT[r['name']][1], src='osm跡')
        elif r['id'] in addr: s.update(lat=float(addr[r['id']]['lat']), lon=float(addr[r['id']]['lon']), src='地名', prec='coarse')
        else:
            q = coarse.get(str(r['id']))
            if q and q['nc'] == 1 and r['id'] not in BAD: s.update(lat=q['cl'][0]['y'], lon=q['cl'][0]['x'], src='OSM地名:' + q['cl'][0]['name'], prec='coarse')
            else: s.update(prec=None)
        p = pages.get(r['link'] or '')
        if p:
            a, b = info(p['head'], '最高地点'), info(p['head'], '最低地点')
            if a and b and a > b: s.update(wp_top=a, wp_base=b)
        S.append(s)
    L = []
    for l in open(C / 'osm/ski.geojsonl'):
        f = json.loads(l.strip('\x1e \n')); p = f['properties']
        if f['geometry']['type'] != 'LineString': continue
        k = p.get('aerialway'); dead = [p[d + 'aerialway'] for d in DEAD if p.get(d + 'aerialway')]
        if (k in LIFT and k != 'cable_car') or dead:
            c = f['geometry']['coordinates']; L.append((c[0][1], c[0][0], c[-1][1], c[-1][0], bool(dead)))
    ex = [s for s in S if s['prec'] == 'exact']
    own = collections.defaultdict(list)
    for a, b, c, d, dead in L:
        best = min(((min(km(a, b, s['lat'], s['lon']), km(c, d, s['lat'], s['lon'])), s['id'], s) for s in ex), key=lambda t: t[:2])
        if best[0] < 2.5 and (not dead or best[2]['state'] == 'closed' or True): own[best[1]].append((a, b, c, d, dead))
    for s in ex:
        e = []; vx = vy = 0
        for a, b, c, d, dead in own.get(s['id'], []):
            if s['state'] == 'open' and dead: continue
            p, q = h(a, b), h(c, d)
            if not (p == p and q == q): continue
            e += [p, q]
            if q < p: a, b, c, d = c, d, a, b     # a,b を低いほうに
            vx += (b - d) * math.cos(math.radians(a)); vy += a - c   # 高い所から低い所への向き
        if e: s.update(base=round(min(e), 1), top=round(max(e), 1), lifts=len(e) // 2, asp_lift=round(math.degrees(math.atan2(vx, vy)) % 360))
        o, m = patch(s['lat'], s['lon'], 500)
        if np.isfinite(o).mean() > .8:
            gy, gx = np.gradient(o, m); s['asp_dem'] = round(math.degrees(math.atan2(-np.nanmean(gx), np.nanmean(gy))) % 360)
            s['z'] = round(h(s['lat'], s['lon']))
            # 記事の高低が、実際に点のまわり 2.5 km の標高の幅に入るか
            if 'wp_top' in s:
                w, _ = patch(s['lat'], s['lon'], 2500); s['wp_ok'] = bool(np.nanmin(w) - 30 <= s['wp_base'] and s['wp_top'] <= np.nanmax(w) + 30)
    import duckdb
    sh = next((REPO / 'tmp/.cache/farthest-from-expressway/n06').rglob('UTF-8/*Joint.shp'))
    c = duckdb.connect(); c.execute('LOAD spatial')   # N06_014=9999 は供用中、N06_019 は 1 IC、2 スマートIC (3 JCT と 4 その他は除く)
    ics = c.execute(f"select ST_Y(geom), ST_X(geom) from st_read('{sh}') where N06_014=9999 and N06_019 in ('1','2')").fetchall()
    CITY = dict(東京=(35.6812, 139.7671), 大阪=(34.7025, 135.4959), 名古屋=(35.1709, 136.8815))
    geo = [s for s in S if s.get('prec')]
    for s in geo:
        dd = {k: km(s['lat'], s['lon'], *v) for k, v in CITY.items()}; s['city'] = min(dd, key=dd.get); s['city_km'] = round(dd[s['city']], 1)
        s['sapporo_km'] = round(km(s['lat'], s['lon'], 43.0687, 141.3508), 1)
        s['ic_km'] = round(min(km(s['lat'], s['lon'], *i) for i in ics), 1)
        s['near15'] = sum(1 for t in geo if t is not s and not (t['year'] and t['year'] < 1990) and km(s['lat'], s['lon'], t['lat'], t['lon']) <= 15)
    (C / 'measured.json').write_text(json.dumps(S, ensure_ascii=False, indent=0))
    print(collections.Counter((s['state'], s['prec']) for s in S)); print('IC', len(ics))
    d = [(s['top'] - s['wp_top'], s['base'] - s['wp_base'], (s['top'] - s['base']) - (s['wp_top'] - s['wp_base']), s['name']) for s in ex if s['state'] == 'open' and 'top' in s and 'wp_top' in s]
    for i, k in enumerate(('高い所', '低い所', '高低差')): v = np.array([x[i] for x in d]); print(k, 'n', len(v), '中央の差', np.median(v), '四分位', np.percentile(v, [25, 75]), '±50m 以内', round((abs(v) <= 50).mean(), 2))
    a = [abs((s['asp_lift'] - s['asp_dem'] + 180) % 360 - 180) for s in ex if 'asp_lift' in s and 'asp_dem' in s]; print('向きの差の中央', np.median(a), '45度以内', np.mean(np.array(a) <= 45), len(a))
    print('closed lifts', [(s['name'], s['lifts'], s['base'], s['top'], s.get('wp_base'), s.get('wp_top')) for s in ex if s['state'] == 'closed' and 'top' in s])


if __name__ == '__main__':
    main()
