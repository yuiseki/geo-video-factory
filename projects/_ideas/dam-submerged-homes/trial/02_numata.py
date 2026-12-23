"""造られなかった沼田ダムの湖を、いまの標高の上に置き直す。

再現の手順 (リポジトリの根で実行する):
1. 計画の諸元は産業計画会議の第 8 次勧告「東京の水は利根川から」(1959) から取った。
   満水位は標高 375 m、河床からの高さは 125 m、総貯水量は 9.0 億 m3、水没面積は約 2,200 ha。
2. 標高は国土地理院の標高タイル (DEM10B、dem_png、ズーム 14)。無いタイルは 1 枚ずつ間をあけて取る。
3. 人口は 2020 年国勢調査の 250 m メッシュ (T001102、JGD2000)。
   1 つのメッシュの中で、標高 375 m 以下で湖につながる画素の割合だけ、人が水面の下に住むとみなす。
4. python3 projects/_ideas/dam-submerged-homes/trial/02_numata.py <T001102.parquet の場所>
   先に --scan を付けて走らせると、ダム地点の候補の谷幅が出る。
"""
import io
import math
import sys
import time
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image
from scipy import ndimage

ROOT = Path(__file__).resolve().parents[4]
TILES = ROOT / "tmp/.cache/gsi/dem_png/14"
Z = 14
LEVEL = 375.0
PREF = "10"  # 群馬県
W, S, E, N = 138.92, 36.56, 139.16, 36.80


