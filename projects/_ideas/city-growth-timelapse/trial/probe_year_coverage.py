"""Which PLATEAU cities carry bldg:yearOfConstruction (建築年), and for what share of buildings.

Data:
    PLATEAU data catalog API (https://api.plateauview.mlit.go.jp/datacatalog/plateau-datasets), all 'bldg' datasets.
    For every city (or ward of a designated city) the newest year's LOD1 3D Tiles (else LOD2 no texture).
    Tiles go through the shared cache REPO/tmp/.cache/plateau-raw/ (shared_cache.cached_fetch).
Method:
    Up to N leaf tiles (b3dm) per city, evenly spaced in the sorted list of leaves. The b3dm batch table carries
    'attributes', the CityGML attributes of each building as JSON. A building "has a year" when
    attributes['bldg:yearOfConstruction'] is an integer in 1800..2030 (PLATEAU writes 9999 / 0 / -9999 for unknown).
    Also records uro:BuildingDetailAttribute/uro:totalFloorArea (延べ面積) and buildingStructureType presence.
Output:
    trial/out/year_coverage.csv (one row per city: code, name, year of data, tiles sampled, buildings, share with
    year, share with floor area, median year).
Usage:
    systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
      packages/pipeline/.venv/bin/python -I trial/probe_year_coverage.py [tiles_per_city=3]
"""
from __future__ import annotations

import csv
import json
import statistics
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
sys.path.insert(0, str(REPO / "packages" / "pipeline"))

from plateau_pp.plateau_3d import _cached_fetcher, _leaf_items, parse_b3dm  # noqa: E402

CATALOG = REPO / "tmp" / ".cache" / "city-growth-timelapse" / "catalog" / "plateau-datasets.json"
fetch = _cached_fetcher(None, None)


def valid_year(v) -> int | None:
    try:
        y = int(str(v)[:4])
    except (TypeError, ValueError):
        return None
    return y if 1800 <= y <= 2030 else None


def detail(attrs: dict, key: str):
    for d in attrs.get("uro:BuildingDetailAttribute") or []:
        if isinstance(d, dict) and key in d:
            return d[key]
    return None


def choose(datasets: list[dict]) -> list[dict]:
    by_code: dict[str, list[dict]] = {}
    for d in datasets:
        if d["type_en"] != "bldg" or d["format"] != "3D Tiles":
            continue
        by_code.setdefault(d["ward_code"] or d["city_code"], []).append(d)
    chosen = []
    for code, ds in sorted(by_code.items()):
        newest = max(d["year"] for d in ds)
        ds = [d for d in ds if d["year"] == newest]
        rank = lambda d: (d["lod"] != "1", d["lod"] != "2" or d["texture"], d["file_size"] or 0)
        chosen.append(sorted(ds, key=rank)[0])
    return chosen


def probe(d: dict, n: int) -> dict:
    row = {"code": d["ward_code"] or d["city_code"], "pref": d["pref"], "city": d["city"], "ward": d["ward"] or "",
           "data_year": d["year"], "lod": d["lod"], "tiles": 0, "leaves": 0, "buildings": 0, "with_year": 0,
           "with_floor_area": 0, "with_structure": 0, "median_year": "", "min_year": "", "error": ""}
    try:
        items = _leaf_items(d["url"], [-180, -90, 180, 90], fetch)
        row["leaves"] = len(items)
        picks = sorted({round(i * (len(items) - 1) / max(n - 1, 1)) for i in range(n)}) if items else []
        years = []
        for i in picks:
            raw = fetch(items[i]["uri"])
            if raw[:4] != b"b3dm":
                row["error"] = "not b3dm"
                continue
            attrs_list = parse_b3dm(raw)["batch_table"].get("attributes") or []
            row["tiles"] += 1
            for a in attrs_list:
                if isinstance(a, str):
                    a = json.loads(a)
                row["buildings"] += 1
                y = valid_year(a.get("bldg:yearOfConstruction"))
                if y:
                    row["with_year"] += 1
                    years.append(y)
                fa = detail(a, "uro:totalFloorArea")
                if isinstance(fa, (int, float)) and fa > 0:
                    row["with_floor_area"] += 1
                if a.get("uro:buildingStructureType") or detail(a, "uro:buildingStructureType"):
                    row["with_structure"] += 1
        if years:
            row["median_year"] = statistics.median(years)
            row["min_year"] = min(years)
    except Exception as e:  # record and keep going: one broken city must not hide the others
        row["error"] = f"{type(e).__name__}: {e}"[:200]
    return row


def main() -> None:
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 3
    chosen = choose(json.loads(CATALOG.read_text())["datasets"])
    with ThreadPoolExecutor(6) as pool:
        rows = list(pool.map(lambda d: probe(d, n), chosen))
    out = HERE / "out" / "year_coverage.csv"
    with out.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    good = [r for r in rows if r["buildings"] and r["with_year"] / r["buildings"] >= 0.5]
    print(f"{len(rows)} cities, {sum(1 for r in rows if r['with_year'])} with any year, {len(good)} with >=50%")


if __name__ == "__main__":
    main()
