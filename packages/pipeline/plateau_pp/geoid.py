"""The geoid height (metres of the geoid above the GRS80 ellipsoid) anywhere in Japan, from GSI's GSIGEO2011.

PLATEAU stores ellipsoidal heights; GSI's DEM and the filled-in buildings standing on it are orthometric. Putting the
two on one ground needs the geoid height of the place: it runs from about 30 m in Hokkaido to 43 m in Chubu (Tokyo
36.7 m, Fukuoka 32.6 m), so one national value floats or sinks buildings by metres.

The grid is PROJ-data's jp_gsi_gsigeo2011.tif (GSI's gsigeo2011_ver2_1.asc as GeoTIFF; CC BY 4.0, derivative work
created with permission「測量法に基づく国土地理院長承認(使用)R 2JHs 501」), fetched once into the shared cache
(<cache>/geoid/). Nodes are points (PixelIsPoint) every 1.5' of longitude and 1' of latitude from 120E 50N;
values are interpolated bilinearly, as PROJ does. GSI's own calculator agrees to a few tenths of a millimetre.
"""
from __future__ import annotations

import functools
import math
import urllib.request
from dataclasses import dataclass
from pathlib import Path

import numpy as np

GSIGEO2011_URL = "https://cdn.proj.org/jp_gsi_gsigeo2011.tif"


@dataclass(frozen=True)
class Grid:
    values: np.ndarray          # rows north to south, columns west to east
    lon0: float                 # the first node's longitude and latitude (north-west corner node)
    lat0: float
    dlon: float
    dlat: float
    nodata: float

    def height(self, lon: float, lat: float) -> float:
        c = (lon - self.lon0) / self.dlon
        r = (self.lat0 - lat) / self.dlat
        rows, cols = self.values.shape
        if not (0 <= c <= cols - 1 and 0 <= r <= rows - 1):
            raise ValueError(f"({lon}, {lat}) is outside the geoid grid")
        c0, r0 = min(int(math.floor(c)), cols - 2), min(int(math.floor(r)), rows - 2)
        fc, fr = c - c0, r - r0
        q = self.values[r0:r0 + 2, c0:c0 + 2].astype(np.float64)
        if np.any(q == self.nodata) or not np.all(np.isfinite(q)):
            raise ValueError(f"no geoid height near ({lon}, {lat})")
        top = q[0, 0] * (1 - fc) + q[0, 1] * fc
        bottom = q[1, 0] * (1 - fc) + q[1, 1] * fc
        return float(top * (1 - fr) + bottom * fr)


def _grid_path() -> Path:
    import shared_cache
    return shared_cache.cache_root() / "geoid" / "jp_gsi_gsigeo2011.tif"


def _read_geotiff(path: Path) -> Grid:
    from PIL import Image
    im = Image.open(path)
    tags = im.tag_v2
    sx, sy = tags[33550][:2]                       # ModelPixelScale
    i, j, _, x, y, _ = tags[33922][:6]             # ModelTiepoint: raster (i, j) is (x, y)
    keys = tags[34735]
    raster_type = dict((keys[k], keys[k + 3]) for k in range(4, len(keys), 4)).get(1025, 1)
    if raster_type != 2:
        raise ValueError(f"{path}: expected PixelIsPoint nodes, got raster type {raster_type}")
    return Grid(np.array(im, np.float32), lon0=x - i * sx, lat0=y + j * sy, dlon=sx, dlat=sy,
                nodata=float(tags.get(42113, "nan")))


@functools.lru_cache(maxsize=1)
def gsigeo2011() -> Grid:
    path = _grid_path()
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        part = path.with_suffix(".part")
        with urllib.request.urlopen(GSIGEO2011_URL, timeout=60) as r:
            part.write_bytes(r.read())
        part.replace(path)
    return _read_geotiff(path)


def geoid_height(lon: float, lat: float) -> float:
    """Metres of the geoid above the ellipsoid at lon, lat (JGD2011)."""
    return gsigeo2011().height(lon, lat)
