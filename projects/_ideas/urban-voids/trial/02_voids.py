"""Find population-zero holes surrounded by dense residential cells (250 m census mesh).

Data: REPO/tmp/.cache/urban-voids/grid.npz from 01_mesh_grid.py.
Method:
  void cell  = land, not inland water (OSM), population 0 (no census record).
  dense cell = population density >= 4,000 per km2 (the DID density threshold).
  Voids are 4-connected components of void cells. For each component:
    band = cells within 1 km (4 cells, chessboard) of the component, excluding the
    component itself and water/sea cells.
    enclosure = share of band cells that are dense.
  Components touching the sea or water are flagged (shore) but kept.
  Candidates: area >= 0.3 km2 and enclosure >= 0.5.
Output: trial/out/voids_mesh.csv (all candidates, ranked by area), printed top list.
Usage:
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with scipy --with numpy python -I trial/02_voids.py
"""
import csv
import math
from pathlib import Path

import numpy as np
from scipy import ndimage

REPO = Path('/home/yuiseki/Workspaces/repos/__yuiseki/geo-video-factory')
HERE = REPO / 'projects/_ideas/urban-voids/trial'
g = np.load(REPO / 'tmp/.cache/urban-voids/grid.npz')
pop, land, water = g['pop'], g['land'].astype(bool), g['water'].astype(bool)
lon0, lat1, dx, dy = float(g['lon0']), float(g['lat1']), float(g['dx']), float(g['dy'])
NY, NX = pop.shape
lat_c = lat1 - (np.arange(NY) + 0.5) * dy
cell_km2 = (dy * 111.32) * (dx * 111.32 * np.cos(np.radians(lat_c)))  # per row
dens = pop / cell_km2[:, None]
dense = dens >= 4000
void = land & ~water & (pop == 0)
wet = (~land) | water

lab, n = ndimage.label(void)
print('components', n)
objs = ndimage.find_objects(lab)
B = 4
rows = []
for i, sl in enumerate(objs, start=1):
    r0, r1 = max(sl[0].start - B, 0), min(sl[0].stop + B, NY)
    c0, c1 = max(sl[1].start - B, 0), min(sl[1].stop + B, NX)
    comp = lab[r0:r1, c0:c1] == i
    ncell = int(comp.sum())
    if ncell < 4:
        continue
    area = float((comp * cell_km2[r0:r1, None]).sum())
    if area < 0.3:
        continue
    if ncell > 20000:  # mountains and open country
        continue
    band = ndimage.binary_dilation(comp, structure=np.ones((3, 3)), iterations=B) & ~comp
    ring = ndimage.binary_dilation(comp, structure=np.ones((3, 3))) & ~comp
    wetw = wet[r0:r1, c0:c1]
    bandl = band & ~wetw
    if bandl.sum() == 0:
        continue
    enc = float(dense[r0:r1, c0:c1][bandl].mean())
    ring_dense = float(dense[r0:r1, c0:c1][ring & ~wetw].mean()) if (ring & ~wetw).any() else 0.0
    shore = float(wetw[ring].mean())
    band_pop = float(pop[r0:r1, c0:c1][bandl].sum())
    rr, cc = np.nonzero(comp)
    lat = lat1 - (r0 + rr.mean() + 0.5) * dy
    lon = lon0 + (c0 + cc.mean() + 0.5) * dx
    rows.append(dict(id=i, area_km2=round(area, 3), cells=ncell, enclosure=round(enc, 3),
                     ring_dense=round(ring_dense, 3), shore=round(shore, 3),
                     band_pop=int(band_pop), lat=round(lat, 5), lon=round(lon, 5),
                     bbox=f"{lon0 + c0*dx + B*dx:.5f},{lat1 - (r1-B)*dy:.5f},{lon0 + (c1-B)*dx:.5f},{lat1 - (r0+B)*dy:.5f}"))
cand = [r for r in rows if r['enclosure'] >= 0.5]
cand.sort(key=lambda r: -r['area_km2'])
(HERE / 'out').mkdir(exist_ok=True)
with open(HERE / 'out/voids_mesh.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(cand)
with open(HERE / 'out/voids_mesh_all.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
    w.writeheader()
    w.writerows(sorted(rows, key=lambda r: -r['area_km2']))
print('candidates', len(cand))
for r in cand[:60]:
    print(r)
