"""Map of what the top floor of a tenshu sees within 4 km: today vs no buildings (PNG, for the researcher).

Data and method: as viewshed.py (same rays, same eye). Each ray sample marks its 5 m cell as seen; a cell is seen if
any ray sample in it is seen. Orange = open ground seen, dark grey = buildings, light = ground not seen.

Usage (from REPO):
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    python3 projects/_ideas/castle-view/trial/figure.py <key> [...]
Output: projects/_ideas/castle-view/trial/out/viewshed_<key>.png
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402

from castles import CASTLES  # noqa: E402
from viewshed import RAST, OUT, EYE_BELOW_TOP, NEAR_STEP, drop, lookup  # noqa: E402


def seen_grid(dem, bh, res, eye, near_m, cap):
    naz = 7200
    az = np.radians(np.arange(naz) * 360.0 / naz)
    dn = np.arange(10.0, near_m - res, NEAR_STEP)
    xs, ys = np.sin(az)[:, None] * dn, np.cos(az)[:, None] * dn
    g = lookup(dem, res, xs, ys)
    h = np.nan_to_num(lookup(bh, res, xs, ys))
    hh = h if cap is None else np.minimum(h, cap)
    ts = (g + hh - drop(dn) - eye) / dn
    prev = np.concatenate([np.full((naz, 1), -np.inf), np.maximum.accumulate(ts, axis=1)[:, :-1]], axis=1)
    seen = ((g - drop(dn) - eye) / dn >= prev - 1e-9) & (h <= 0)
    n = dem.shape[0]
    col = np.floor(xs / res + n / 2).astype(int)
    row = np.floor(n / 2 - ys / res).astype(int)
    out = np.zeros((n, n), bool)
    out[row[seen], col[seen]] = True
    return out


def main(key):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    c = CASTLES[key]
    meta = json.loads((RAST / f"{key}.json").read_text())
    z = np.load(RAST / f"{key}.npz")
    dem = np.nan_to_num(z["dem"], nan=0.0)
    bh = z["bh"]
    eye = meta["dem_at_centre"] + c["base"] + c["tenshu"] - EYE_BELOW_TOP
    fig, axes = plt.subplots(1, 2, figsize=(16, 8.4), dpi=110)
    ext = [-meta["near_m"] / 1000, meta["near_m"] / 1000] * 2
    for ax, (title, cap) in zip(axes, [("今の建物あり", None), ("建物なし (地形だけ)", 0.0)]):
        s = seen_grid(dem, bh, meta["res"], eye, meta["near_m"], cap)
        img = np.ones(dem.shape + (3,)) * 0.93
        if cap is None:
            img[bh > 0] = 0.35
        img[s] = (0.95, 0.5, 0.1)
        ax.imshow(img, extent=ext, interpolation="nearest")
        ax.plot(0, 0, marker="*", color="red", ms=14)
        ax.set_title(f"{c['name']} 最上階 (目の高さ 標高 {eye:.0f} m) から見える地面: {title}")
        ax.set_xlabel("東へ km")
        ax.set_ylabel("北へ km")
    fig.tight_layout()
    OUT.mkdir(exist_ok=True)
    fig.savefig(OUT / f"viewshed_{key}.png")


if __name__ == "__main__":
    from matplotlib import font_manager, rcParams  # noqa: F401
    import matplotlib
    for f in ("Noto Sans CJK JP", "IPAexGothic", "TakaoGothic"):
        if any(f in x.name for x in font_manager.fontManager.ttflist):
            matplotlib.rcParams["font.family"] = f
            break
    for k in sys.argv[1:]:
        main(k)
