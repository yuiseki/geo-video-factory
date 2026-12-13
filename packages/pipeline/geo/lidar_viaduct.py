"""python -m geo.lidar_viaduct <grid.npz> <railways.json> <out dir> --name=<railway name> [--thickness=6] [--colour=#f2b705]
A viaduct cut out of the point cloud, for the renderer: the cells of the nDSM (geo.lidar_ndsm) that stand 5 to 25 m
(--max-height) above the ground within 10 m of the OSM railway of that name, tagged bridge, and connected to it. The cap
keeps out the towers a station is built into (at Shibuya the Ginza Line joins buildings of up to 230 m).

The laser sees only the top. The slab takes the measured top and hangs down to `thickness` metres below it, never
below the ground, so the street under a high viaduct stays open and a low end near a portal meets the ground. The
top is the highest point of each cell, so it holds the platform roofs as they stand, not the rails.

Written as PLATEAU tiles are (plateau_pp.plateau_3d's manifest, format geo-video-factory.plateau-3d/1): one GLB whose
positions are ECEF offsets from an RTC centre in glTF's Y-up order, kind "viaduct". Heights are above sea level, as
the renderer's terrain is: give its plateauBuildings entry heightOffset 0 and appearance false.
"""
from __future__ import annotations

import json
import struct
import sys
from pathlib import Path

import numpy as np

MIN_HEIGHT = 5.0
MAX_HEIGHT = 25.0   # the Ginza Line's viaduct and platform roofs stand up to about 20 m; the towers it enters do not
BUFFER_M = 10.0
MIN_SHARE = 0.1


def viaduct_mask(ndsm: np.ndarray, line: np.ndarray, buffer_cells: int, min_height: float,
                 max_height: float = np.inf, min_share: float = 0.0) -> np.ndarray:
    """Cells min_height to max_height above the ground within buffer_cells of the line, in pieces touching the line
    and holding at least min_share of the largest piece's cells (a shed beyond the tunnel portal is not the viaduct)."""
    from scipy import ndimage

    near = ndimage.distance_transform_edt(~line) <= buffer_cells
    high = near & (ndsm >= min_height) & (ndsm <= max_height)
    labels, _ = ndimage.label(high)
    keep = np.unique(labels[line & high])
    keep = keep[keep > 0]
    if len(keep):
        sizes = ndimage.sum_labels(np.ones_like(labels), labels, keep)
        keep = keep[sizes >= min_share * sizes.max()]
    return np.isin(labels, keep)


def smooth_top(dsm: np.ndarray, mask: np.ndarray, size: int) -> np.ndarray:
    """The deck without its poles and wires: a median over size x size cells of the masked cells only.

    Cells outside the mask take their nearest masked cell's height first, so a tower beside the deck does not leak in.
    """
    from scipy import ndimage

    _, (rr, cc) = ndimage.distance_transform_edt(~mask, return_indices=True)
    return ndimage.median_filter(dsm[rr, cc], size=size, mode="nearest")


def slab_bottom(top: np.ndarray, ground: np.ndarray, thickness: float) -> np.ndarray:
    return np.maximum(top - thickness, ground)


def heightfield_triangles(top, bottom, mask, x0: float, y1: float, res: float) -> np.ndarray:
    """Closed boxes of the masked cells, (n, 3, 3) in (x, y, z) metres; walls only where a neighbour does not cover."""
    tris = []
    h, w = mask.shape

    def quad(a, b, c, d):            # counter-clockwise seen from outside
        tris.append((a, b, c)); tris.append((a, c, d))

    for r, c in zip(*np.nonzero(mask)):
        xa, xb = x0 + c * res, x0 + (c + 1) * res
        yn, ys = y1 - r * res, y1 - (r + 1) * res
        t, b = float(top[r, c]), float(bottom[r, c])
        quad((xa, ys, t), (xb, ys, t), (xb, yn, t), (xa, yn, t))
        quad((xa, ys, b), (xa, yn, b), (xb, yn, b), (xb, ys, b))
        # (neighbour row, col, the edge's two corners going counter-clockwise around this cell)
        for nr, nc, p, q in ((r + 1, c, (xa, ys), (xb, ys)), (r, c + 1, (xb, ys), (xb, yn)),
                             (r - 1, c, (xb, yn), (xa, yn)), (r, c - 1, (xa, yn), (xa, ys))):
            spans = [(b, t)]
            if 0 <= nr < h and 0 <= nc < w and mask[nr, nc]:
                nt, nb = float(top[nr, nc]), float(bottom[nr, nc])
                spans = [(lo, hi) for lo, hi in ((max(nt, b), t), (b, min(nb, t))) if hi > lo]
            for lo, hi in spans:
                quad((p[0], p[1], lo), (q[0], q[1], lo), (q[0], q[1], hi), (p[0], p[1], hi))
    return np.array(tris, dtype=np.float64).reshape(-1, 3, 3)


