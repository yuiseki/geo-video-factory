"""Every PLATEAU building of a city as one row: where, when built, how big, how tall.

Data:
    PLATEAU 3D Tiles (LOD1, else LOD2 no texture; the newest year in the catalog
    REPO/tmp/.cache/city-growth-timelapse/catalog/plateau-datasets.json), all leaf b3dm tiles,
    through the shared cache REPO/tmp/.cache/plateau-raw/.
Method:
    The b3dm batch table holds, per building, the JSON 'attributes' (CityGML attributes) and the binary columns
    _x, _y (centre, degrees), _zmin, _zmax. One row per gml:id (a building cut by a tile edge is kept once).
    year = bldg:yearOfConstruction if 1800..2030 else null; floor_area = uro:BuildingDetailAttribute
    uro:totalFloorArea (m2) if > 0; height = bldg:measuredHeight if > 0; usage = bldg:usage; structure =
    uro:buildingStructureType; storeys = bldg:storeysAboveGround if 0 < s < 9999.
Output:
    REPO/tmp/.cache/city-growth-timelapse/buildings/<code>.parquet
Usage:
    systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
      packages/pipeline/.venv/bin/python -I trial/extract_buildings.py <code> [<code> ...]
    <code> is a city code (e.g. 23100 for Nagoya, a designated city lists its wards) or a ward code (27127).
"""
from __future__ import annotations

import json
import struct
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO / "packages" / "pipeline"))
sys.path.insert(0, str(HERE))

from plateau_pp.plateau_3d import _cached_fetcher, _leaf_items  # noqa: E402
from probe_year_coverage import CATALOG, choose, detail, valid_year  # noqa: E402

OUT = REPO / "tmp" / ".cache" / "city-growth-timelapse" / "buildings"
fetch = _cached_fetcher(None, None)
CT = {"DOUBLE": "d", "FLOAT": "f", "BYTE": "b", "UNSIGNED_BYTE": "B", "SHORT": "h", "UNSIGNED_SHORT": "H",
      "INT": "i", "UNSIGNED_INT": "I"}


def tables(raw: bytes):
    _, _, _, fj, fb, bj, bb = struct.unpack_from("<4sIIIIII", raw)
    c = 28 + fj + fb
    batch = json.loads(raw[c:c + bj].rstrip(b" \0"))
    binary = raw[c + bj:c + bj + bb]
    return batch, binary


def column(batch, binary, key, n):
    v = batch.get(key)
    if isinstance(v, list):
        return v
    if isinstance(v, dict):
        fmt = CT[v["componentType"]]
        return list(struct.unpack_from(f"<{n}{fmt}", binary, v["byteOffset"]))
    return [None] * n


def num(v, lo=0.0, hi=1e9):
    return float(v) if isinstance(v, (int, float)) and lo < v < hi else None


def _s(v):
    return None if v is None else str(v)


def rows_of(uri: str) -> list[dict]:
    raw = fetch(uri)
    if raw[:4] != b"b3dm":
        return []
    batch, binary = tables(raw)
    attrs = batch.get("attributes") or []
    n = len(attrs)
    xs, ys = column(batch, binary, "_x", n), column(batch, binary, "_y", n)
    zmin, zmax = column(batch, binary, "_zmin", n), column(batch, binary, "_zmax", n)
    out = []
    for i, a in enumerate(attrs):
        if isinstance(a, str):
            a = json.loads(a)
        st = a.get("bldg:storeysAboveGround")
        out.append({
            "gml_id": _s(a.get("gml:id") or batch.get("gml_id", [None] * n)[i]),
            "lon": xs[i], "lat": ys[i],
            "year": valid_year(a.get("bldg:yearOfConstruction")),
            "floor_area": num(detail(a, "uro:totalFloorArea")),
            "height": num(a.get("bldg:measuredHeight"), 0, 1000),
            "zspan": (zmax[i] - zmin[i]) if zmax[i] is not None and zmin[i] is not None else None,
            "storeys": int(st) if isinstance(st, (int, float)) and 0 < st < 9999 else None,
            "usage": _s(a.get("bldg:usage")),
            "structure": _s(detail(a, "uro:buildingStructureType") or a.get("uro:buildingStructureType")),
            "survey_year": _s(detail(a, "uro:surveyYear")),
        })
    return out


def main() -> None:
    import pyarrow as pa
    import pyarrow.parquet as pq
    chosen = choose(json.loads(CATALOG.read_text())["datasets"])
    OUT.mkdir(parents=True, exist_ok=True)
    for code in sys.argv[1:]:
        ds = [d for d in chosen if (d["ward_code"] or d["city_code"]) == code or d["city_code"] == code]
        rows: dict[str, dict] = {}
        for d in ds:
            items = _leaf_items(d["url"], [-180, -90, 180, 90], fetch)
            with ThreadPoolExecutor(6) as pool:
                for part in pool.map(lambda it: rows_of(it["uri"]), items):
                    for r in part:
                        r["ward"] = d["ward"] or d["city"]
                        rows.setdefault(r["gml_id"], r)
            print(code, d["ward"] or d["city"], d["year"], len(items), "tiles", len(rows), "buildings so far", flush=True)
        table = pa.Table.from_pylist(list(rows.values()))
        pq.write_table(table, OUT / f"{code}.parquet")
        print(code, "done", table.num_rows)


if __name__ == "__main__":
    main()
