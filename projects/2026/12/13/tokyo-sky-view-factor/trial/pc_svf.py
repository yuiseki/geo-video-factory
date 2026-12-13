"""Trial: SVF from Tokyo's 2024 airborne laser point cloud, at the eyes of a PLATEAU trial site, side by side.

    uv run --no-project --with laspy --with numpy --with scipy --with pyproj --with matplotlib python \
        projects/2026/12/13/tokyo-sky-view-factor/trial/pc_svf.py <site> <point cloud dir> <mesh list tsv> <area>

Reads out/<site>/eyes.csv (svf_trial.py), grids the highest point of every RES_M cell (a DSM) and the mean of the
ground points (class 2, holes filled from the nearest ground) over the inner square plus RADIUS_M, and reads every
eye's skyline off the DSM (geo.sky_view.raster_skyline) from the ground of the point cloud plus EYE_M. Writes
out/<site>/pc_eyes.csv, pc_summary.json and pc_compare.png.

The point cloud (東京都デジタルツイン 3D 点群, 2024) is in JGD2011 plane IX (EPSG:6677), one 400 x 300 m sheet a file,
classes 1 (unclassified: buildings, viaducts, trees, wires), 2 (ground) and 3 (low vegetation).
"""
from __future__ import annotations

import csv
import io
import json
import sys
import zipfile
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[5] / "packages" / "pipeline"))

from geo import sky_view as sv  # noqa: E402

RES_M = 0.5
RADIUS_M = 300.0
EYE_M = 1.5
BINS = 360


def sheets(pc_dir: Path, tsv: Path, area: str):
    return [l.split("\t")[1] for l in tsv.read_text().splitlines()[1:] if l.split("\t")[0] == area]


def grids(pc_dir: Path, names, x0, y0, half, res=RES_M):
    """(DSM, DTM, sheets read, loaded) on a res grid of the square x0 +- half, y0 +- half (row 0 north). `loaded` is
    True inside the sheets read: outside them the DSM is the filled-in ground, not a measurement."""
    import laspy
    RES_M = res
    n = int(2 * half / RES_M)
    loaded = np.zeros((n, n), bool)
    dsm = np.full((n, n), -np.inf)
    gsum, gn = np.zeros((n, n)), np.zeros((n, n))
    used = []
    for m in names:
        z = zipfile.ZipFile(pc_dir / f"{m}.zip")
        with z.open(z.namelist()[0]) as f:
            h = laspy.open(f).header
        if h.maxs[0] < x0 - half or h.mins[0] > x0 + half or h.maxs[1] < y0 - half or h.mins[1] > y0 + half:
            continue
        with z.open(z.namelist()[0]) as f:
            las = laspy.read(io.BytesIO(f.read()))
        X, Y, Z, C = np.asarray(las.x), np.asarray(las.y), np.asarray(las.z), np.asarray(las.classification)
        col = np.floor((X - (x0 - half)) / RES_M).astype(np.int64)
        row = np.floor(((y0 + half) - Y) / RES_M).astype(np.int64)
        ok = (col >= 0) & (col < n) & (row >= 0) & (row < n)
        np.maximum.at(dsm, (row[ok], col[ok]), Z[ok])
        g = ok & (C == 2)
        np.add.at(gsum, (row[g], col[g]), Z[g])
        np.add.at(gn, (row[g], col[g]), 1)
        used.append(m)
        c0, c1 = [int(np.clip(np.floor((v - (x0 - half)) / RES_M), 0, n)) for v in (h.mins[0], h.maxs[0])]
        r0, r1 = [int(np.clip(np.floor(((y0 + half) - v) / RES_M), 0, n)) for v in (h.maxs[1], h.mins[1])]
        loaded[r0:r1 + 1, c0:c1 + 1] = True
        print("read", m, flush=True)
    from scipy import ndimage
    dtm = np.where(gn > 0, gsum / np.maximum(gn, 1), np.nan)
    dtm = dtm[tuple(ndimage.distance_transform_edt(np.isnan(dtm), return_distances=False, return_indices=True))]
    dsm = np.where(np.isfinite(dsm), dsm, dtm)          # cells no pulse came back from: water, glass, shadow
    return dsm, dtm, used, loaded


