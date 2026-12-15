"""The three cities side by side: the wartime gap, the shape of the stock, the oldest places.

Data:
    REPO/tmp/.cache/city-growth-timelapse/buildings/{26100,01100,40100}.parquet (extract_buildings.py).
Method:
    Buildings per year as a share of each city's buildings with a year, 1900-1975 (3-year moving mean is NOT applied,
    so the round era years of Kyoto, e.g. 1912 = Taisho 1, stay visible). Mean buildings per year for 1930-37,
    1938-45, 1946-52, 1953-60. Kyoto: median year and pre-1946 share within 400 m of named points.
Output:
    trial/out/three_cities_wartime_gap.png, trial/out/three_cities_stats.json
Usage:
    uv run --no-project --with pandas --with pyarrow --with matplotlib python -I trial/compare_cities.py
"""
from __future__ import annotations

import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
SRC = REPO / "tmp/.cache/city-growth-timelapse/buildings"
plt.rcParams["font.family"] = "Noto Sans CJK JP"
CITIES = {"26100": "京都市 (空襲の被害が小さい、2025 年のデータ)", "01100": "札幌市 (戦災都市でない、2020 年のデータ)",
          "40100": "北九州市 (八幡などが空襲、2020 年のデータ)"}
KYOTO_POINTS = {"四条烏丸": (135.7596, 35.0036), "西陣 (今出川大宮)": (135.7500, 35.0296), "紫野 (大徳寺の南)": (135.7460, 35.0405),
                "祇園 (花見小路)": (135.7750, 35.0030), "岡崎・聖護院": (135.7800, 35.0130), "京都駅前": (135.7585, 34.9858),
                "伏見 (中書島)": (135.7640, 34.9300), "洛西ニュータウン": (135.6680, 34.9640)}


def near(t: pd.DataFrame, lon: float, lat: float, r: float = 400) -> pd.DataFrame:
    dx = (t.lon - lon) * 111320 * np.cos(np.radians(lat))
    dy = (t.lat - lat) * 110570
    return t[dx * dx + dy * dy <= r * r]


def main() -> None:
    stats = {}
    fig, ax = plt.subplots(figsize=(12, 5.5))
    for code, label in CITIES.items():
        t = pd.read_parquet(SRC / f"{code}.parquet", columns=["lon", "lat", "year"])
        y = t[t.year.notna()]
        c = y.year.astype(int).value_counts().sort_index()
        share = c / len(y) * 100
        sel = share.loc[1900:1975]
        ax.plot(sel.index, sel.values, label=label, lw=1.2)
        stats[code] = {f"{a}-{b}": round(float(c.loc[a:b].sum() / (b - a + 1)), 1)
                       for a, b in [(1930, 1937), (1938, 1945), (1946, 1952), (1953, 1960)]}
        if code == "26100":
            stats["kyoto_points"] = {}
            for name, (lon, lat) in KYOTO_POINTS.items():
                n = near(t, lon, lat)
                ny = n[n.year.notna()]
                stats["kyoto_points"][name] = {"buildings": len(n), "with_year": len(ny),
                                               "median_year": float(ny.year.median()) if len(ny) else None,
                                               "pre1946_share": round(float((ny.year <= 1945).mean()), 3) if len(ny) else None}
    for x, txt in [(1938, "国家総動員法"), (1945, "終戦"), (1950, "建築基準法")]:
        ax.axvline(x, color="gray", ls=":", lw=0.7)
        ax.text(x + 0.3, ax.get_ylim()[1] * 0.92, txt, fontsize=8)
    ax.set_ylabel("今ある建物のうち、その年に建った割合 (%)")
    ax.set_title("今ある建物の建築年 (PLATEAU)、1900〜1975 年")
    ax.legend(fontsize=9)
    fig.tight_layout()
    fig.savefig(HERE / "out" / "three_cities_wartime_gap.png", dpi=110)
    (HERE / "out" / "three_cities_stats.json").write_text(json.dumps(stats, ensure_ascii=False, indent=1))
    print(json.dumps(stats, ensure_ascii=False))


if __name__ == "__main__":
    main()
