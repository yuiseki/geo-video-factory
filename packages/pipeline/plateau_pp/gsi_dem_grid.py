"""Ground heights for whole arrays of points from GSI (地理院) DEM tiles.

`dem_grid_sampler` mosaics the DEM tiles of a bbox once and samples them with numpy, so a
fisheye or a grid of thousands of points costs one lookup per layer instead of one call per
point. It reads DEM5A (airborne laser, 5 m) where it exists and fills the rest from DEM10B.
The point-at-a-time `dem_sampler` stays in `plateau_pp.gsi_footprints`.

Source: 国土地理院 標高タイル (地理院タイル利用規約, attribution required).
"""

from __future__ import annotations

import io
from pathlib import Path

from plateau_pp.gsi_footprints import Fetch, _cached, _decode_dem_png, _dem_tiles, default_fetch


GSI_DEM_URL = 'https://cyberjapandata.gsi.go.jp/xyz/{layer}/{z}/{x}/{y}.png'
# finest first: DEM5A (airborne laser, 5 m) where it exists, then DEM10B
DEM_LAYERS = (('dem5a_png', 15), ('dem_png', 14))


def _decode_dem_png_nan(data: bytes | None):
    """Heights of one DEM tile in metres, NaN where the tile or a pixel has no data."""
    import numpy as np

    if not data:
        return np.full((256, 256), np.nan, dtype=np.float32)
    heights = _decode_dem_png(data)
    from PIL import Image
    rgb = np.asarray(Image.open(io.BytesIO(data)).convert('RGB'), dtype=np.int64)
    heights[(rgb[..., 0] == 128) & (rgb[..., 1] == 0) & (rgb[..., 2] == 0)] = np.nan
    return heights


def dem_grid_sampler(bbox: list[float], cache_dir: Path, *, layers=DEM_LAYERS, fetch: Fetch | None = None):
    """Return f(lon, lat) for arrays: orthometric heights in metres, bilinear between pixel centres of the finest
    layer that has data there, NaN where none has. Tiles are cached under cache_dir/<layer>/<z>/<x>/<y>.png."""
    import numpy as np

    fetch = fetch or default_fetch
    mosaics = []
    for layer, zoom in layers:
        tiles = _dem_tiles(bbox, zoom)
        x0 = min(x for x, _ in tiles)
        y0 = min(y for _, y in tiles)
        width = (max(x for x, _ in tiles) - x0 + 1) * 256
        height = (max(y for _, y in tiles) - y0 + 1) * 256
        grid = np.full((height, width), np.nan, dtype=np.float32)
        for x, y in tiles:
            data = _cached(cache_dir, f'{layer}/{zoom}/{x}/{y}.png', GSI_DEM_URL.format(layer=layer, z=zoom, x=x, y=y), fetch)
            grid[(y - y0) * 256:(y - y0 + 1) * 256, (x - x0) * 256:(x - x0 + 1) * 256] = _decode_dem_png_nan(data)
        mosaics.append((zoom, x0, y0, grid))

    def sample(lon, lat):
        lon = np.asarray(lon, dtype=np.float64)
        lat = np.asarray(lat, dtype=np.float64)
        out = np.full(lon.shape, np.nan)
        for zoom, x0, y0, grid in mosaics:
            n = 2 ** zoom
            fx = (lon + 180) / 360 * n
            fy = (1 - np.arcsinh(np.tan(np.radians(lat))) / np.pi) / 2 * n
            px = (fx - x0) * 256 - 0.5
            py = (fy - y0) * 256 - 0.5
            ix = np.clip(np.floor(px).astype(np.int64), 0, grid.shape[1] - 2)
            iy = np.clip(np.floor(py).astype(np.int64), 0, grid.shape[0] - 2)
            tx = np.clip(px - ix, 0.0, 1.0)
            ty = np.clip(py - iy, 0.0, 1.0)
            top = grid[iy, ix] * (1 - tx) + grid[iy, ix + 1] * tx
            bottom = grid[iy + 1, ix] * (1 - tx) + grid[iy + 1, ix + 1] * tx
            value = top * (1 - ty) + bottom * ty
            fill = np.isnan(out)
            out[fill] = value[fill]
        return out

    return sample
