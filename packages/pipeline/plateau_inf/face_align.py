"""Each photo's cut-out of a face (plateau_inf.cutout) moved by a smooth, bounded field onto the others' consensus.

    align_view(view, reference, lattice=16, patch=40, search=20) -> (moved view, field (2, rows, cols) in texels)
    align(views, face, rounds=2, ...)                            -> views with that face of each moved

The SfM poses put the same sign a few texels to a metre apart in different photos, so any fusion of them doubles
or blurs it. Moving the cameras one by one to fit the building's outline broke the SfM's relations between photos
(README, 分かったこと); here the cameras stay where they are and each cut-out is warped instead, as dashsplat does
for its ground atlas (related-work.md). On a lattice every `lattice` texels, a patch of the reference is looked
for in the photo's cut-out within `search` texels by normalised cross-correlation of the fine detail (grey minus
its blur), by FFT. A node whose patch is plain (no detail), half unseen, or whose best match is weak gives no
displacement; outliers against the 3x3 median of the lattice are dropped; the gaps are filled smoothly from the
neighbours and fade to zero away from them, so with no evidence the photo stays where its pose put it.
The field is upsampled bilinearly and the cut-out (colour, alpha, quality) is resampled: out(x) = in(x + field(x)).

align() takes as reference the per-texel median of the photos' grey, aligns every photo to it, and repeats with
the median of the moved photos, so the photos meet at their consensus rather than at any one of them.
"""
from __future__ import annotations

import warnings

import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates, median_filter, uniform_filter

MIN_DETAIL = 2.0       # std of the fine detail (grey levels) below which a patch is plain
MIN_SCORE = 0.4        # normalised cross-correlation a match must reach


def _detail(gray, valid):
    g = np.where(valid, gray, 0.0)
    w = uniform_filter(valid.astype(float), 7, mode="constant")
    blur = uniform_filter(g, 7, mode="constant") / np.maximum(w, 1e-6)
    return np.where(valid, gray - blur, 0.0)


def _window_sums(a, k):
    c = np.pad(a, ((1, 0), (1, 0))).cumsum(0).cumsum(1)
    return c[k:, k:] - c[:-k, k:] - c[k:, :-k] + c[:-k, :-k]


def _match(region, rvalid, tmpl, search):
    """Best offset (dy, dx) in [-search, search] of tmpl inside region (side patch + 2 search), or None."""
    p = tmpl.shape[0]
    t = tmpl - tmpl.mean()
    tn = np.sqrt((t ** 2).sum())
    if tn == 0:
        return None
    n = region.shape[0]
    F = np.fft.rfft2(region, (n, n))
    T = np.fft.rfft2(t[::-1, ::-1], (n, n))
    corr = np.fft.irfft2(F * T, (n, n))[p - 1:, p - 1:][: 2 * search + 1, : 2 * search + 1]
    s1 = _window_sums(region, p)[: 2 * search + 1, : 2 * search + 1]
    s2 = _window_sums(region ** 2, p)[: 2 * search + 1, : 2 * search + 1]
    cover = _window_sums(rvalid.astype(float), p)[: 2 * search + 1, : 2 * search + 1] / (p * p)
    var = np.maximum(s2 - s1 ** 2 / (p * p), 1e-9)
    ncc = np.where(cover > 0.7, corr / (np.sqrt(var) * tn), -1)
    i, j = np.unravel_index(np.argmax(ncc), ncc.shape)
    if ncc[i, j] < MIN_SCORE:
        return None

    def sub(a, b, c):
        d = a - 2 * b + c
        return 0.5 * (a - c) / d if d < 0 else 0.0

    dy = i + (sub(ncc[i - 1, j], ncc[i, j], ncc[i + 1, j]) if 0 < i < 2 * search else 0.0)
    dx = j + (sub(ncc[i, j - 1], ncc[i, j], ncc[i, j + 1]) if 0 < j < 2 * search else 0.0)
    return float(np.clip(dy - search, -search, search)), float(np.clip(dx - search, -search, search))


