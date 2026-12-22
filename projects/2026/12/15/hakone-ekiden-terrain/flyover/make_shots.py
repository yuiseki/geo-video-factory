"""5 区の 3D の地形のショット JSON を、組み直したコースの線 (profile.parquet) から作る。

出すもの: flyover/shots/{wall,climb,down}.json (取り直せるので commit しない)。描くのは flyover/render.sh。
  wall : 小田原の空から箱根の山を見る。冒頭とサムネイル用。
  climb: 5 区の線をたどって最高地点まで上がる。body/ch03 の背景。
  down : 芦ノ湖の側から最高地点を見て、小田原へ下る。body/ch06 の背景。
高さは 1.6 倍に強調しているので、使う画面で必ずそう書く。
"""
import json
import math
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq

HERE = Path(__file__).resolve().parent
REPO = next(p for p in HERE.parents if (p / "AGENTS.md").exists())
UP, DOWN = "#e2452c", "#2f9fc4"      # 登り、下り (common.py と同じ色)
EXAG = 1.6


def load():
    t = pq.read_table(REPO / "tmp/.cache/hakone-ekiden-terrain/profile.parquet").to_pydict()
    leg = np.array(t["leg"]) == 5
    s = np.array(t["cum_m"])[leg]
    return s - s[0], np.array(t["lon"])[leg], np.array(t["lat"])[leg]


def smooth(a, n):
    k = np.hanning(n)
    pad = np.pad(a, (n // 2, n // 2), mode="edge")
    return np.convolve(pad, k / k.sum(), "valid")[: len(a)]


def coords(lon, lat, m):
    return [[round(x, 6), round(y, 6)] for x, y in zip(lon[m][::2], lat[m][::2])]


def follow(s, lon, lat, a, b, zoom, pitch, ahead=1500.0, n=26):
    """線の a から b まで、進む向きを正面にして追うカメラ。向きは強くならして、酔わないようにする。"""
    sx, sy = smooth(lon, 121), smooth(lat, 121)
    out = []
    ps = np.linspace(a, b, n)
    sign = 1 if b > a else -1
    vec = []
    for p in ps:
        q = np.clip(p + sign * ahead, 0, s[-1])
        r = np.clip(p - sign * ahead, 0, s[-1])
        dx = (np.interp(q, s, sx) - np.interp(r, s, sx)) * math.cos(math.radians(35.23))
        dy = np.interp(q, s, sy) - np.interp(r, s, sy)
        vec.append(complex(dx, dy) / abs(complex(dx, dy)))
    v = np.array(vec)
    v = np.convolve(np.pad(v, 4, mode="edge"), np.ones(9) / 9, "valid")
    brg = np.degrees(np.unwrap(np.arctan2(v.real, v.imag)))
    for i, p in enumerate(ps):
        out.append({"t": round(i / (n - 1), 5), "center": [round(float(np.interp(p, s, sx)), 6), round(float(np.interp(p, s, sy)), 6)],
                    "zoom": zoom, "pitch": pitch, "bearing": round(float(brg[i]) % 360, 2)})
    return out


def base(shots):
    return {"width": 1920, "height": 1080, "fps": 30, "base": "seamlessphoto", "dem": "gsi", "exaggeration": EXAG,
            "hillshade": 0.35, "saturation": 0.05, "contrast": 0.1, "creditBar": True, "shots": shots}


def main():
    s, lon, lat = load()
    top = 16180.0
    up, dn = s <= top, s >= top
    full = [{"type": "line", "coords": coords(lon, lat, up), "color": UP, "width": 9},
            {"type": "line", "coords": coords(lon, lat, dn), "color": DOWN, "width": 9}]
    out = HERE / "shots"
    out.mkdir(exist_ok=True)
    wall = base([{"duration": 12, "ease": "linear",
                  "from": {"center": [139.085, 35.232], "zoom": 11.85, "pitch": 74, "bearing": 263},
                  "to": {"center": [139.080, 35.232], "zoom": 12.02, "pitch": 74, "bearing": 258}, "overlays": full}])
    climb = base([{"duration": 40, "ease": "linear", "keys": follow(s, lon, lat, 1500, top, 14.15, 65),
                   "overlays": [{"type": "line", "coords": coords(lon, lat, (s >= 1500) & up), "color": UP, "width": 11, "draw": [-0.005, 1]}]}])
    down = base([{"duration": 20, "ease": "linear", "keys": follow(s, lon, lat, 16000, 4000, 14.0, 65, n=20),
                  "overlays": [{"type": "line", "coords": coords(lon, lat, up)[::-1], "color": DOWN, "width": 11}]}])
    for k, v in {"wall": wall, "climb": climb, "down": down}.items():
        (out / f"{k}.json").write_text(json.dumps(v, ensure_ascii=False), encoding="utf-8")
        print(k, v["shots"][0]["duration"], "s")


if __name__ == "__main__":
    main()