def main(site, pc_dir, tsv, area):
    from pyproj import Transformer
    sites = json.loads((HERE / "sites.json").read_text())
    s = sites[site]
    out = HERE / "out" / site
    rows = list(csv.DictReader(open(out / "eyes.csv")))
    tf = Transformer.from_crs(4326, 6677, always_xy=True)
    x0, y0 = tf.transform(s["lon"], s["lat"])
    half = s["half_m"] + RADIUS_M
    dsm, dtm, used, _ = grids(Path(pc_dir), sheets(Path(pc_dir), Path(tsv), area), x0, y0, half)
    corner = (x0 - half, y0 + half)
    ex, ey = tf.transform([float(r["lon"]) for r in rows], [float(r["lat"]) for r in rows])
    ex, ey = np.asarray(ex), np.asarray(ey)
    col = np.floor((ex - corner[0]) / RES_M).astype(int)
    row = np.floor((corner[1] - ey) / RES_M).astype(int)
    ground = dtm[row, col]
    eyes = np.c_[ex, ey, ground + EYE_M]
    over = dsm[row, col] - eyes[:, 2]                    # something higher than the eye in the eye's own cell
    sky = sv.raster_skyline(dsm, corner, RES_M, eyes, bins=BINS, radius=RADIUS_M)
    svf = np.array([sv.svf_from_skyline(k) for k in sky])
    pp = np.array([float(r["svf"]) for r in rows])
    cov = np.array([r["covered"] == "1" for r in rows])
    with open(out / "pc_eyes.csv", "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["lon", "lat", "svf_plateau", "svf_pointcloud", "covered_plateau", "over_eye_pc", "highway", "name"])
        for k, r in enumerate(rows):
            w.writerow([r["lon"], r["lat"], r["svf"], round(svf[k], 4), r["covered"], round(float(over[k]), 2),
                        r["highway"], r["name"]])
    o = ~cov
    d = svf[o] - pp[o]
    order = np.argsort(np.where(o, svf, np.inf))
    summary = dict(site=site, sheets=used, eyes=int(len(rows)), compared=int(o.sum()),
                   svf_pointcloud=dict(zip(["p5", "median", "p95"], [round(float(v), 3) for v in
                                                                   np.percentile(svf[o], [5, 50, 95])])),
                   svf_plateau=dict(zip(["p5", "median", "p95"], [round(float(v), 3) for v in
                                                                np.percentile(pp[o], [5, 50, 95])])),
                   pointcloud_minus_plateau=dict(zip(["p5", "median", "p95"], [round(float(v), 3) for v in
                                                                             np.percentile(d, [5, 50, 95])])),
                   correlation=round(float(np.corrcoef(svf[o], pp[o])[0, 1]), 3),
                   lowest_pointcloud=[dict(lon=rows[i]["lon"], lat=rows[i]["lat"], svf_pointcloud=round(svf[i], 4),
                                           svf_plateau=float(rows[i]["svf"]), highway=rows[i]["highway"],
                                           name=rows[i]["name"]) for i in order[:10]])
    (out / "pc_summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1) + "\n")
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.rcParams["font.family"] = "Noto Sans CJK JP"
    fig, ax = plt.subplots(1, 3, figsize=(21, 7))
    ax[0].scatter(pp[o], svf[o], s=4, alpha=0.5)
    ax[0].plot([0, 1], [0, 1], "k--", lw=0.8)
    ax[0].set_xlabel("PLATEAU (建物、橋梁、道路 LOD3) の SVF")
    ax[0].set_ylabel("点群の SVF")
    ax[0].set_title(f"{s['label'].split(' (')[0]}: 同じ視点 {int(o.sum())} 点の SVF")
    ext = [-half, half, -half, half]
    im = ax[1].imshow(dsm - dtm, extent=ext, cmap="magma", vmin=0, vmax=30)
    sc = ax[1].scatter(ex[o] - x0, ey[o] - y0, c=d, s=5, cmap="coolwarm_r", vmin=-0.3, vmax=0.3)
    ax[1].set_xlim(-s["half_m"], s["half_m"])
    ax[1].set_ylim(-s["half_m"], s["half_m"])
    ax[1].set_title("点の色: 点群 − PLATEAU (赤は点群の方が空が狭い)、背景は点群の地面からの高さ")
    fig.colorbar(sc, ax=ax[1], shrink=0.7)
    ax[2].hist(d, bins=60)
    ax[2].set_title("点群 − PLATEAU の SVF の差")
    fig.tight_layout()
    fig.savefig(out / "pc_compare.png", dpi=90)
    print(json.dumps({k: summary[k] for k in ("compared", "svf_pointcloud", "svf_plateau",
                                              "pointcloud_minus_plateau", "correlation")}, ensure_ascii=False))
    print("== done ==", flush=True)


if __name__ == "__main__":
    main(*sys.argv[1:5])