def _fill(node, ok, sigma):
    """Smooth fill of the unknown lattice nodes from the known ones, fading to 0 far from any."""
    w = gaussian_filter(ok.astype(float), sigma, mode="constant")
    v = gaussian_filter(np.where(ok, node, 0.0), sigma, mode="constant")
    return np.where(ok, node, v / (w + 0.15))


def align_view(view, reference, lattice=16, patch=40, search=20, ref_valid=None):
    rgb = view["rgb"].astype(np.float32)
    valid = view["alpha"] > 0
    h, w = valid.shape
    ref_valid = np.isfinite(reference) if ref_valid is None else ref_valid
    rd = _detail(np.nan_to_num(reference), ref_valid)
    vd = _detail(rgb.mean(-1), valid)
    ys, xs = np.arange(lattice // 2, h, lattice), np.arange(lattice // 2, w, lattice)
    node = np.zeros((2, len(ys), len(xs)))
    ok = np.zeros((len(ys), len(xs)), bool)
    half = patch // 2
    pad = half + search
    vdp, vvp = np.pad(vd, pad), np.pad(valid, pad)
    rdp, rvp = np.pad(rd, half), np.pad(ref_valid, half)
    for a, y in enumerate(ys):
        for b, x in enumerate(xs):
            tm = rvp[y:y + patch, x:x + patch]
            if tm.mean() < 0.6:
                continue
            tmpl = rdp[y:y + patch, x:x + patch]
            if tmpl[tm].std() < MIN_DETAIL:
                continue
            reg = vdp[y:y + patch + 2 * search, x:x + patch + 2 * search]
            if reg.std() < MIN_DETAIL:
                continue
            m = _match(reg, vvp[y:y + patch + 2 * search, x:x + patch + 2 * search], tmpl, search)
            if m is not None:
                node[:, a, b] = m
                ok[a, b] = True
    if ok.sum() >= 3:                                          # outliers against the lattice's local median
        for c in range(2):
            with warnings.catch_warnings():
                warnings.simplefilter("ignore", RuntimeWarning)
                med = median_filter(np.where(ok, node[c], np.nan), size=3, mode="nearest")
            far = ok & np.isfinite(med) & (np.abs(node[c] - med) > 3)
            ok &= ~far
    field_nodes = np.stack([_fill(node[c], ok, 1.5) if ok.any() else np.zeros_like(ok, float) for c in range(2)])
    field_nodes = np.clip(field_nodes, -search, search)
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    gy, gx = (yy - lattice // 2) / lattice, (xx - lattice // 2) / lattice
    field = np.stack([map_coordinates(field_nodes[c], [gy, gx], order=1, mode="nearest") for c in range(2)])
    sy, sx = yy + field[0], xx + field[1]
    out_rgb = np.stack([map_coordinates(rgb[..., c], [sy, sx], order=1, mode="nearest") for c in range(3)], -1)
    out_valid = map_coordinates(valid.astype(float), [sy, sx], order=1, mode="constant") > 0.99
    out_q = map_coordinates(view["quality"].astype(np.float32), [sy, sx], order=1, mode="nearest")
    moved = {"rgb": np.where(out_valid[..., None], out_rgb, 0).round().astype(np.uint8),
             "alpha": np.where(out_valid, 255, 0).astype(np.uint8),
             "quality": np.where(out_valid, out_q, 0).astype(np.float32)}
    return moved, field


def _median_gray(views, face):
    stack = np.stack([np.where(v[face]["alpha"] > 0, v[face]["rgb"].astype(np.float32).mean(-1), np.nan)
                      for v in views if face in v])
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        return np.nanmedian(stack, 0)


def align(views, face, rounds=2, **kw):
    out = [dict(v) for v in views]
    for _ in range(rounds):
        ref = _median_gray(out, face)
        moved = [align_view(views[i][face], ref, **kw)[0] if face in views[i] else None for i in range(len(views))]
        for i, m in enumerate(moved):
            if m is not None:
                out[i][face] = m
    return out
