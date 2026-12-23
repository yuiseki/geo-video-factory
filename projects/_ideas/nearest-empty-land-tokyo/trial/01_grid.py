"""東京駅のまわりの、人口・陸・水面の格子を作る。

データ:
  令和2年国勢調査 250 m メッシュ T001102 (JGD2000)、T001142 (JGD2011)。人口 0 のマスは行が無い。
  市区町村の境界 jp-admin-2026-09 (国勢調査 2020 の小地域境界から)。
  国勢調査の小地域境界 estat-boundary-2020 のうち HCODE 8154 (水面調査区)。
  OSM 日本の抽出 2026-08-31 の水面 (ODbL)。
方法:
  経度 138.0〜141.2、緯度 34.5〜37.2 を、250 m マス (1/320 度 x 1/480 度) を 5x5 に割った約 50 m の画素で塗り、
  マスごとに陸の割合を出す。陸 = 市区町村の中で、水面調査区でも OSM の水面でもない所。
出力: tmp/.cache/nearest-empty-land-tokyo/grid.npz (pop2000, pop2011, land = 陸の割合, raw = 水面を抜く前の割合)
使い方 (リポジトリの根で。HF_PUBLISHED に手元のデータの置き場を入れる):
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
    env HF_PUBLISHED=... uv run --no-project --with 'duckdb>=1.5.5' --with rasterio --with shapely --with pyarrow --with numpy \
    python projects/_ideas/nearest-empty-land-tokyo/trial/01_grid.py
"""
import math
import os
from pathlib import Path

import duckdb
import numpy as np
import shapely
from rasterio.features import rasterize
from rasterio.transform import Affine

PUB = Path(os.environ['HF_PUBLISHED'])
CACHE = Path('tmp/.cache/nearest-empty-land-tokyo')
LON0, LON1, LAT0, LAT1 = 138.0, 141.2, 34.5, 37.2
DX, DY, K = 1 / 320, 1 / 480, 5
NX, NY = round((LON1 - LON0) / DX), round((LAT1 - LAT0) / DY)


def mesh_index(code):
    p, u, q, r, s, t, h, v = int(code[:2]), int(code[2:4]), *(int(c) for c in code[4:10])
    iy = ((p * 8 + q) * 10 + s) * 4 + 2 * (h in (3, 4)) + (v in (3, 4))
    ix = ((u * 8 + r) * 10 + t) * 4 + 2 * (h in (2, 4)) + (v in (2, 4))
    return iy, ix


def population(con, table, col):
    pop = np.zeros((NY, NX), np.int32)
    ix0, iy1 = round((LON0 - 100) / DX), round(LAT1 / DY)
    seen = {}
    for code, v in con.execute(f"select KEY_CODE, {col} from '{PUB}/estat-census-mesh-250m-2020/data/parquet/{table}.parquet'").fetchall():
        iy, ix = mesh_index(code)
        r, c = iy1 - 1 - iy, ix - ix0
        if 0 <= r < NY and 0 <= c < NX:
            assert v not in ('*', '', None) and int(v) > 0, (code, v)
            pop[r, c] += int(v)  # 県境のマスは県ごとに行が分かれる
            seen[code] = seen.get(code, 0) + 1
    print(table, 'cells', len(seen), 'split by prefecture', sum(n > 1 for n in seen.values()), 'pop', pop.sum())
    return pop


def burn(geoms):
    t = Affine(DX / K, 0, LON0, 0, -DY / K, LAT1)
    return rasterize(((g, 1) for g in geoms), out_shape=(NY * K, NX * K), transform=t, dtype='uint8')


def frac(a):
    return a.reshape(NY, K, NX, K).mean(axis=(1, 3)).astype(np.float32)


def main():
    con = duckdb.connect()
    con.execute("load spatial; set memory_limit='3GB'; set threads=2")
    p0 = population(con, 'T001102', 'T001102001')
    p1 = population(con, 'T001142', 'T001142001')
    box = shapely.box(LON0, LAT0, LON1, LAT1)
    g = [shapely.from_wkb(bytes(r[0])) for r in con.execute(f"select ST_AsWKB(geometry) from '{PUB}/jp-admin-2026-09/data/municipalities.parquet' where geometry is not null").fetchall()]
    raw = burn([x for x in g if x.intersects(box)])
    w = [shapely.from_wkb(bytes(r[0])) for r in con.execute(f"select geometry from '{PUB}/estat-boundary-2020/data/parquet/r2ka*.parquet' where HCODE = '8154'").fetchall()]
    sea = burn(w)
    R = 6378137.0
    merc = lambda la: R * math.log(math.tan(math.pi / 4 + math.radians(la) / 2))
    rows = con.execute(f"""select ST_AsWKB(way) from '{PUB}/osm-japan-src-2026-08/data/parquet/planet_osm_polygon.parquet'
        where bbox.xmin < {R * math.radians(LON1)} and bbox.xmax > {R * math.radians(LON0)}
          and bbox.ymin < {merc(LAT1)} and bbox.ymax > {merc(LAT0)}
          and ("natural" = 'water' or waterway = 'riverbank' or landuse in ('reservoir','basin')) and way_area > 5000""").fetchall()

    def inv(xy):
        return np.column_stack([np.degrees(xy[:, 0] / R), np.degrees(2 * np.arctan(np.exp(xy[:, 1] / R)) - math.pi / 2)])
    water = burn([shapely.transform(shapely.from_wkb(bytes(r[0])), inv) for r in rows])
    print('osm water polygons', len(rows))
    np.savez_compressed(CACHE / 'grid.npz', pop2000=p0, pop2011=p1, raw=frac(raw & (1 - sea)), land=frac(raw & (1 - sea) & (1 - water)))


if __name__ == '__main__':
    main()
