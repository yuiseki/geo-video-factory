"""低いマスだけ、いまの地理院の標高タイル (5 m レーザー優先) で平均標高を引き直し、0 m 以下・1 m 以下の人口を数え直す。

背景:
  03_check_with_gsi_dem.py で、G04-d (2009 年の 10 m DEM) は濃尾平野と大潟村で、いまのタイルより
  1 m 以上高く出ることが分かった (東京ではほぼ同じ)。そこで低いマスだけをタイルで引き直す。

データ:
  - REPO/tmp/.cache/lowland-population/out/mesh_pop_elev.parquet (02 の出力)
  - 国土地理院 標高タイル dem5a_png (z15)、無い所は dem_png (z14)。REPO/tmp/.cache/gsi に共有キャッシュ。

方法:
  1. 三大湾の矩形 (02 と同じ) と大潟村の中で、G04-d の平均標高が 2.5 m 以下の、人の住む 250 m マスを候補にする
     (全国の 3 m 以下を全部引き直すと、タイル数万枚で数時間かかったので、範囲を絞った)。
  2. 1 km マスごとに dem_grid_sampler を作り、250 m マスの中を 10 x 10 点で引いて平均する。
     タイルの取得は 1 枚ごとに 0.1 秒空ける。
  3. 候補の範囲の中で、タイルの平均と G04-d で 0 / 1 m 以下の人口を比べる (範囲の外は G04-d のまま)。
  出力: REPO/tmp/.cache/lowland-population/out/resampled.parquet、by_muni_tiles.csv、標準出力に要点。

使い方:
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with 'duckdb>=1.5.5' --with numpy --with pillow python -I trial/04_resample_with_gsi_dem.py <repo>
"""
import sys
import time
from collections import defaultdict
from pathlib import Path

import duckdb
import numpy as np

REPO = Path(sys.argv[1])
sys.path.insert(0, str(REPO / "packages" / "pipeline"))
from plateau_pp.gsi_dem_grid import dem_grid_sampler  # noqa: E402
from plateau_pp.gsi_footprints import default_fetch  # noqa: E402

DLAT, DLON = 7.5 / 3600, 11.25 / 3600
OUT = REPO / "tmp/.cache/lowland-population/out"
BAYS = {"東京湾": (139.55, 35.40, 140.15, 35.95), "伊勢湾": (136.45, 34.85, 136.95, 35.35),
        "大阪湾": (135.25, 34.55, 135.65, 34.85), "大潟村": (139.90, 39.95, 140.10, 40.10)}
REGION_SQL = " OR ".join(f"(lon BETWEEN {a} AND {c} AND lat BETWEEN {b} AND {d})" for a, b, c, d in BAYS.values())


def polite_fetch(url):
    time.sleep(0.1)
    return default_fetch(url)


def main():
    con = duckdb.connect()
    rows = con.execute(f"""
      SELECT c, any_value(lat), any_value(lon), any_value(elev_mean) FROM '{OUT / 'mesh_pop_elev.parquet'}'
      WHERE elev_mean <= 2.5 AND pop > 0 AND ({REGION_SQL}) GROUP BY c""").fetchall()
    groups = defaultdict(list)
    for c, lat, lon, g in rows:
        groups[c // 100].append((c, lat, lon))
    print(f"candidates={len(rows):,} km_cells={len(groups):,}", flush=True)
    u = (np.arange(10) + 0.5) / 10 - 0.5
    res = []
    for i, (k, ms) in enumerate(sorted(groups.items())):
        lats = [m[1] for m in ms]
        lons = [m[2] for m in ms]
        f = dem_grid_sampler([min(lons) - DLON, min(lats) - DLAT, max(lons) + DLON, max(lats) + DLAT],
                             REPO / "tmp/.cache/gsi", fetch=polite_fetch)
        for c, lat, lon in ms:
            la, lo = np.meshgrid(lat + u * DLAT, lon + u * DLON)
            h = f(lo.ravel(), la.ravel())
            res.append((c, None if np.all(np.isnan(h)) else float(np.nanmean(h))))
        if i % 100 == 0:
            print(f"  {i}/{len(groups)}", flush=True)
    con.execute("CREATE TABLE r (c BIGINT, elev_tile DOUBLE)")
    con.executemany("INSERT INTO r VALUES (?, ?)", res)
    con.execute(f"""
      CREATE TABLE t AS SELECT m.*, r.elev_tile, coalesce(r.elev_tile, m.elev_mean) AS elev_best
      FROM '{OUT / 'mesh_pop_elev.parquet'}' m LEFT JOIN r USING (c)""")
    con.execute(f"COPY t TO '{OUT / 'resampled.parquet'}'")
    tot = con.execute("SELECT sum(pop) FROM t").fetchall()[0][0]
    print("== 全国 (タイルで引き直した平均標高、引き直していないマスは G04-d) ==")
    for th in (-2, -1, 0, 1, 2):
        a, b = con.execute(f"SELECT sum(pop) FILTER (WHERE elev_best <= {th}), sum(pop) FILTER (WHERE elev_mean <= {th}) FROM t").fetchall()[0]
        print(f"  <= {th:>3} m: tiles {a or 0:>11,} ({(a or 0) / tot * 100:4.2f}%)   G04-d {b or 0:>11,}")
    print("== 都道府県 (<=0 m, <=1 m) ==")
    for r in con.execute("""SELECT pref, sum(pop) FILTER (WHERE elev_best <= 0) a, sum(pop) FILTER (WHERE elev_best <= 1) b
                            FROM t GROUP BY pref HAVING a > 0 ORDER BY a DESC LIMIT 15""").fetchall():
        print(f"  {r[0]} {r[1]:,} {r[2]:,}")
    con.execute(f"""
      COPY (SELECT code5, pref, name, sum(pop) mesh_pop,
              sum(pop) FILTER (WHERE elev_best <= 0) le0, sum(pop) FILTER (WHERE elev_best <= 1) le1,
              round(sum(pop) FILTER (WHERE elev_best <= 0) / sum(pop), 3) share_le0,
              round(sum(pop * elev_best) / sum(pop), 2) popw_elev
            FROM t GROUP BY ALL HAVING le1 > 0 ORDER BY le0 DESC NULLS LAST)
      TO '{OUT / 'by_muni_tiles.csv'}' (HEADER)""")
    print("== 三大湾 (02 と同じ矩形) ==")
    for nm, (x0, y0, x1, y1) in BAYS.items():
        r = con.execute(f"""SELECT sum(pop) FILTER (WHERE elev_best <= 0), sum(pop) FILTER (WHERE elev_best <= 1),
                                   sum(pop) FILTER (WHERE elev_mean <= 0), sum(pop) FILTER (WHERE elev_mean <= 1)
                            FROM t WHERE lon BETWEEN {x0} AND {x1} AND lat BETWEEN {y0} AND {y1}""").fetchall()[0]
        print(f"  {nm}: tiles <=0 {r[0] or 0:,}  <=1 {r[1] or 0:,}   G04-d <=0 {r[2] or 0:,}  <=1 {r[3] or 0:,}")
    print("== done ==")


if __name__ == "__main__":
    main()
