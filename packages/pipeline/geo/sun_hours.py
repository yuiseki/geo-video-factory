"""Hours of direct sun on the ground of a city: the sun's path, a raster of surface heights, and the shadows on it.

The surface is a 2.5D raster (a DSM): ground height where nothing stands, the highest building surface where
something does. A cell is in shade when, walking from its centre toward the sun, the surface rises above the line
to the sun. Overhangs, elevated roads and trees are not in a 2.5D raster: under an elevated road the ground counts
as sunny.

Coordinates are metres east, north, up in one local frame (plateau_mesh.manifest_triangles gives PLATEAU++ in it).
Rows of a raster run from north (row 0) to south, columns from west to east.

The sun's position follows the NOAA solar calculator (Meeus, Astronomical Algorithms): about 0.01 degree for
dates within a few centuries of 2000, without refraction (refraction lifts the sun by about 0.5 degree only near
the horizon).
"""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timedelta, timezone

import numpy as np


# --- the sun --------------------------------------------------------------------------------------------------

def _unix_seconds(when) -> tuple[np.ndarray, bool]:
    if isinstance(when, datetime):
        return np.array(when.timestamp()), True
    if isinstance(when, np.ndarray) and np.issubdtype(when.dtype, np.datetime64):
        return when.astype("datetime64[ms]").astype(np.int64) / 1000.0, False
    return np.array([t.timestamp() for t in when]), False


def sun_position(lon: float, lat: float, when) -> tuple[np.ndarray, np.ndarray]:
    """(azimuth, elevation) in degrees of the sun's centre seen from lon, lat at `when` (an aware datetime, a list of
    them or datetime64 in UTC). Azimuth is clockwise from north; elevation is geometric (no refraction)."""
    seconds, _ = _unix_seconds(when)
    jd = seconds / 86400.0 + 2440587.5
    t = (jd - 2451545.0) / 36525.0
    l0 = np.radians((280.46646 + t * (36000.76983 + t * 0.0003032)) % 360)
    m = np.radians(357.52911 + t * (35999.05029 - 0.0001537 * t))
    e = 0.016708634 - t * (0.000042037 + 0.0000001267 * t)
    c = (np.sin(m) * (1.914602 - t * (0.004817 + 0.000014 * t)) + np.sin(2 * m) * (0.019993 - 0.000101 * t)
         + np.sin(3 * m) * 0.000289)
    omega = np.radians(125.04 - 1934.136 * t)
    apparent = np.radians(np.degrees(l0) + c - 0.00569 - 0.00478 * np.sin(omega))
    eps0 = 23 + (26 + (21.448 - t * (46.815 + t * (0.00059 - t * 0.001813))) / 60) / 60
    eps = np.radians(eps0 + 0.00256 * np.cos(omega))
    decl = np.arcsin(np.sin(eps) * np.sin(apparent))
    y = np.tan(eps / 2) ** 2
    eot = 4 * np.degrees(y * np.sin(2 * l0) - 2 * e * np.sin(m) + 4 * e * y * np.sin(m) * np.cos(2 * l0)
                         - 0.5 * y * y * np.sin(4 * l0) - 1.25 * e * e * np.sin(2 * m))
    minutes = (seconds % 86400.0) / 60.0
    hour_angle = np.radians((minutes + eot + 4 * lon) / 4 - 180)
    phi = np.radians(lat)
    cos_zenith = np.sin(phi) * np.sin(decl) + np.cos(phi) * np.cos(decl) * np.cos(hour_angle)
    elevation = 90 - np.degrees(np.arccos(np.clip(cos_zenith, -1, 1)))
    azimuth = (np.degrees(np.arctan2(np.sin(hour_angle),
                                     np.cos(hour_angle) * np.sin(phi) - np.tan(decl) * np.cos(phi))) + 180) % 360
    return azimuth, elevation


def day_positions(lon: float, lat: float, day: str, start_hour: float, end_hour: float, step_minutes: float,
                  utc_offset_hours: float = 9.0):
    """Sun positions at the middle of each step between start_hour and end_hour (local clock time) on `day`
    (YYYY-MM-DD): (times, azimuths, elevations). Each position stands for step_minutes of sunshine."""
    tz = timezone(timedelta(hours=utc_offset_hours))
    start = datetime.fromisoformat(day).replace(tzinfo=tz) + timedelta(hours=start_hour)
    count = int(round((end_hour - start_hour) * 60 / step_minutes))
    times = [start + timedelta(minutes=step_minutes * (i + 0.5)) for i in range(count)]
    az, el = sun_position(lon, lat, times)
    return times, az, el


