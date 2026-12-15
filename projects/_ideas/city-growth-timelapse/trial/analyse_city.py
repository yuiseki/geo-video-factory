"""Year-of-construction profile of one city's surviving buildings, with figures.

Data:
    REPO/tmp/.cache/city-growth-timelapse/buildings/<code>.parquet (from extract_buildings.py).
Method:
    Buildings with a valid year (1800..2030). Floor areas over 5,000 m2 that repeat on 2+ buildings are dropped
    (site totals copied onto each building). Per year: count and total floor area (uro:totalFloorArea).
    Shares before 1945, 1946-1980 (旧耐震), 1981 and later, and the median year (half the stock is younger).
    Decade maps: each building's centre as a dot coloured by decade. Height by year: 90th / 99th percentile and
    max of bldg:measuredHeight per 5-year bin. Hotspots: 500 m grid cells where one 5-year bin holds the largest
    share of the cell's buildings (bursts such as 団地 or 区画整理).
Output:
    trial/out/<code>_*.png and trial/out/<code>_summary.json
Usage:
    systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
      packages/pipeline/.venv/bin/python -I trial/analyse_city.py <code> <label>
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pyarrow.parquet as pq  # noqa: E402

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
SRC = REPO / "tmp" / ".cache" / "city-growth-timelapse" / "buildings"
OUT = HERE / "out"
for name in ["Noto Sans CJK JP", "IPAexGothic", "Noto Sans JP"]:
    try:
        from matplotlib import font_manager
        font_manager.findfont(name, fallback_to_default=False)
        plt.rcParams["font.family"] = name
        break
    except Exception:
        pass


def main() -> None:
    code, label = sys.argv[1], sys.argv[2]
    t = pq.read_table(SRC / f"{code}.parquet").to_pandas()
    total = len(t)
    # uro:totalFloorArea is sometimes the whole site's figure copied to every building on it (Kyoto University:
    # 1.82 million m2 on each campus building). Drop large values shared by several buildings.
    big = t.floor_area > 5000
    shared = t.floor_area.map(t.floor_area.value_counts()) >= 2
    s_dropped = int((big & shared).sum())
    t.loc[big & shared, "floor_area"] = None
    y = t[t.year.notna()].copy()
    y["year"] = y.year.astype(int)
    s = {"code": code, "label": label, "buildings": total, "with_year": len(y),
         "share_with_year": round(len(y) / total, 4),
         "with_floor_area_among_year": round(float(y.floor_area.notna().mean()), 4),
         "floor_area_dropped_shared_site_values": s_dropped}
    yrs = y.year.values
    s["median_year"] = float(np.median(yrs))
    fa = y.floor_area.fillna(0).values
    order = np.argsort(yrs)
    cum_fa = np.cumsum(fa[order]) / fa.sum() if fa.sum() else None
    s["median_year_by_floor_area"] = int(yrs[order][np.searchsorted(cum_fa, 0.5)]) if cum_fa is not None else None
    for a, b in [(1800, 1945), (1946, 1980), (1981, 2000), (2001, 2030), (1800, 1980)]:
        m = (yrs >= a) & (yrs <= b)
        s[f"share_{a}_{b}"] = round(float(m.mean()), 4)
        s[f"fa_share_{a}_{b}"] = round(float(fa[m].sum() / fa.sum()), 4) if fa.sum() else None
    s["oldest"] = y.nsmallest(15, "year")[["year", "lon", "lat", "usage", "structure", "height", "ward"]].to_dict("records")
    counts = y.groupby("year").size()
    s["top_years"] = {int(k): int(v) for k, v in counts.sort_values(ascending=False).head(12).items()}
    s["year_counts"] = {int(k): int(v) for k, v in counts.items()}
    areas = y.groupby("year").floor_area.sum()
    s["year_floor_area_m2"] = {int(k): round(float(v)) for k, v in areas.items()}

    # count and floor area per year
    fig, ax = plt.subplots(2, 1, figsize=(12, 7), sharex=True)
    ax[0].bar(counts.index, counts.values, width=1.0, color="#3b6ea8")
    ax[0].set_ylabel("棟数")
    ax[0].set_title(f"{label} 今ある建物の建築年 (PLATEAU、年のある {len(y):,} 棟 / 全 {total:,} 棟)")
    ax[1].bar(areas.index, areas.values / 1e4, width=1.0, color="#c4572e")
    ax[1].set_ylabel("延べ面積 (ha)")
    for a in ax:
        for x, txt in [(1945, "終戦"), (1964, "東京五輪"), (1970, "万博"), (1981, "新耐震"), (1991, "バブル崩壊")]:
            a.axvline(x, color="gray", lw=0.6, ls=":")
            a.text(x, a.get_ylim()[1] * 0.95, txt, fontsize=8, rotation=90, va="top")
    ax[1].set_xlim(1900, 2026)
    fig.tight_layout()
    fig.savefig(OUT / f"{code}_by_year.png", dpi=110)
    plt.close(fig)

    # decade maps
    decades = [(1800, 1944, "〜1944"), (1945, 1959, "1945-59"), (1960, 1969, "1960年代"), (1970, 1979, "1970年代"),
               (1980, 1989, "1980年代"), (1990, 1999, "1990年代"), (2000, 2009, "2000年代"), (2010, 2030, "2010年〜")]
    fig, axs = plt.subplots(2, 4, figsize=(20, 11))
    lat0 = np.radians(y.lat.mean())
    for (a, b, txt), axx in zip(decades, axs.flat):
        axx.scatter(t.lon, t.lat, s=0.05, c="#dddddd", lw=0, rasterized=True)
        m = y[(y.year >= a) & (y.year <= b)]
        axx.scatter(m.lon, m.lat, s=0.3, c="#c4272e", lw=0, rasterized=True)
        axx.set_title(f"{txt} に建った、今ある建物 {len(m):,} 棟")
        axx.set_aspect(1 / np.cos(lat0))
        axx.set_xticks([]); axx.set_yticks([])
    fig.suptitle(f"{label} 年代ごとの建物 (灰色は今のすべての建物)")
    fig.tight_layout()
    fig.savefig(OUT / f"{code}_decade_maps.png", dpi=90)
    plt.close(fig)

    # single map coloured by year
    fig, axx = plt.subplots(figsize=(12, 12))
    axx.scatter(t[t.year.isna()].lon, t[t.year.isna()].lat, s=0.05, c="#cccccc", lw=0, rasterized=True)
    sc = axx.scatter(y.lon, y.lat, s=0.15, c=y.year.clip(1940, 2025), cmap="turbo", lw=0, rasterized=True)
    fig.colorbar(sc, ax=axx, shrink=0.6, label="建築年")
    axx.set_aspect(1 / np.cos(lat0)); axx.set_xticks([]); axx.set_yticks([])
    axx.set_title(f"{label} 建築年で塗った今ある建物")
    fig.tight_layout()
    fig.savefig(OUT / f"{code}_year_map.png", dpi=110)
    plt.close(fig)

    # height by 5-year bin
    h = y[y.height.notna()]
    if len(h):
        bins = (h.year // 5) * 5
        g = h.groupby(bins).height
        q = g.quantile(0.99), g.max(), g.quantile(0.9)
        fig, axx = plt.subplots(figsize=(11, 5))
        axx.plot(q[1].index, q[1].values, label="最高", color="#c4272e")
        axx.plot(q[0].index, q[0].values, label="上位 1%", color="#3b6ea8")
        axx.plot(q[2].index, q[2].values, label="上位 10%", color="#777777")
        axx.axhline(31, color="gray", ls=":")
        axx.text(1905, 32, "31 m (旧・高さの制限)", fontsize=8)
        axx.set_xlim(1900, 2026); axx.set_ylabel("高さ (m)"); axx.legend()
        axx.set_title(f"{label} 建った年 (5 年ごと) と今の高さ")
        fig.tight_layout()
        fig.savefig(OUT / f"{code}_height_by_year.png", dpi=110)
        plt.close(fig)
        s["height_max_by_5y"] = {int(k): round(float(v), 1) for k, v in q[1].items()}
        s["tall_before_1970_over31m"] = int(((h.year < 1970) & (h.height > 31)).sum())
        s["tallest"] = h.nlargest(10, "height")[["year", "height", "lon", "lat", "usage"]].to_dict("records")

    # bursts: 500 m cells, dominant 5-year bin
    cx = (y.lon / (0.5 / (111.32 * np.cos(lat0)))).astype(int)
    cy = (y.lat / (0.5 / 110.57)).astype(int)
    y["cell"] = cx.astype(str) + "_" + cy.astype(str)
    y["bin5"] = (y.year // 5) * 5
    cell = y.groupby("cell").agg(n=("year", "size"), lon=("lon", "mean"), lat=("lat", "mean"), med=("year", "median"))
    dom = y.groupby(["cell", "bin5"]).size().rename("k").reset_index().sort_values("k").groupby("cell").tail(1)
    cell = cell.join(dom.set_index("cell"))
    cell["burst"] = cell.k / cell.n
    bursts = cell[cell.n >= 150].sort_values("burst", ascending=False).head(15)
    s["bursts"] = bursts.reset_index()[["lon", "lat", "n", "bin5", "k", "burst", "med"]].round(4).to_dict("records")
    old = cell[cell.n >= 150].sort_values("med").head(10)
    s["oldest_cells"] = old.reset_index()[["lon", "lat", "n", "med"]].round(4).to_dict("records")
    young = cell[cell.n >= 150].sort_values("med", ascending=False).head(10)
    s["youngest_cells"] = young.reset_index()[["lon", "lat", "n", "med"]].round(4).to_dict("records")
    pre = y.assign(pre=y.year <= 1945).groupby("cell").pre.mean()
    cell = cell.join(pre.rename("prewar_share"))
    s["prewar_cells"] = cell[cell.n >= 150].sort_values("prewar_share", ascending=False).head(10).reset_index()[
        ["lon", "lat", "n", "med", "prewar_share"]].round(4).to_dict("records")
    (OUT / f"{code}_summary.json").write_text(json.dumps(s, ensure_ascii=False, indent=1, default=str))
    print(json.dumps({k: v for k, v in s.items() if k not in ("year_counts", "year_floor_area_m2", "oldest", "tallest")},
                     ensure_ascii=False, default=str)[:3000])


if __name__ == "__main__":
    main()
