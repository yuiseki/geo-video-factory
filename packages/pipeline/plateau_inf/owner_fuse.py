"""A building's observations fused by owners: one photo owns each texel, never a blend of several.

    fuse(views, block=4, smooth=2.0)  [{face: rgb, alpha, quality}] -> {face: rgb, alpha, quality, owner}
    gains(views, face)                {view index: (3,) gain} bringing each photo to the one that saw the face best
    expand(data, pair, iterations)    alpha-expansion of a labelling on a grid (graph cuts by scipy's maximum flow)
    compare(fused, observed)          error and detail of a fused face against a held-out photo's cut-out

The median of the best views (building_fuse) blurs and doubles a sign when the poses are a few texels apart. Here
the face is cut into blocks of `block` texels, each block takes one photo (its label), and the labelling minimises
    sum over the blocks of (1 - quality) x 100 + consistency x the photo's distance from the others' median
    +  smooth x the photos' disagreement on both sides of every seam
(the seam cost of graphcut textures, Kwatra et al. 2003; the idea of one owner per texel with graph-cut seams is
dashsplat's ground atlas, related-work.md). A seam then runs where the photos agree (plain wall), round a sign
rather than through it. The median term keeps a sharp photo of the wrong building (a pose a few metres off,
showing the tower behind the wall) from owning what the other photos agree on: one owner per texel otherwise lets
a single bad photo through where a median would have outvoted it. A block a photo saw less than half of is
forbidden to it. Exposure differences are taken
out by one gain per photo and channel, fitted where the photos overlap: colours are scaled, never mixed.
Texels of the owner's block that the owner did not see take the best photo that did.

The graph cuts are scipy.sparse.csgraph.maximum_flow (BSD) on the standard expansion move construction (Boykov,
Veksler and Zabih 2001); the seam cost is a metric, so every move is a submodular binary cut.
"""
from __future__ import annotations

import numpy as np
from scipy import sparse
from scipy.sparse.csgraph import breadth_first_order, maximum_flow

FORBIDDEN = 1e5
SCALE = 10.0                 # cost units per integer capacity step
GAIN_TOLERANCE = 0.02        # a gain this close to 1 is left at 1


def _binary_cut(cost0, cost1, pairs):
    """min over x in {0,1}^n of sum cost_x + sum over (p, q, w) of w x [x_p = 0 and x_q = 1]; returns x (bool)."""
    n = len(cost0)
    s, t = n, n + 1
    d = np.round((cost1 - cost0) * SCALE).astype(np.int64)
    rows, cols, caps = [], [], []
    up = d > 0
    rows += [np.full(up.sum(), s), np.nonzero(~up & (d < 0))[0]]
    cols += [np.nonzero(up)[0], np.full((~up & (d < 0)).sum(), t)]
    caps += [d[up], -d[~up & (d < 0)]]
    p, q, w = pairs
    w = np.round(w * SCALE).astype(np.int64)
    keep = w > 0
    rows.append(p[keep]); cols.append(q[keep]); caps.append(w[keep])
    r, c, k = np.concatenate(rows), np.concatenate(cols), np.minimum(np.concatenate(caps), 2 ** 30)
    cap = sparse.csr_matrix((k.astype(np.int32), (r, c)), shape=(n + 2, n + 2))
    cap.sum_duplicates()
    flow = maximum_flow(cap, s, t).flow
    residual = (cap - flow).tocsr()
    residual.data[residual.data <= 0] = 0
    residual.eliminate_zeros()
    reach = breadth_first_order(residual, s, directed=True, return_predecessors=False)
    x = np.ones(n + 2, bool)
    x[reach] = False                                          # the source's side keeps its label
    return x[:n]


def _pc(pair, la, lb, axis):
    return np.asarray(pair(la, lb, axis), float)[: la.shape[0], : la.shape[1]]


def _energy(data, lab, pair):
    e = np.take_along_axis(data, lab[None], 0).sum()
    e += (_pc(pair, lab[:-1], lab[1:], 0) * (lab[:-1] != lab[1:])).sum()
    e += (_pc(pair, lab[:, :-1], lab[:, 1:], 1) * (lab[:, :-1] != lab[:, 1:])).sum()
    return float(e)