# --- the surface ----------------------------------------------------------------------------------------------

@dataclass(frozen=True)
class Grid:
    """A north-up raster: the west and north edges in metres, square cells, nx columns and ny rows."""
    west: float
    north: float
    cell: float
    nx: int
    ny: int

    def centres(self) -> tuple[np.ndarray, np.ndarray]:
        """(x, y) of every cell centre, each (ny, nx)."""
        x = self.west + (np.arange(self.nx) + 0.5) * self.cell
        y = self.north - (np.arange(self.ny) + 0.5) * self.cell
        return np.meshgrid(x, y)


def rasterize_max(tris: np.ndarray, grid: Grid, ground: np.ndarray) -> np.ndarray:
    """The highest of `ground` and every triangle above each cell centre: (ny, nx). Triangles are (n, 3, 3) in the
    grid's frame. Vertical triangles (walls) cover no centre and are skipped; roofs carry the height."""
    dsm = np.array(ground, dtype=np.float64, copy=True)
    tris = np.asarray(tris, np.float64)
    a, b, c = tris[:, 0], tris[:, 1], tris[:, 2]
    area2 = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (c[:, 0] - a[:, 0]) * (b[:, 1] - a[:, 1])
    keep = np.abs(area2) > 1e-9
    a, b, c, area2 = a[keep], b[keep], c[keep], area2[keep]
    xs = np.stack([a[:, 0], b[:, 0], c[:, 0]], 1)
    ys = np.stack([a[:, 1], b[:, 1], c[:, 1]], 1)
    # columns and rows whose centres can fall inside each triangle's box
    c0 = np.ceil((xs.min(1) - grid.west) / grid.cell - 0.5).astype(int).clip(0, grid.nx)
    c1 = np.floor((xs.max(1) - grid.west) / grid.cell - 0.5).astype(int).clip(-1, grid.nx - 1)
    r0 = np.ceil((grid.north - ys.max(1)) / grid.cell - 0.5).astype(int).clip(0, grid.ny)
    r1 = np.floor((grid.north - ys.min(1)) / grid.cell - 0.5).astype(int).clip(-1, grid.ny - 1)
    for i in np.flatnonzero((c1 >= c0) & (r1 >= r0)):
        cols = np.arange(c0[i], c1[i] + 1)
        rows = np.arange(r0[i], r1[i] + 1)
        px = grid.west + (cols + 0.5) * grid.cell
        py = grid.north - (rows + 0.5) * grid.cell
        px, py = np.meshgrid(px, py)
        w1 = ((px - a[i, 0]) * (c[i, 1] - a[i, 1]) - (c[i, 0] - a[i, 0]) * (py - a[i, 1])) / area2[i]
        w2 = ((b[i, 0] - a[i, 0]) * (py - a[i, 1]) - (px - a[i, 0]) * (b[i, 1] - a[i, 1])) / area2[i]
        w0 = 1 - w1 - w2
        inside = (w0 >= -1e-9) & (w1 >= -1e-9) & (w2 >= -1e-9)
        if not inside.any():
            continue
        z = w0 * a[i, 2] + w1 * b[i, 2] + w2 * c[i, 2]
        block = dsm[rows[0]:rows[-1] + 1, cols[0]:cols[-1] + 1]
        np.maximum(block, np.where(inside, z, -np.inf), out=block)
    return dsm


# --- shadows --------------------------------------------------------------------------------------------------

def _step_distances(cell: float, max_distance: float, near: float = 100.0, ratio: float = 0.01) -> np.ndarray:
    """Distances to sample along a ray: every cell out to `near` cells, then growing by `ratio` of the distance,
    so a far wall thicker than 1% of its distance is not stepped over."""
    out, d = [], cell
    while d <= max_distance:
        out.append(d)
        d += cell if d < near * cell else max(cell, d * ratio)
    return np.array(out)


