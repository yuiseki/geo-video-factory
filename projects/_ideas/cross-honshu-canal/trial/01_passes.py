"""本州で、日本海側と太平洋側 (瀬戸内海を含む) を分ける峠を、低い順に並べる。

元の標高: tmp/.cache/watershed-japan/main_{e,w}_z10.npz
  (projects/_ideas/watershed-japan/trial/watershed.py が地理院タイル dem_png ズーム 10 から作ったもの。約 125 m 四方)
細かい標高: 地理院タイル dem_png ズーム 14 (約 8 m、DEM10B)。tmp/.cache/gsi/dem_png/14 に無いタイルだけ 0.3 秒おきに取る。
方法: 1) 出口の海が違う、隣り合う 2 画素の高い方を峠の候補にする。出口の川の組ごとに、いちばん低い所を 1 つ残す。
      2) 候補のまわり約 5 km をズーム 14 で読み直し、両側の低い所をつなぐ道のうち、最高点がいちばん低い道の最高点を峠の高さとする。
出力: trial/out/passes.csv
実行 (リポジトリの根から):
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- uv run --no-project \
    --with scikit-image --with scipy --with pillow python -I projects/_ideas/cross-honshu-canal/trial/01_passes.py
"""
import csv, io, math, time, urllib.request
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
TILES = ROOT / "tmp/.cache/gsi/dem_png/14"


def ll(px, py, z):
    n = 256 * 2 ** z
    return px / n * 360 - 180, math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * py / n))))