def px(lat, lon):
    n = 256 * 2 ** Z
    return ((lon + 180) / 360 * n,
            (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n)


def dem():
    x0, y0 = (int(v // 256) for v in px(N, W))
    x1, y1 = (int(v // 256) for v in px(S, E))
    out = np.full(((y1 - y0 + 1) * 256, (x1 - x0 + 1) * 256), np.nan)
    for x in range(x0, x1 + 1):
        for y in range(y0, y1 + 1):
            p = TILES / str(x) / f"{y}.png"
            if not p.exists():
                p.parent.mkdir(parents=True, exist_ok=True)
                u = f"https://cyberjapandata.gsi.go.jp/xyz/dem_png/{Z}/{x}/{y}.png"
                p.write_bytes(urllib.request.urlopen(u, timeout=30).read())
                time.sleep(0.2)
            a = np.asarray(Image.open(io.BytesIO(p.read_bytes())).convert("RGB")).astype(np.int64)
            v = a[..., 0] * 65536 + a[..., 1] * 256 + a[..., 2]
            h = np.where(v < 2 ** 23, v * 0.01, (v - 2 ** 24) * 0.01)
            h[v == 2 ** 23] = np.nan
            out[(y - y0) * 256:(y - y0 + 1) * 256, (x - x0) * 256:(x - x0 + 1) * 256] = h
    return out, x0 * 256, y0 * 256


def lake(h, ox, oy, dam, seed, level=LEVEL):
    """dam は堤の線の両端 (緯度、経度)。線を壁にして、上流の seed につながる低い所を湖にする。"""
    wall = np.zeros(h.shape, bool)
    (ax, ay), (bx, by) = px(*dam[0]), px(*dam[1])
    for t in np.linspace(0, 1, 4000):
        c, r = int(ax + (bx - ax) * t - ox), int(ay + (by - ay) * t - oy)
        wall[r - 1:r + 2, c - 1:c + 2] = True
    lab, _ = ndimage.label((h <= level) & ~wall)
    sx, sy = px(*seed)
    k = lab[int(sy - oy), int(sx - ox)]
    assert k > 0, "起点が水面より高い"
    m = lab == k
    edge = m[0].any() or m[-1].any() or m[:, 0].any() or m[:, -1].any()
    return m, edge


# 勧告のダム地点は「沼田市の南で両岸が狭くなっている」所、天端の長さ 633 m。
# --scan で谷底が標高 250 m 台、標高 375 m での谷の幅が 600 m 前後の所を探し、北緯 36.580 度の付近に置いた。
# 正確なダム地点の図は手元に無いので、堤の位置は仮定である。
DAM = ((36.5800, 139.0400), (36.5800, 139.0600))
SEED = (36.6360, 139.0330)

if __name__ == "__main__":
    h, ox, oy = dem()
    if "--scan" in sys.argv:
        # 緯度ごとに谷底の標高と、375 m での谷の幅を出す
        for lat in np.arange(36.580, 36.640, 0.002):
            c0, r = px(lat, 139.02)
            c1, _ = px(lat, 139.075)
            seg = h[int(r - oy), int(c0 - ox):int(c1 - ox)]
            i = int(np.nanargmin(seg))
            m = 156543.03 * math.cos(math.radians(lat)) / 2 ** Z
            lo = i
            while lo > 0 and seg[lo - 1] <= LEVEL:
                lo -= 1
            hi = i
            while hi < len(seg) - 1 and seg[hi + 1] <= LEVEL:
                hi += 1
            lon = (c0 + i) / (256 * 2 ** Z) * 360 - 180
            print(f"{lat:.3f} 谷底 {seg[i]:.0f} m 経度 {lon:.4f} 幅 {(hi - lo) * m:.0f} m")
        sys.exit()
    m, edge = lake(h, ox, oy, DAM, SEED)
    rows = np.arange(h.shape[0]) + oy
    lat = np.degrees(np.arctan(np.sinh(np.pi * (1 - 2 * (rows + .5) / (256 * 2 ** Z)))))
    cell = (156543.03 * np.cos(np.radians(lat)) / 2 ** Z) ** 2
    area = (m * cell[:, None]).sum()
    vol = (np.where(m, LEVEL - h, 0) * cell[:, None]).sum()
    print("範囲の端に届いたか", edge, " 面積 ha", round(area / 1e4), " 貯水量 億m3", round(vol / 1e8, 2))

    d = ROOT / "tmp/.cache/dam-submerged-homes"
    np.savez_compressed(d / "numata_lake.npz", h=h.astype("f4"), m=m, ox=ox, oy=oy)
    q = pd.read_parquet(sys.argv[1], columns=["KEY_CODE", "T001102001", "T001102034"],
                        filters=[("prefecture", "==", PREF)])
    q["KEY_CODE"] = q.KEY_CODE.astype(str)
    q = q[q.KEY_CODE.str.len() == 10]
    q = q[q.KEY_CODE.str[:4].isin(["5438", "5439", "5538", "5539"])]
    pop = hh = half = 0.0
    n = 0
    for code, p, w in q.itertuples(index=False):
        a = [int(c) for c in code]
        la = (a[0] * 10 + a[1]) / 1.5 + a[4] / 12 + a[6] / 120 + ((a[8] - 1) // 2) / 240 + ((a[9] - 1) // 2) / 480
        lo = 100 + a[2] * 10 + a[3] + a[5] / 8 + a[7] / 80 + ((a[8] - 1) % 2) / 160 + ((a[9] - 1) % 2) / 320
        if not (S < la < N and W < lo < E):
            continue
        x0, y1 = px(la, lo)
        x1, y0 = px(la + 1 / 480, lo + 1 / 320)
        b = m[int(y0 - oy):int(y1 - oy), int(x0 - ox):int(x1 - ox)]
        f = b.mean() if b.size else 0
        if f > 0:
            n += 1
            half += (f > .5) * float(pd.to_numeric(p, errors="coerce") or 0)
            pop += f * float(pd.to_numeric(p, errors="coerce") or 0)
            v = pd.to_numeric(w, errors="coerce")
            hh += f * (0 if pd.isna(v) else float(v))
    print("湖にかかるメッシュ", n, " 人口", round(pop), " 世帯", round(hh), " 半分を超えて水に入るメッシュだけの人口", round(half))
    for name, p in {"沼田駅": (36.6425, 139.0357), "中心市街の台地": (36.6461, 139.0442)}.items():
        c, r = px(*p)
        print(name, "標高", round(float(h[int(r - oy), int(c - ox)]), 1), "湖の中", bool(m[int(r - oy), int(c - ox)]))
