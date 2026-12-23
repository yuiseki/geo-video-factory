"""湖ごとの流域の広さと、いまの諏訪湖と同じ割合で土砂が来たら何年で埋まるかを計算する。

Data:   tmp/.cache/watershed-japan/*_z10.npz (地理院タイル dem_png ズーム 10、画素は約 125 m)、01_lakes.py の出力
Method: 海から標高の低い順に陸へ水を逆流させ (priority-flood)、陸の画素ごとに水が流れる隣の画素を決める。
        湖の画素に着く画素を、その湖の流域とする。上流に別の湖があるときは、最初に着く湖で止めた
        流域 (direct) と、上流の湖の流域も足した流域 (total) の 2 つを出す。
        埋まる年数 = 水の量 / (流域の面積 x 1 km2 あたりの年間の土砂の量)。
        土砂の量は諏訪湖で合わせる: 湖内の平均の堆積 1〜2 cm/年 (地質調査所 1995, 1997) x 湖 12.9 km2 / 流域。
        沈降、圧密、河口の三角州、洪水で湖を通り抜ける泥、浚渫は入れない。年代の予測ではなく、湖どうしの比べ方。
"""
import json
from pathlib import Path
import numpy as np
from numba import njit

REPO = Path(__file__).resolve().parents[4]
W = REPO / 'tmp/.cache/lake-suwa-depth'

# 標高 0 m どうしで触れ合う湖は、標高では向きが決まらない。実際の水のつながりで固定する
# (三方湖と菅湖は水月湖につながり、水月湖は浦見川で久々子湖へ出る)
LINK = {'三方湖': '水月湖', '菅湖': '水月湖', '水月湖': '久々子湖'}