def expand(data, pair, iterations=2):
    """data (labels, rows, cols): the cost of each label at each node (FORBIDDEN: never). pair(la, lb, axis) gives,
    per node p, the cost of label la[p] at p next to label lb[p] at its neighbour below (axis 0) or right (axis 1),
    arrays of the shape of la; it must be a metric (0 for equal labels, triangle inequality)."""
    data = np.asarray(data, float)
    n_lab, h, w = data.shape
    lab = data.argmin(0)
    idx = np.arange(h * w).reshape(h, w)
    best = _energy(data, lab, pair)
    for _ in range(iterations):
        moved = False
        for alpha in range(n_lab):
            if (data[alpha] >= FORBIDDEN).all():
                continue
            cost0 = np.take_along_axis(data, lab[None], 0)[0].ravel().copy()
            cost1 = np.minimum(data[alpha], FORBIDDEN).ravel().copy()
            ps, qs, ws = [], [], []
            for axis, (la, lb, ip, iq) in enumerate([(lab[:-1], lab[1:], idx[:-1], idx[1:]),
                                                     (lab[:, :-1], lab[:, 1:], idx[:, :-1], idx[:, 1:])]):
                al = np.full_like(la, alpha)
                A = _pc(pair, la, lb, axis) * (la != lb)
                B = _pc(pair, la, al, axis) * (la != alpha)
                C = _pc(pair, al, lb, axis) * (lb != alpha)
                ip, iq = ip.ravel(), iq.ravel()
                # E = A + (C - A) x_p - C x_q + (B + C - A) [x_p = 0, x_q = 1]; the constant A does not move the cut
                np.add.at(cost1, ip, (C - A).ravel())
                np.add.at(cost1, iq, -C.ravel())
                ps.append(ip); qs.append(iq); ws.append(np.maximum(B + C - A, 0).ravel())
            x = _binary_cut(cost0, cost1, (np.concatenate(ps), np.concatenate(qs), np.concatenate(ws)))
            trial = np.where(x.reshape(h, w), alpha, lab)
            e = _energy(data, trial, pair)
            if e < best - 1e-9:
                lab, best, moved = trial, e, True
        if not moved:
            break
    return lab


def gains(views, face):
    """One gain per photo and channel: least squares to the per-texel median of the photos where two or more saw it,
    then divided by the gain of the photo with the most quality on the face, which is left as it is."""
    got = [(i, v[face]) for i, v in enumerate(views) if face in v]
    rgb = np.stack([g["rgb"] for _, g in got]).astype(np.float32)
    seen = np.stack([g["alpha"] > 0 for _, g in got])
    stack = np.where(seen[..., None], rgb, np.nan)
    many = seen.sum(0) >= 2
    with np.errstate(all="ignore"):
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            consensus = np.nanmedian(stack, 0)
    out = {}
    for j, (i, g) in enumerate(got):
        m = seen[j] & many & (rgb[j].mean(-1) > 15) & (rgb[j].mean(-1) < 240)
        if m.sum() < 20:
            out[i] = np.ones(3)
            continue
        a, b = rgb[j][m], consensus[m]
        out[i] = np.clip((a * b).sum(0) / np.maximum((a * a).sum(0), 1e-6), 0.5, 2.0)
    ref = max(got, key=lambda ig: float(np.where(ig[1]["alpha"] > 0, ig[1]["quality"], 0).sum()))[0]
    base = out[ref].copy()
    for i in out:
        out[i] = out[i] / base
        if np.abs(out[i] - 1).max() < GAIN_TOLERANCE:
            out[i] = np.ones(3)
    return out