def glb_from_ecef(tris: np.ndarray, rtc, rgb) -> bytes:
    """One mesh, one colour, flat normals; positions as (dx, dz, -dy) from rtc, as PLATEAU's tiles store them."""
    d = tris.reshape(-1, 3) - np.asarray(rtc, dtype=np.float64)
    pos = np.column_stack([d[:, 0], d[:, 2], -d[:, 1]]).astype(np.float32)
    p = pos.reshape(-1, 3, 3)
    n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    nor = np.repeat(n, 3, axis=0).astype(np.float32)
    pb, nb = pos.tobytes(), nor.tobytes()
    lin = [((v + 0.055) / 1.055) ** 2.4 if v > 0.04045 else v / 12.92 for v in rgb]
    doc = {
        "asset": {"version": "2.0", "generator": "geo-video-factory lidar_viaduct"},
        "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0, "name": "viaduct"}],
        "meshes": [{"name": "viaduct", "primitives": [{"attributes": {"POSITION": 0, "NORMAL": 1}, "material": 0}]}],
        "materials": [{"name": "viaduct", "pbrMetallicRoughness": {"baseColorFactor": [*lin, 1], "metallicFactor": 0, "roughnessFactor": 0.85}}],
        "buffers": [{"byteLength": len(pb) + len(nb)}],
        "bufferViews": [{"buffer": 0, "byteOffset": 0, "byteLength": len(pb), "target": 34962},
                        {"buffer": 0, "byteOffset": len(pb), "byteLength": len(nb), "target": 34962}],
        "accessors": [{"bufferView": 0, "componentType": 5126, "count": len(pos), "type": "VEC3",
                       "min": pos.min(axis=0).tolist(), "max": pos.max(axis=0).tolist()},
                      {"bufferView": 1, "componentType": 5126, "count": len(nor), "type": "VEC3"}],
    }
    js = json.dumps(doc, separators=(",", ":")).encode()
    js += b" " * (-len(js) % 4)
    binary = pb + nb
    binary += b"\0" * (-len(binary) % 4)
    total = 12 + 8 + len(js) + 8 + len(binary)
    return (b"glTF" + struct.pack("<II", 2, total) + struct.pack("<I", len(js)) + b"JSON" + js
            + struct.pack("<I", len(binary)) + b"BIN\0" + binary)


def line_cells(railways: dict, name: str, epsg: int, x0: float, y1: float, res: float, shape) -> np.ndarray:
    from pyproj import Transformer
    from shapely.geometry import LineString

    t = Transformer.from_crs(4326, epsg, always_xy=True)
    out = np.zeros(shape, bool)
    for way in railways["elements"]:
        tags = way.get("tags", {})
        if tags.get("name") != name or not tags.get("bridge"):
            continue
        xs, ys = t.transform([p["lon"] for p in way["geometry"]], [p["lat"] for p in way["geometry"]])
        ln = LineString(zip(xs, ys))
        for i in range(max(int(ln.length / (res / 2)), 2)):
            p = ln.interpolate(i * res / 2)
            r, c = int((y1 - p.y) // res), int((p.x - x0) // res)
            if 0 <= r < shape[0] and 0 <= c < shape[1]:
                out[r, c] = True
    return out


def main(argv: list[str]) -> None:
    from pyproj import Transformer
    from scipy import ndimage

    args = {a.split("=", 1)[0]: a.split("=", 1)[1] for a in argv if a.startswith("--") and "=" in a}
    rest = [a for a in argv if not a.startswith("--")]
    if len(rest) != 3 or "--name" not in args:
        raise SystemExit(__doc__)
    d = np.load(rest[0])
    x0, y1, res, epsg = float(d["x0"]), float(d["y1"]), float(d["res"]), int(d["epsg"])
    line = line_cells(json.loads(Path(rest[1]).read_text(encoding="utf-8")), args["--name"], epsg, x0, y1, res, d["ndsm"].shape)
    if not line.any():
        raise SystemExit(f"no OSM bridge named {args['--name']} in the grid")
    mask = viaduct_mask(d["ndsm"], line, int(round(BUFFER_M / res)), float(args.get("--min-height", MIN_HEIGHT)), float(args.get("--max-height", MAX_HEIGHT)), MIN_SHARE)
    top = smooth_top(d["dsm"], mask, int(args.get("--smooth", 9)))
    bottom = slab_bottom(top, d["dtm"], float(args.get("--thickness", 6)))
    tris = heightfield_triangles(top, bottom, mask, x0, y1, res)
    to_ecef = Transformer.from_crs(epsg, 4978, always_xy=True)   # (x, y, height) taken as on the ellipsoid
    p = tris.reshape(-1, 3)
    ex, ey, ez = to_ecef.transform(p[:, 0], p[:, 1], p[:, 2])
    ecef = np.column_stack([ex, ey, ez]).reshape(-1, 3, 3)
    rtc = ecef.reshape(-1, 3).mean(axis=0).round(3).tolist()
    colour = args.get("--colour", "#f2b705").lstrip("#")
    payload = glb_from_ecef(ecef, rtc, tuple(int(colour[i:i + 2], 16) / 255 for i in (0, 2, 4)))
    out = Path(rest[2]); (out / "models").mkdir(parents=True, exist_ok=True)
    (out / "models" / "viaduct.glb").write_bytes(payload)
    to_lonlat = Transformer.from_crs(epsg, 4326, always_xy=True)
    r, c = np.nonzero(mask)
    lon, lat = to_lonlat.transform(x0 + (c.mean() + 0.5) * res, y1 - (r.mean() + 0.5) * res)
    manifest = {"format": "geo-video-factory.plateau-3d/1", "source": f"point cloud nDSM, {args['--name']}",
                "center": [round(lon, 6), round(lat, 6)],
                "tiles": [{"kind": "viaduct", "glb": "models/viaduct.glb", "rtc": rtc, "ids": [args["--name"]]}]}
    (out / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"{int(mask.sum())} cells, {len(tris)} triangles, top {np.nanmax(top[mask]):.1f} m -> {out}")


if __name__ == "__main__":
    main(sys.argv[1:])