def _obstruction(dsm: np.ndarray, cell: float, east: float, north: float, slope: float, distances) -> np.ndarray:
    """For every cell, the highest of (surface at distance d toward the sun) - d * slope over the distances:
    the cell is in shade when this stands above its own surface. -inf where no sample falls inside the raster."""
    ny, nx = dsm.shape
    need = np.full(dsm.shape, -np.inf, dsm.dtype)
    seen = set()
    for d in distances:
        dc, dr = int(round(d * east / cell)), int(round(-d * north / cell))
        if (dc, dr) in seen or (dc == 0 and dr == 0) or abs(dc) >= nx or abs(dr) >= ny:
            continue
        seen.add((dc, dr))
        drop = dsm.dtype.type(np.hypot(dc, dr) * cell * slope)
        # cells (r, c) whose sample (r + dr, c + dc) is inside the raster
        tr = slice(max(0, -dr), ny - max(0, dr))
        tc = slice(max(0, -dc), nx - max(0, dc))
        sr = slice(max(0, dr), ny - max(0, -dr))
        sc = slice(max(0, dc), nx - max(0, -dc))
        np.maximum(need[tr, tc], dsm[sr, sc] - drop, out=need[tr, tc])
    return need


def shadow_mask(dsm: np.ndarray, cell: float, azimuth: float, elevation: float,
                max_distance: float | None = None) -> np.ndarray:
    """True where the cell centre does not see the sun at (azimuth, elevation) degrees, by marching from every
    cell toward the sun. Beyond the raster's edge nothing stands, so cells whose ray leaves the raster early may be
    sunny when they are not: trust only the inner part a ray of max_distance stays in. Slow; shadow_sweep gives
    the same answer in one pass and is what sun_hours uses."""
    dsm = np.asarray(dsm)
    if not np.issubdtype(dsm.dtype, np.floating):
        dsm = dsm.astype(np.float64)
    if elevation <= 0:
        return np.ones(dsm.shape, bool)
    slope = np.tan(np.radians(elevation))
    rise = float(np.nanmax(dsm) - np.nanmin(dsm))
    reach = rise / slope if max_distance is None else min(max_distance, rise / slope)
    east, north = np.sin(np.radians(azimuth)), np.cos(np.radians(azimuth))
    need = _obstruction(dsm, cell, east, north, slope, _step_distances(cell, reach))
    return need > dsm + dsm.dtype.type(1e-3)


def shadow_sweep(dsm: np.ndarray, cell: float, azimuth: float, elevation: float) -> np.ndarray:
    """The same shadows as shadow_mask, in one pass. The raster is cut into digital lines running toward the sun
    (one cell per step along the axis nearer the sun's direction); along each line a cell is in shade when some
    cell farther toward the sun stands above the line to the sun, which a running maximum of
    h - distance * tan(elevation) finds for the whole line at once. Distance is unlimited within the raster."""
    h = np.asarray(dsm, np.float64)
    if elevation <= 0:
        return np.ones(h.shape, bool)
    slope = np.tan(np.radians(elevation))
    east, north = np.sin(np.radians(azimuth)), np.cos(np.radians(azimuth))
    along, across = east, -north            # toward the sun, in columns and rows per step
    transpose = abs(across) > abs(along)
    if transpose:
        h, along, across = h.T, across, along
    flip = along < 0
    if flip:
        h, along = h[:, ::-1], -along
    t = across / along                      # rows per column, |t| <= 1
    ny, nx = h.shape
    cols = np.arange(nx)
    off = np.rint(cols * t).astype(np.int64)
    lines = ny + off.max() - off.min()
    rows = np.arange(lines)[:, None] - off.max() + off[None, :]
    valid = (rows >= 0) & (rows < ny)
    sheared = np.where(valid, h[np.clip(rows, 0, ny - 1), cols[None, :]], -np.inf)
    g = sheared - cols * (cell * np.hypot(1.0, t) * slope)
    ahead = np.full(g.shape, -np.inf)
    ahead[:, :-1] = np.maximum.accumulate(g[:, :0:-1], axis=1)[:, ::-1]
    shade_lines = ahead > g + 1e-3
    shade = np.zeros(h.shape, bool)
    shade[rows[valid], np.broadcast_to(cols, rows.shape)[valid]] = shade_lines[valid]
    if flip:
        shade = shade[:, ::-1]
    if transpose:
        shade = shade.T
    return shade


def sun_hours(dsm: np.ndarray, cell: float, azimuths, elevations, step_hours: float) -> np.ndarray:
    """Hours of direct sun per cell: step_hours for every sun position the cell sees."""
    hours = np.zeros(np.shape(dsm))
    for az, el in zip(np.atleast_1d(azimuths), np.atleast_1d(elevations)):
        if el > 0:
            hours += ~shadow_sweep(dsm, cell, float(az), float(el)) * step_hours
    return hours
