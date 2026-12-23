"""国土地理院が水深を測った湖について、面積、平均の深さ、水の量を出す。

再現の手順 (リポジトリの根から、順に):
  1. 国土地理院「調査実施湖沼一覧」(https://www.gsi.go.jp/kankyochiri/koshouchousa-list.html) を読み、
     tmp/.cache/lake-suwa-depth/gsi_list.json に rows (表の行) と links (地理院地図の位置) を保存する。
  2. python3 01_lakes.py      湖水深タイル (地理院タイル lakedepth、ズーム 14) を取り、湖ごとに集計する
  3. python3 02_catchments.py 標高データで流域を求め、埋まるまでの年数を計算する
  4. python3 03_figures.py    確認用の図を描く
どれも systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- で囲む。

出力: tmp/.cache/lake-suwa-depth/lakes.json、masks.npz
出典: 国土地理院 湖沼調査、地理院タイル (出典の記載で商用可)
"""
import io, json, math, re, time, urllib.request, urllib.error
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from skimage.segmentation import watershed

REPO = Path(__file__).resolve().parents[4]
W = REPO / 'tmp/.cache/lake-suwa-depth'
TILES = W / 'lakedepth'
Z = 14


def tile(x, y):
    p = TILES / f'{x}/{y}.png'
    if not p.exists():
        try:
            req = urllib.request.Request(f'https://cyberjapandata.gsi.go.jp/xyz/lakedepth/{Z}/{x}/{y}.png',
                                         headers={'User-Agent': 'geo-video-factory/1.0'})
            data = urllib.request.urlopen(req, timeout=60).read()
        except urllib.error.HTTPError as e:
            if e.code != 404:
                raise
            data = b''
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(data)
        time.sleep(0.05)
    b = p.read_bytes()
    out = np.full((256, 256), np.nan, np.float32)
    if b:
        a = np.asarray(Image.open(io.BytesIO(b)).convert('RGB')).astype(np.int64)
        r = (a[..., 0] << 16) | (a[..., 1] << 8) | a[..., 2]
        ok = r != 2 ** 23
        out[ok] = (np.where(r > 2 ** 23, r - 2 ** 24, r) * 0.01)[ok]
        out[out < -50] = np.nan  # 能取湖にだけある大きな負の値は無効とみなす
    return out


def lonlat_px(lon, lat, n):
    return (lon + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n


def main():
    d = json.loads((W / 'gsi_list.json').read_text())
    rows, links = d['rows'], [l for l in d['links']]
    names = [re.sub(r'[＊*\\].*', '', r[0]) for r in rows]
    i_konuma = next(i for i, r in enumerate(rows) if r[0].startswith('小沼'))
    links.insert(i_konuma, links[i_konuma - 1])  # 大沼と小沼は 1 つのリンク
    res, masks = [], {}
    for r, name, l in zip(rows, names, links):
        lat, lon = map(float, re.search(r'#\d+/([\d.]+)/([\d.]+)', l).groups())
        n = 2 ** Z
        fx = (lon + 180) / 360 * n
        fy = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
        rec = dict(name=name, area_gsi=None if r[2] == '-' else float(r[2]), level=r[3],
                   depth_gsi=float(r[4].strip('()')), pref=r[5], survey=r[6], lon=lon, lat=lat, volume_km3=None)
        seen, todo = {}, [(int(fx) + a, int(fy) + b) for a in (-1, 0, 1) for b in (-1, 0, 1)]
        while todo and len(seen) < 900:
            t = todo.pop()
            if t in seen:
                continue
            a = tile(*t)
            seen[t] = a
            v = ~np.isnan(a)
            for edge, dx, dy in ((v[0], 0, -1), (v[-1], 0, 1), (v[:, 0], -1, 0), (v[:, -1], 1, 0)):
                if edge.any():
                    todo.append((t[0] + dx, t[1] + dy))
        xs, ys = [t[0] for t in seen], [t[1] for t in seen]
        x0, y0 = min(xs), min(ys)
        g = np.full(((max(ys) - y0 + 1) * 256, (max(xs) - x0 + 1) * 256), np.nan, np.float32)
        for (x, y), a in seen.items():
            g[(y - y0) * 256:(y - y0 + 1) * 256, (x - x0) * 256:(x - x0 + 1) * 256] = a
        v = ~np.isnan(g)
        # 水路でつながる湖 (水月湖と菅湖と三方湖、大沼と小沼など) は、岸からの距離で分ける
        seeds = np.zeros(g.shape, np.int32)
        me = 0
        for j, l2 in enumerate(links, 1):
            la2, lo2 = map(float, re.search(r'#\d+/([\d.]+)/([\d.]+)', l2).groups())
            a2, b2 = lonlat_px(lo2, la2, n)
            r2, c2 = int((b2 - y0) * 256), int((a2 - x0) * 256)
            if not (0 <= r2 < g.shape[0] and 0 <= c2 < g.shape[1]) or (l2 == l and j - 1 != rows.index(r) and me):
                continue
            q, s = np.ogrid[:g.shape[0], :g.shape[1]]
            near = v & ((q - r2) ** 2 + (s - c2) ** 2 <= 60 ** 2)
            if near.any() and not (seeds[near] > 0).any():
                d2 = np.where(near, (q - r2) ** 2 + (s - c2) ** 2, 10 ** 9)
                seeds[np.unravel_index(d2.argmin(), d2.shape)] = j
                if l2 == l:
                    me = j
        lab = watershed(-ndi.distance_transform_edt(v), seeds, mask=v, connectivity=2) if me else np.zeros(g.shape, int)
        if me:
            m = lab == me
            rr = np.nonzero(m)[0]
            la = np.arctan(np.sinh(np.pi * (1 - 2 * (y0 + (rr + 0.5) / 256) / n)))
            px = (40075016.686 / n / 256 * np.cos(la)) ** 2
            h = g[m]
            rec.update(area_tile=float(px.sum() / 1e6), mean_depth=float((h * px).sum() / px.sum()),
                       max_tile=float(h.max()), volume_km3=float((h * px).sum() / 1e9))
            q, s = np.nonzero(m)
            masks[name + '_' + r[5]] = np.unique(np.stack([(y0 * 256 + q) // 16, (x0 * 256 + s) // 16], 1), axis=0)
        res.append(rec)
        print(name, rec['area_gsi'], round(rec.get('area_tile', 0), 2), rec['depth_gsi'], round(rec.get('max_tile', 0), 1),
              'mean', round(rec.get('mean_depth', 0), 1), flush=True)
    (W / 'lakes.json').write_text(json.dumps(res, ensure_ascii=False, indent=1))
    np.savez_compressed(W / 'masks.npz', **masks)
    print('== done ==')


if __name__ == '__main__':
    main()
