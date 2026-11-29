"""A building's observations (one cut-out per photo, plateau_inf.cutout) fused into one texture per face.

Per texel, the views that saw it are ranked by how well they saw it (photo pixels across the texel), and the colour
is the per-channel median of the best `top` of them: one view with a passer-by or a lit screen in it is outvoted
by the others, and a grazing or distant view does not dilute the sharp ones. A texel no view saw stays transparent.

    read_observation  an observation directory of plateau_inf.store -> {face: rgb, alpha, quality}
    fuse              [{face: rgb, alpha, quality}] -> {face: rgb, alpha, quality}
    publish           fuse a layer's observations of a building and keep the result as a store revision
"""
from __future__ import annotations

import io
import re
import warnings
from pathlib import Path

import numpy as np
from PIL import Image

_FACE = re.compile(r"^face_(\d+)\.png$")


def read_observation(directory) -> dict:
    out = {}
    for p in sorted(Path(directory).glob("face_*.png")):
        m = _FACE.match(p.name)
        if not m:
            continue
        k = int(m.group(1))
        rgba = np.asarray(Image.open(p).convert("RGBA"))
        q = np.asarray(Image.open(p.with_name(f"face_{k}_q.png")).convert("L"), np.float32) / 255.0
        out[k] = {"rgb": rgba[..., :3], "alpha": rgba[..., 3], "quality": q}
    return out


def fuse(views, top=3) -> dict:
    faces = sorted({k for v in views for k in v})
    out = {}
    for k in faces:
        got = [v[k] for v in views if k in v]
        rgb = np.stack([g["rgb"] for g in got]).astype(np.float32)          # (n, rows, cols, 3)
        q = np.stack([np.where(g["alpha"] > 0, g["quality"], -1.0) for g in got])
        if (q < 0).all():
            continue
        order = np.argsort(-q, axis=0)[:top]                                 # best views first
        best_q = np.take_along_axis(q, order, 0)
        best = np.take_along_axis(rgb, order[..., None], 0)
        best[best_q < 0] = np.nan
        seen = (best_q >= 0).any(axis=0)
        with warnings.catch_warnings():                                  # unseen texels are all-NaN
            warnings.simplefilter("ignore", RuntimeWarning)
            med = np.nanmedian(best, axis=0)
        colour = np.where(seen[..., None], np.nan_to_num(med), 0).round().astype(np.uint8)
        out[k] = {"rgb": colour, "alpha": np.where(seen, 255, 0).astype(np.uint8),
                  "quality": np.clip(best_q.max(axis=0), 0, 1)}
    return out


def _png(array, mode):
    buf = io.BytesIO()
    Image.fromarray(array, mode).save(buf, format="PNG")
    return buf.getvalue()


def publish(building, layer, params=None, observations=None):
    """Fuse the layer's observations of a store building (or the given ones) and publish them; returns the revision."""
    params = {"top": 3, **(params or {})}
    obs = observations if observations is not None else building.observations(layer)
    fused = fuse([read_observation(o["dir"]) for o in obs], top=params["top"])
    return building.publish(layer, [o["id"] for o in obs], params, face_files(fused))


def face_files(fused) -> dict:
    """{face_<k>.png (RGBA), face_<k>_q.png (quality 0..255)} of a fusion, as PNG bytes."""
    files = {}
    for k, f in sorted(fused.items()):
        files[f"face_{k}.png"] = _png(np.dstack([f["rgb"], f["alpha"]]), "RGBA")
        files[f"face_{k}_q.png"] = _png((f["quality"] * 255).round().astype(np.uint8), "L")
    return files
