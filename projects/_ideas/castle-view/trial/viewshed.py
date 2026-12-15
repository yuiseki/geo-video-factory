"""Viewshed from the top floor of each tenshu, with today's buildings, with Edo-height buildings, and with none.

Data: the rasters of build_rasters.py (REPO/tmp/.cache/castle-view/rasters/<key>.npz/.json) and castles.py.

Method
- Eye: ground at the tenshu (mean DEM within 10 m of its centre; it matches the official foot of the stone base
  at Matsue 26.8 m, Kochi honmaru 44.4 m, Matsuyama 132 m within 1.5 m) + stone base + tenshu height - EYE_BELOW_TOP (5 m).
- Rays every 0.1 degree of azimuth. Near part every 2.5 m out to 4 km on the 5 m rasters (nearest cell); far part
  every 50 m from 4 km to 40 km on the GSI z12 DEM (terrain only: buildings beyond 4 km are not modelled).
- Earth curvature with refraction: drop = d^2 / (2 R) * (1 - 0.13).
- A sample is seen when its tangent of elevation is at least the largest tangent of the surface before it.
- Scenarios for the blocking surface: 'now' = DEM + building heights; 'edo' = DEM + min(height, EDO_CAP_M), a town
  where every building is at most a two-storey machiya (an assumption, not a reconstruction of the Edo town);
  'bare' = DEM only.
- Ground seen: the share of open ground (cells with no building today, the same cells in every scenario) whose
  surface is seen, weighted by area (each ray sample stands for d * dtheta * dd of ground), in distance bands.
- Far view: an azimuth 'has a far view' when some terrain beyond 4 km is seen. 'lost' = it has one bare but not now.
- Skyline taken: azimuths where the highest building angle is above the highest terrain angle of the whole ray.
- Targets: line of sight to each named point (castles.py), its ground from the DEM plus the given height; the last
  300 m (20 m for points closer than 5 km) before the point do not block, so a summit is not hidden by its own slope.
Water (sea) has no DEM value; it is taken as 0 m.

Output: projects/_ideas/castle-view/trial/out/viewshed_<key>.json, and out/viewshed_summary.json for all.

Usage (from REPO):
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    python3 projects/_ideas/castle-view/trial/viewshed.py [key ...] [--eye-offset=<m>]
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402

from castles import CASTLES  # noqa: E402

RAST = REPO / "tmp" / ".cache" / "castle-view" / "rasters"
OUT = HERE / "out"
EYE_BELOW_TOP = 5.0
EDO_CAP_M = 7.0
NAZ = 3600
NEAR_STEP = 2.5
FAR_STEP = 50.0
R_EARTH = 6_371_000.0
K_REFR = 0.13
BANDS = [(0, 500), (500, 1000), (1000, 2000), (2000, 4000)]


def drop(d):
    return d * d / (2 * R_EARTH) * (1 - K_REFR)


def lookup(grid, res, x, y):
    n = grid.shape[0]
    col = np.floor(x / res + n / 2).astype(np.int64)
    row = np.floor(n / 2 - y / res).astype(np.int64)
    ok = (col >= 0) & (col < n) & (row >= 0) & (row < n)
    out = np.full(x.shape, np.nan, dtype=np.float32)
    out[ok] = grid[row[ok], col[ok]]
    return out


def run(key, eye_offset=0.0):
    c = CASTLES[key]
    meta = json.loads((RAST / f"{key}.json").read_text())
    z = np.load(RAST / f"{key}.npz")
    dem = np.nan_to_num(z["dem"], nan=0.0)
    bh = z["bh"]
    far = np.nan_to_num(z["far"], nan=0.0)
    res, near_m, fres, far_m = meta["res"], meta["near_m"], meta["far_res"], meta["far_m"]

    eye = meta["dem_at_centre"] + c["base"] + c["tenshu"] - EYE_BELOW_TOP + eye_offset
    az = np.radians(np.arange(NAZ) * 360.0 / NAZ)
    sa, ca = np.sin(az)[:, None], np.cos(az)[:, None]

    dn = np.arange(NEAR_STEP * 4, near_m - res, NEAR_STEP)       # start 10 m out
    xn, yn = sa * dn, ca * dn
    g = lookup(dem, res, xn, yn)
    h = lookup(bh, res, xn, yn)
    h = np.nan_to_num(h)
    df = np.arange(near_m, far_m - fres, FAR_STEP)
    gf = lookup(far, fres, sa * df, ca * df)
    gf = np.nan_to_num(gf)

    tg = (g - drop(dn) - eye) / dn                     # tangent of the ground
    tgf = (gf - drop(df) - eye) / df
    open_ground = h <= 0
    w = np.broadcast_to(dn * NEAR_STEP, tg.shape)       # area weight per sample (dtheta is constant)

    result = dict(key=key, name=c["name"], eye_m=round(eye, 1), tenshu_ground_m=round(meta["dem_at_centre"], 1),
                  eye_offset=eye_offset, counts=meta["counts"], plateau_tenshu=meta["plateau_tenshu"], scenarios={})
    for name, cap in (("now", None), ("edo", EDO_CAP_M), ("bare", 0.0)):
        hh = h if cap is None else np.minimum(h, cap)
        ts = (g + hh - drop(dn) - eye) / dn             # tangent of the blocking surface
        prev = np.maximum.accumulate(ts, axis=1)
        prev = np.concatenate([np.full((NAZ, 1), -np.inf), prev[:, :-1]], axis=1)
        seen = tg >= prev - 1e-9
        horizon_near = prev[:, -1]
        horizon_near = np.maximum(horizon_near, ts[:, -1])
        far_prev = np.maximum.accumulate(tgf, axis=1)
        far_prev = np.concatenate([np.full((NAZ, 1), -np.inf), far_prev[:, :-1]], axis=1)
        far_seen = tgf >= np.maximum(far_prev, horizon_near[:, None]) - 1e-9
        bands = {}
        for lo, hi in BANDS:
            m = open_ground & (dn >= lo) & (dn < hi)
            bands[f"{lo}-{hi}"] = round(float((w * (seen & m)).sum() / (w * m).sum()), 4)
        m = open_ground
        bands["0-4000"] = round(float((w * (seen & m)).sum() / (w * m).sum()), 4)
        sc = dict(ground_seen=bands, far_view_azimuth_share=round(float(far_seen.any(axis=1).mean()), 4),
                  far_seen_share=round(float(far_seen.mean()), 4))
        # median distance to the farthest seen open ground within 4 km, per azimuth
        last = np.where((seen & open_ground).any(axis=1), (dn[None, :] * (seen & open_ground)).max(axis=1), 0.0)
        sc["median_reach_m"] = round(float(np.median(last)), 0)
        sc["_far_any"] = far_seen.any(axis=1)
        sc["_tmax_build"] = np.where(hh > 0, ts, -np.inf).max(axis=1)
        sc["_tmax_terrain"] = np.maximum(tg.max(axis=1), tgf.max(axis=1))
        result["scenarios"][name] = sc

    now, bare = result["scenarios"]["now"], result["scenarios"]["bare"]
    lost = bare["_far_any"] & ~now["_far_any"]
    result["far_view_lost_azimuth_share"] = round(float(lost.sum() / max(bare["_far_any"].sum(), 1)), 4)
    result["skyline_taken_share"] = round(float((now["_tmax_build"] > now["_tmax_terrain"]).mean()), 4)
    edo = result["scenarios"]["edo"]
    result["skyline_taken_share_edo"] = round(float((edo["_tmax_build"] > edo["_tmax_terrain"]).mean()), 4)
    # the azimuths (in 10-degree sectors) where the far view was lost
    sectors = (np.arange(NAZ) * 360 // NAZ // 30)
    result["far_view_lost_by_30deg_sector"] = {int(s * 30): round(float(lost[sectors == s].mean()), 3) for s in range(12)}
    for sc in result["scenarios"].values():
        for k in [k for k in sc if k.startswith("_")]:
            del sc[k]

    # targets
    kx = 111_320.0 * math.cos(math.radians(c["lat"]))
    ky = 110_950.0
    tres = []
    for tname, tlon, tlat, thgt in c["targets"]:
        tx, ty = (tlon - c["lon"]) * kx, (tlat - c["lat"]) * ky
        D = math.hypot(tx, ty)
        ux, uy = tx / D, ty / D
        # stop short of the point: its own slope (a summit on the 30 m far DEM) must not hide it
        dd = np.arange(10.0, D - (300.0 if D > 5000 else 20.0), NEAR_STEP if D < near_m else 10.0)
        px, py = ux * dd, uy * dd
        inner = dd < near_m - res
        gg = np.where(inner, lookup(dem, res, px, py), lookup(far, fres, px, py))
        gg = np.nan_to_num(gg)
        hb = np.where(inner, np.nan_to_num(lookup(bh, res, px, py)), 0.0)
        tground = lookup(dem, res, np.array([tx]), np.array([ty]))[0] if D < near_m - res else \
            lookup(far, fres, np.array([tx]), np.array([ty]))[0]
        tground = 0.0 if not np.isfinite(tground) else float(tground)
        ttan = (tground + thgt - drop(D) - eye) / D
        row = dict(target=tname, dist_km=round(D / 1000, 1), target_ground_m=round(tground, 1))
        for name, cap in (("now", None), ("edo", EDO_CAP_M), ("bare", 0.0)):
            hh = hb if cap is None else np.minimum(hb, cap)
            block = ((gg + hh - drop(dd) - eye) / dd).max()
            row[name] = bool(ttan >= block)
            row[name + "_margin_deg"] = round(math.degrees(math.atan(ttan) - math.atan(block)), 3)
        tres.append(row)
    result["targets"] = tres
    return result


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    off = float(next((a.split("=")[1] for a in sys.argv[1:] if a.startswith("--eye-offset=")), 0.0))
    keys = args or [k for k in CASTLES if (RAST / f"{k}.npz").exists()]
    OUT.mkdir(exist_ok=True)
    allr = {}
    for k in keys:
        r = run(k, off)
        allr[k] = r
        suffix = "" if off == 0 else f"_eye{off:+g}"
        (OUT / f"viewshed_{k}{suffix}.json").write_text(json.dumps(r, ensure_ascii=False, indent=1))
        print(k, r["eye_m"], r["scenarios"]["now"]["ground_seen"]["0-4000"], r["scenarios"]["edo"]["ground_seen"]["0-4000"],
              r["scenarios"]["bare"]["ground_seen"]["0-4000"], "farlost", r["far_view_lost_azimuth_share"],
              "sky", r["skyline_taken_share"], flush=True)
    if off == 0 and not args:
        (OUT / "viewshed_summary.json").write_text(json.dumps(allr, ensure_ascii=False, indent=1))