def xy(lon, lat, z):
    n = 256 * 2 ** z
    return (lon + 180) / 360 * n, (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n


def tile(x, y):
    p = TILES / f"{x}/{y}.png"
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        try:
            p.write_bytes(urllib.request.urlopen(f"https://cyberjapandata.gsi.go.jp/xyz/dem_png/14/{x}/{y}.png", timeout=30).read())
        except urllib.error.HTTPError as e:
            if e.code != 404:
                raise
            p.write_bytes(b"")  # 海などでタイルが無い印
        time.sleep(0.3)
    if p.stat().st_size == 0:
        return np.full((256, 256), np.nan)
    a = np.asarray(Image.open(io.BytesIO(p.read_bytes())).convert("RGB")).astype(np.int64)
    v = a[..., 0] * 65536 + a[..., 1] * 256 + a[..., 2]
    h = np.where(v < 2 ** 23, v * 0.01, (v - 2 ** 24) * 0.01)
    h[v == 2 ** 23] = np.nan
    return h


def refine(lon, lat, half=2):
    """峠を中心に (2*half+1) 枚四方。峠から見て両側の谷底を、広い範囲で水が抜ける縁として探す。"""
    fx, fy = xy(lon, lat, 14)
    cx, cy = int(fx // 256), int(fy // 256)
    g = np.vstack([np.hstack([tile(x, y) for x in range(cx - half, cx + half + 1)]) for y in range(cy - half, cy + half + 1)])
    g = np.where(np.isnan(g), 0, g)
    return g, (cx - half) * 256, (cy - half) * 256


def main():
    rows = []
    for reg in ("main_w", "main_e"):
        d = np.load(ROOT / f"tmp/.cache/watershed-japan/{reg}_z10.npz")
        dem, out, sea = d["dem"], d["outlet"], d["coast_sea"]
        clon, clat = d["coast_lon"], d["coast_lat"]
        ox, oy = (int(v) * 256 for v in d["origin"])
        lab, _ = ndi.label(~np.isnan(dem), structure=np.ones((3, 3)))
        px, py = xy(135.40, 35.15, 10)  # 本州の中の 1 点 (丹波篠山の東)
        honshu = lab == lab[int(py) - oy, int(px) - ox]  # 島の中の分水界を除く
        s = np.where((out > 0) & honshu, sea[np.maximum(out - 1, 0)], 0)
        print(reg, "本州の画素", int(honshu.sum()), flush=True)
        best = {}
        for dr, dc in ((0, 1), (1, 0), (1, 1), (1, -1)):
            H, W = dem.shape
            a = (slice(0, H - dr), slice(max(0, -dc), W - max(0, dc)))
            b = (slice(dr, H), slice(max(0, dc), W - max(0, -dc)))
            m = ((s[a] == 2) & np.isin(s[b], (1, 3))) | ((s[b] == 2) & np.isin(s[a], (1, 3)))
            r, c = np.nonzero(m)
            z = np.maximum(dem[a][r, c], dem[b][r, c])
            oa, ob = out[a][r, c], out[b][r, c]
            for i in np.argsort(z):
                zz = float(z[i])
                rr, cc = r[i], c[i] + a[1].start
                lon, lat = ll(cc + ox, rr + oy, 10)
                if lat < 33.98 and lon < 131.0 or lon < 130.8 or lat > 41.6:
                    continue  # 九州と北海道
                if reg == "main_w" and lon > 135.5 or reg == "main_e" and lon <= 135.5:
                    continue
                ja, pa = (oa[i], ob[i]) if s[a][r[i], c[i]] == 2 else (ob[i], oa[i])
                k = (round(float(clon[ja - 1]), 1), round(float(clat[ja - 1]), 1), round(float(clon[pa - 1]), 1), round(float(clat[pa - 1]), 1))
                if k not in best or zz < best[k][0]:
                    best[k] = (zz, lon, lat)
        rows += [(v[0], v[1], v[2]) + k for k, v in best.items()]
    rows.sort()
    kept = []
    for r in rows:  # 5 km 以内の重なりは 1 つに
        if all(math.hypot((r[1] - q[1]) * 91, (r[2] - q[2]) * 111) > 5 for q in kept):
            kept.append(r)
        if len(kept) >= 40:
            break
    with open(HERE / "out/passes.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow("順位 粗い標高m 細かい標高m 経度 緯度 日本海の出口lon lat 太平洋側の出口lon lat".split())
        for i, r in enumerate(kept, 1):
            g, x0, y0 = refine(r[1], r[2])
            fx, fy = xy(r[1], r[2], 14)
            c0, r0 = int(fx - x0), int(fy - y0)
            # 峠の両側: 粗い流域の色を細かい画素に写し、枠の中で色ごとの最低点どうしをつなぐ
            reg = "main_w" if r[1] <= 135.5 else "main_e"
            if refine.__dict__.get("reg") != reg:
                refine.d = np.load(ROOT / f"tmp/.cache/watershed-japan/{reg}_z10.npz")
                refine.o, refine.s = refine.d["outlet"], refine.d["coast_sea"]
                refine.org = refine.d["origin"] * 256
                refine.reg = reg
            yy = ((np.arange(g.shape[0]) + y0) // 16 - refine.org[1]).astype(int)
            xx = ((np.arange(g.shape[1]) + x0) // 16 - refine.org[0]).astype(int)
            o = refine.o[np.ix_(yy, xx)]
            ss = np.where(o > 0, refine.s[np.maximum(o - 1, 0)], 0)
            A = np.where(ss == 2, g, np.inf)
            B = np.where((ss == 1) | (ss == 3), g, np.inf)
            pa, pb = np.unravel_index(A.argmin(), g.shape), np.unravel_index(B.argmin(), g.shape)
            lo, hi = max(g[pa], g[pb]), r[0] + 60
            while hi - lo > 0.1:
                m = (lo + hi) / 2
                lab, _ = ndi.label(g <= m, structure=np.ones((3, 3)))
                if lab[pa] and lab[pa] == lab[pb]:
                    hi = m
                else:
                    lo = m
            row = [i, round(r[0], 1), round(hi, 1), round(r[1], 4), round(r[2], 4)] + [round(v, 1) for v in r[3:]]
            w.writerow(row)
            print(*row, flush=True)


main()
