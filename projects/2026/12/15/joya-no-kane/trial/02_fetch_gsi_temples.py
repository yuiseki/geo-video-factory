"""国土地理院の地図記号「寺院」(電子国土基本図) を、人の住む範囲のベクトルタイルから集める。

データ: 地理院地図 Vector (最適化ベクトルタイル optimal_bvmap-v1) の z14 タイル、
        Anno レイヤーの vt_code=3232 (寺院の記号)。3231 は神社 (この企画では使わない)。
        z14 は z15、z16 の子タイルの合計とほぼ同じ数の記号を持つ (京都市中心部で 94 / 93 / 98) ので z14 で足りる。
範囲: 国勢調査 2020 の 1 km メッシュで人口のあるマスの中心を含む z14 タイル (64,938 枚)。
      人の住まないタイルにある寺は取りこぼすので、最寄りの寺までの距離は人の住む範囲の端でやや長めに出る。
方法: 1 本の接続 (keep-alive) で順番に取り、1 枚ごとに 0.1 秒空ける。中断しても続きから取れるよう、
      タイルごとの結果を tmp/.cache/joya-no-kane/gsi_temples.jsonl に 1 行ずつ足す。
出典: 国土地理院 地理院タイル (ベクトルタイル)。https://maps.gsi.go.jp/development/vt.html
使い方: systemd-run --user --scope -q -p MemoryMax=2G -p MemorySwapMax=0 -p CPUQuota=100% -- \
        uv run --no-project --with 'duckdb>=1.5.5' --with mapbox-vector-tile --with requests python -I trial/02_fetch_gsi_temples.py
"""
import duckdb, json, math, os, time, requests
import mapbox_vector_tile as mvt
REPO = '/home/yuiseki/Workspaces/repos/__yuiseki/geo-video-factory'
CACHE = f'{REPO}/tmp/.cache/joya-no-kane'
OUTF = f'{CACHE}/gsi_temples.jsonl'
Z = 14
def tiles():
    c = duckdb.connect()
    rows = c.execute("select KEY_CODE from '/sata_hdd_24tb/hf_data/__published/estat-census-mesh-2020/data/parquet/T001100.parquet'").fetchall()
    S = set(); n = 2 ** Z
    for (k,) in rows:
        k = int(k); p = k // 1000000; u = k // 10000 % 100; q = k // 1000 % 10; r = k // 100 % 10; s = k // 10 % 10; t = k % 10
        lat = p / 1.5 + q / 12 + s / 120 + 1 / 240; lon = u + 100 + r / 8 + t / 80 + 1 / 160
        S.add((int((lon + 180) / 360 * n), int((1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n)))
    return sorted(S, key=lambda a: (a[1], a[0]))
def tile2ll(x, y, px, py, ext):
    n = 2 ** Z; fx = (x + px / ext) / n; fy = (y + py / ext) / n
    return fx * 360 - 180, math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * fy))))
SESSION = requests.Session(); SESSION.headers['User-Agent'] = 'geo-research-script'
done = set()
if os.path.exists(OUTF):
    for line in open(OUTF):
        try:
            d = json.loads(line); done.add((d['x'], d['y']))
        except ValueError:
            pass  # 中断で途中まで書かれた行
todo = [t for t in tiles() if t not in done]
print('todo', len(todo), 'done', len(done), flush=True)
with open(OUTF, 'a') as f:
    for i, (x, y) in enumerate(todo):
        url = f'https://cyberjapandata.gsi.go.jp/xyz/optimal_bvmap-v1/{Z}/{x}/{y}.pbf'
        pts = []; status = 200
        for attempt in range(4):
            try:
                r = SESSION.get(url, timeout=30)
                if r.status_code == 200:
                    data = r.content; break
                status = r.status_code; data = None
                if r.status_code == 404: break
                time.sleep(5 * (attempt + 1))
            except Exception:
                status = -1; data = None; time.sleep(5 * (attempt + 1))
        if data:
            status = 200
            t = mvt.decode(data, default_options={'y_coord_down': True})
            layer = t.get('Anno')
            if layer:
                ext = layer.get('extent', 4096)
                for ft in layer['features']:
                    if ft['properties'].get('vt_code') == 3232 and ft['geometry']['type'] == 'Point':
                        px, py = ft['geometry']['coordinates']
                        if 0 <= px < ext and 0 <= py < ext:  # タイルの外の余白 (buffer) は隣のタイルで数える
                            pts.append([round(v, 6) for v in tile2ll(x, y, px, py, ext)])
        if status in (200, 404):
            f.write(json.dumps({'x': x, 'y': y, 'status': status, 'pts': pts}) + '\n')
        if i % 500 == 0:
            f.flush(); print(i, len(todo), time.strftime('%H:%M:%S'), flush=True)
        time.sleep(0.1)
print('== done ==', flush=True)