def _blocks(a, block, fill):
    h, w = a.shape[:2]
    H, W = -(-h // block) * block, -(-w // block) * block
    pad = [(0, H - h), (0, W - w)] + [(0, 0)] * (a.ndim - 2)
    a = np.pad(a, pad, constant_values=fill)
    return a.reshape(H // block, block, W // block, block, *a.shape[2:]).swapaxes(1, 2).reshape(
        H // block, W // block, block * block, *a.shape[2:])


def _consensus_cost(rgb, seen, size):
    """Per photo and texel: how far its blurred grey is from the median of all photos' blurred grey there. The blur
    (size texels) forgives a pose a few texels off; a photo of the wrong building is still far from the others."""
    from scipy.ndimage import uniform_filter
    gray = rgb.mean(-1)
    low = []
    for g, s in zip(gray, seen):
        w = uniform_filter(s.astype(np.float32), size, mode="constant")
        v = uniform_filter(np.where(s, g, 0).astype(np.float32), size, mode="constant")
        low.append(np.where(s & (w > 0.2), v / np.maximum(w, 1e-6), np.nan))
    low = np.stack(low)
    import warnings
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", RuntimeWarning)
        med = np.nanmedian(low, 0)
    return np.abs(low - med[None])


def fuse(views, block=4, smooth=2.0, iterations=2, consistency=1.0, blur=25):
    faces = sorted({k for v in views for k in v})
    out = {}
    for k in faces:
        ids = [i for i, v in enumerate(views) if k in v]
        g = gains(views, k)
        rgb = np.stack([np.clip(views[i][k]["rgb"] * g[i], 0, 255) for i in ids]).astype(np.float32)
        seen = np.stack([views[i][k]["alpha"] > 0 for i in ids])
        q = np.stack([np.where(views[i][k]["alpha"] > 0, views[i][k]["quality"], 0) for i in ids])
        h, w = seen.shape[1:]
        if not seen.any():
            continue
        cover = np.stack([_blocks(s.astype(float), block, 0).mean(-1) for s in seen])
        qual = np.stack([_blocks(x, block, 0).sum(-1) for x in q]) / np.maximum(cover * block * block, 1)
        dev = _consensus_cost(rgb, seen, blur)
        import warnings
        with warnings.catch_warnings():
            warnings.simplefilter("ignore", RuntimeWarning)
            dev_b = np.nan_to_num(np.stack([np.nanmean(_blocks(d, block, np.nan), -1) for d in dev]), nan=0.0)
        data = np.where(cover >= 0.5, 100.0 * (1 - np.clip(qual, 0, 1)) + consistency * dev_b, FORBIDDEN)
        nobody = (data >= FORBIDDEN).all(0)
        data[:, nobody] = np.where(cover[:, nobody] > 0, 100.0 * (1 - np.clip(qual[:, nobody], 0, 1)), FORBIDDEN)
        data[:, (data >= FORBIDDEN).all(0)] = 0.0
        gray = np.stack([_blocks(np.where(s, x.mean(-1), np.nan), block, np.nan) for s, x in zip(seen, rgb)])
        bi, bj = np.indices(gray.shape[1:3])

        def disagree(la, lb, at_i, at_j):
            d = np.abs(gray[la, at_i, at_j] - gray[lb, at_i, at_j])
            with np.errstate(all="ignore"):
                import warnings
                with warnings.catch_warnings():
                    warnings.simplefilter("ignore", RuntimeWarning)
                    m = np.nanmean(d, -1)
            return np.nan_to_num(m, nan=50.0)

        def pair(la, lb, axis):
            r, c = la.shape
            pi, pj = bi[:r, :c], bj[:r, :c]
            qi, qj = (pi + 1, pj) if axis == 0 else (pi, pj + 1)
            return smooth * (disagree(la, lb, pi, pj) + disagree(la, lb, qi, qj))

        lab = expand(data, pair, iterations)
        owner = np.repeat(np.repeat(lab, block, 0), block, 1)[:h, :w]
        own_seen = np.take_along_axis(seen, owner[None], 0)[0]
        fallback = np.argmax(np.where(seen, q + 1, 0), 0)
        owner = np.where(own_seen, owner, fallback)
        any_seen = seen.any(0)
        colour = np.take_along_axis(rgb, owner[None, ..., None], 0)[0]
        out[k] = {"rgb": np.where(any_seen[..., None], colour, 0).round().astype(np.uint8),
                  "alpha": np.where(any_seen, 255, 0).astype(np.uint8),
                  "quality": np.where(any_seen, np.take_along_axis(q, owner[None], 0)[0], 0).astype(np.float32),
                  "owner": np.where(any_seen, np.asarray(ids)[owner], -1)}
    return out


def _highpass(gray, r=2):
    from scipy.ndimage import uniform_filter
    return gray - uniform_filter(gray, 2 * r + 1, mode="nearest")


def compare(fused, observed):
    """error: mean absolute grey difference after matching the mean; detail: correlation of the fine detail (grey
    minus its 5-texel box blur), 1 when every edge is where the held-out photo has it; over texels both saw."""
    m = (fused["alpha"] > 0) & (observed["alpha"] > 0)
    if m.sum() < 10:
        return {"texels": int(m.sum()), "error": float("nan"), "detail": float("nan")}
    a = fused["rgb"].astype(np.float32).mean(-1)
    b = observed["rgb"].astype(np.float32).mean(-1)
    a = a * (b[m].mean() / max(a[m].mean(), 1e-6))
    ha, hb = _highpass(a)[m], _highpass(b)[m]
    den = np.sqrt((ha ** 2).sum() * (hb ** 2).sum())
    return {"texels": int(m.sum()), "error": float(np.abs(a[m] - b[m]).mean()),
            "detail": float((ha * hb).sum() / den) if den > 0 else float("nan")}