@njit(cache=False)
def flood(dem, sea):
    """level-ordered flood with a binary heap; returns the receiver of each pixel and the visiting order"""
    h, w = dem.shape
    n = h * w
    recv = np.full(n, -1, np.int32)
    done = np.zeros(n, np.uint8)
    order = np.empty(n, np.int32)
    cap = n // 2
    hv = np.empty(cap, np.float32); hi = np.empty(cap, np.int32); m = 0
    k = 0
    for i in range(h):
        for j in range(w):
            if not sea[i, j]:
                continue
            edge = False
            for a in range(-1, 2):
                for b in range(-1, 2):
                    y, x = i + a, j + b
                    if 0 <= y < h and 0 <= x < w and not sea[y, x]:
                        edge = True
            if edge:
                p = i * w + j
                done[p] = 1
                hv[m] = -1e4; hi[m] = p
                c = m; m += 1
                while c > 0 and hv[(c - 1) // 2] > hv[c]:
                    q = (c - 1) // 2
                    hv[q], hv[c] = hv[c], hv[q]; hi[q], hi[c] = hi[c], hi[q]; c = q
    while m > 0:
        v = hv[0]; p = hi[0]
        m -= 1
        hv[0] = hv[m]; hi[0] = hi[m]
        c = 0
        while True:
            l = 2 * c + 1
            if l >= m:
                break
            if l + 1 < m and hv[l + 1] < hv[l]:
                l += 1
            if hv[c] <= hv[l]:
                break
            hv[c], hv[l] = hv[l], hv[c]; hi[c], hi[l] = hi[l], hi[c]; c = l
        order[k] = p; k += 1
        i, j = p // w, p % w
        for a in range(-1, 2):
            for b in range(-1, 2):
                y, x = i + a, j + b
                if (a or b) and 0 <= y < h and 0 <= x < w and not sea[y, x]:
                    q = y * w + x
                    if not done[q]:
                        done[q] = 1
                        recv[q] = p
                        hv[m] = max(dem[y, x], v); hi[m] = q
                        c = m; m += 1
                        while c > 0 and hv[(c - 1) // 2] > hv[c]:
                            t = (c - 1) // 2
                            hv[t], hv[c] = hv[c], hv[t]; hi[t], hi[c] = hi[c], hi[t]; c = t
    return recv, order[:k]


@njit(cache=False)
def label(recv, order, lake, area_row, w, nl):
    lab = lake.copy()
    direct = np.zeros(nl + 1)
    nxt = np.zeros((nl + 1, nl + 1))
    for p in order:
        r = recv[p]
        if lab[p] == 0 and r >= 0:
            lab[p] = lab[r]
        elif lab[p] > 0 and r >= 0 and lab[r] != lab[p]:
            nxt[lab[p], lab[r]] += 1  # 湖から出る先
        direct[lab[p]] += area_row[p // w]
    return lab, direct, nxt


def main():
    lakes = json.loads((W / 'lakes.json').read_text())
    masks = np.load(W / 'masks.npz')
    n = 2 ** 10
    for f in ('hokkaido', 'main_e', 'main_w'):
        z = np.load(REPO / f'tmp/.cache/watershed-japan/{f}_z10.npz')
        dem = z['dem']; x0, y0 = z['origin']; del z
        h, w = dem.shape
        sea = np.isnan(dem)
        lake = np.zeros(h * w, np.int32)
        ids = {}
        for i, L in enumerate(lakes, 1):
            c = (int((((1 - np.arcsinh(np.tan(np.radians(L['lat']))) / np.pi) / 2 * n) - y0) * 256),
                 int((((L['lon'] + 180) / 360 * n) - x0) * 256))
            if not (300 < c[0] < h - 300 and 300 < c[1] < w - 300):
                continue
            key = L['name'] + '_' + L['pref']
            if L['volume_km3'] and key in masks:
                q = masks[key]; r, s = q[:, 0] - y0 * 256, q[:, 1] - x0 * 256
            elif float(L['level'].split('（')[0]) > 50:  # 水深タイルが無い山の湖は、標高が平らな続きを湖とする
                from scipy import ndimage as ndi
                k = 400
                sub = dem[c[0] - k:c[0] + k, c[1] - k:c[1] + k]
                lb, _ = ndi.label(np.abs(sub - np.nanmedian(sub[k - 3:k + 4, k - 3:k + 4])) < 0.3)
                r, s = np.nonzero(lb == lb[k, k]); r += c[0] - k; s += c[1] - k
            else:
                continue
            sea[r, s] = False
            dem[r, s] = np.nanmin(np.where(np.isnan(dem[r, s]), np.inf, dem[r, s])) if np.isfinite(dem[r, s]).any() else 0
            lake[r * w + s] = i
            ids[i] = len(r)
        lat = np.degrees(np.arctan(np.sinh(np.pi * (1 - 2 * (y0 + (np.arange(h) + .5) / 256) / n))))
        area = (40075.016686 / n / 256 * np.cos(np.radians(lat))) ** 2
        recv, order = flood(dem, sea)
        lab, direct, nxt = label(recv, order, lake, area, w, len(lakes))
        down = {i: int(nxt[i].argmax()) for i in ids}
        num = {L['name']: i for i, L in enumerate(lakes, 1)}
        for a, b in LINK.items():
            if num[a] in ids and num[b] in ids:
                down[num[a]] = num[b]
        total = {i: direct[i] for i in ids}
        for i in ids:
            j, seen = down[i], {i}
            while j and j not in seen:
                total[j] += direct[i]; seen.add(j); j = down[j]
        for i in ids:
            L = lakes[i - 1]
            if L.get('catch_total'):  # 東日本と西日本の標高データの両方に入る湖。端で切れない、広いほうを採る
                if abs(L['catch_total'] / total[i] - 1) > 0.02:
                    print('2 つの標高データで流域が違う', L['name'], round(L['catch_total'], 1), round(total[i], 1))
                if L['catch_total'] >= total[i]:
                    continue
            L.update(catch_direct=float(direct[i]), catch_total=float(total[i]), down=lakes[down[i] - 1]['name'] if down[i] else None,
                     mask_px_area=ids[i] * float(area[min(h - 1, int((1 - np.arcsinh(np.tan(np.radians(L['lat']))) / np.pi) / 2 * n * 256 - y0 * 256))]))
        del recv, order, lab
    # 水深タイルが無い湖の水の量: 琵琶湖だけ公的な値 (近畿地方整備局、約 275 億 m3)
    for L in lakes:
        if L['name'] == '琵琶湖':
            L['volume_km3'] = 27.5
    S = next(L for L in lakes if L['name'] == '諏訪湖')
    land = S['catch_total'] - S['area_gsi']
    for r in (1.0, 2.0):
        print('諏訪湖で合わせた土砂の量', r, 'cm/年 ->', round(r / 100 * 12.9e6 / land), 'm3/km2/年')
    for L in lakes:
        if not L.get('catch_total') or not L['volume_km3']:
            continue
        a = L['area_gsi'] or L['area_tile']
        for k in ('direct', 'total'):
            c = max(L[f'catch_{k}'] - L.get('mask_px_area', a), 0.01)
            L[f'ratio_{k}'] = c / a
            y = 0.02 * 12.9e6 / land
            L[f'years_fast_{k}'] = L['volume_km3'] * 1e9 / (c * y)
            L[f'years_slow_{k}'] = 2 * L[f'years_fast_{k}']
    (W / 'lakes2.json').write_text(json.dumps(lakes, ensure_ascii=False, indent=1))
    for L in sorted([L for L in lakes if L.get('years_fast_total')], key=lambda L: L['years_fast_total']):
        print(L['name'], L['level'], 'A', L['area_gsi'], 'V', round(L['volume_km3'], 4), 'catch', round(L['catch_direct'], 1), round(L['catch_total'], 1),
              'ratio', round(L['ratio_total'], 1), 'yr', round(L['years_fast_total']), '-', round(L['years_slow_total']), '| direct', round(L['years_fast_direct']), '->', L['down'])
    print('no catchment:', [L['name'] for L in lakes if not L.get('catch_total')])
    print('== done ==')


if __name__ == '__main__':
    main()
