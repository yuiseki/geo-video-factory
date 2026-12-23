"""都道府県と市町村の形を軽くして tmp/.cache/shorts-kit/ に置く。1 度だけ流す。
環境変数 HF_DATA に、公開データセット jp-admin の親フォルダを入れる。"""

import os
from pathlib import Path
import pickle
import numpy as np
import pyarrow.parquet as pq
import shapely

CACHE = Path(__file__).resolve().parents[5] / "tmp/.cache/shorts-kit"


def rings(wkb, tol):
    if wkb is None:
        return []
    g = shapely.simplify(shapely.from_wkb(wkb), tol)
    got = [np.asarray(p.exterior.coords, np.float32)[:, :2] for p in getattr(g, "geoms", [g]) if not p.is_empty]
    return sorted((r for r in got if np.ptp(r[:, 0]) > tol or np.ptp(r[:, 1]) > tol), key=len, reverse=True)


if __name__ == "__main__":
    CACHE.mkdir(parents=True, exist_ok=True)
    data = Path(os.environ["HF_DATA"]) / "jp-admin-2026-09/data"
    t = pq.read_table(data / "prefectures.parquet", columns=["pref", "geometry"]).to_pylist()
    for name, tol in (("prefs", 0.004), ("prefs-fine", 0.0006)):
        (CACHE / f"{name}.pkl").write_bytes(pickle.dumps({r["pref"]: rings(r["geometry"], tol) for r in t}))
    t = pq.read_table(data / "municipalities.parquet", columns=["pref", "city", "ward", "name", "population", "geometry"]).to_pylist()
    out = [(r["pref"], r["city"], r["ward"], r["name"], r["population"], rings(r["geometry"], 0.0008)) for r in t]
    (CACHE / "towns.pkl").write_bytes(pickle.dumps(out))
    print(len(out), [f"{f.name} {f.stat().st_size >> 20} MB" for f in CACHE.iterdir()])
