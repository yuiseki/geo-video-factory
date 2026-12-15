"""G04-d (2009 年の 10 m DEM 由来の平均標高) を、いまの地理院の標高タイル (5 m レーザーがあれば 5 m) と比べる。

データ:
  - REPO/tmp/.cache/lowland-population/out/mesh_pop_elev.parquet (02_lowland_population.py の出力)
  - 国土地理院 標高タイル dem5a_png (z15) と dem_png (z14)。plateau_pp.gsi_dem_grid.dem_grid_sampler で取り、
    REPO/tmp/.cache/gsi にキャッシュ (共有)。

方法:
  いくつかの小さな矩形 (江東デルタ、西大阪、海部の低地、大潟村、名古屋市緑区の怪しいマス) について、
  人の住む 250 m マスごとに、マスの中を 10 x 10 点で標高タイルを引いて平均し、G04-d の平均標高と比べる。
  差 (タイル - G04-d) の中央値と、人口で重みを付けた「0 m 以下に住む人」の数を両方で出す。

使い方:
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with 'duckdb>=1.5.5' --with numpy --with pillow python -I trial/03_check_with_gsi_dem.py <repo>
"""
import sys
from pathlib import Path

import duckdb
import numpy as np

REPO = Path(sys.argv[1])
sys.path.insert(0, str(REPO / "packages" / "pipeline"))
from plateau_pp.gsi_dem_grid import dem_grid_sampler  # noqa: E402

BOXES = {
    "江東デルタ (江東・墨田・江戸川の一部)": (139.78, 35.64, 139.90, 35.74),
    "西大阪 (福島・西淀川・此花)": (135.40, 34.67, 135.50, 34.73),
    "海部の低地 (蟹江・弥富・津島の一部)": (136.70, 35.08, 136.80, 35.16),
    "大潟村 (総合中心地)": (139.94, 40.00, 139.98, 40.035),
    "名古屋市緑区・東海市の -3 m のマス": (136.905, 35.058, 136.925, 35.070),
}
DLAT, DLON = 7.5 / 3600, 11.25 / 3600  # 250 m マスの大きさ (度)


def main():
    con = duckdb.connect()
    pq = REPO / "tmp/.cache/lowland-population/out/mesh_pop_elev.parquet"
    for nm, (x0, y0, x1, y1) in BOXES.items():
        rows = con.execute(f"""
          SELECT c, sum(pop), any_value(elev_mean), any_value(lat), any_value(lon) FROM '{pq}'
          WHERE lon BETWEEN {x0} AND {x1} AND lat BETWEEN {y0} AND {y1} AND elev_mean IS NOT NULL
          GROUP BY c""").fetchall()
        f = dem_grid_sampler([x0 - 0.01, y0 - 0.01, x1 + 0.01, y1 + 0.01], REPO / "tmp/.cache/gsi")
        u = (np.arange(10) + 0.5) / 10 - 0.5
        diffs, pop, le0_g, le0_t = [], 0, 0, 0
        for c, p, g, lat, lon in rows:
            la, lo = np.meshgrid(lat + u * DLAT, lon + u * DLON)
            h = f(lo.ravel(), la.ravel())
            if np.all(np.isnan(h)):
                continue
            t = float(np.nanmean(h))
            diffs.append(t - g)
            pop += p
            le0_g += p if g <= 0 else 0
            le0_t += p if t <= 0 else 0
        d = np.array(diffs)
        if len(d) == 0:
            print(f"{nm}: no tile data"); continue
        print(f"{nm}: meshes={len(d)} pop={pop:,} diff(tile-G04d) median={np.median(d):+.2f} m "
              f"p10={np.percentile(d, 10):+.2f} p90={np.percentile(d, 90):+.2f}  "
              f"pop<=0m: G04d {le0_g:,} / tiles {le0_t:,}")


if __name__ == "__main__":
    main()
