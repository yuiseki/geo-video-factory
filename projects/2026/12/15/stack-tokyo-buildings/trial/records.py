"""One row per building: PLATEAU keeps a large or joined building as several parts, one row each, and repeats the
survey record's roof area, storeys and use on every part. Parts with the same (roof-area string, storeys, use)
within 300 m are one record; the record's height is its tallest part's (the owner's decision, 2026-12-15:
the video stacks 1.87 million buildings, 17,137 km, not the 1.96 million parts, 17,755 km).
The grouping is the one in projects/2026/12/16/tokyo-flat-or-tall/trial/floor_area.py (read_ward).

    python3 records.py    # writes records_summary_2025.json: every number the script says, from records
"""
import csv
import json
import math
from collections import defaultdict
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
REPO = next(p for p in HERE.parents if (p / "packages" / "pipeline").is_dir())
CACHE = REPO / "tmp" / ".cache" / "plateau-heights" / "2025"


def num(s):
    try:
        v = float(s)
        return v if math.isfinite(v) else None
    except (TypeError, ValueError):
        return None


def read_records(path):
    """Records of one ward: dicts with height (None when no part has one), area, usage, city_code, parts, lon, lat."""
    groups, out = defaultdict(list), []
    with open(path, encoding="utf-8") as f:
        for r in csv.DictReader(f):
            x, y = num(r["lon"]), num(r["lat"])
            if x is None or y is None:
                continue
            h = num(r["height_m"])
            rec = {"height": h if h is not None and 0 < h < 700 else None, "area": num(r["roof_area_m2"]),
                   "usage": r["usage"], "city_code": r["city_code"], "parts": 1, "lon": x, "lat": y}
            if rec["area"] is None or not 0 < rec["area"] < 1e6:
                out.append(rec)
                continue
            groups[(r["roof_area_m2"], r["storeys_above"], r["usage"])].append(rec)
    for rows in groups.values():
        kept = []
        for r in rows:
            for k in kept:
                if math.hypot((r["lon"] - k["lon"]) * 90.4, (r["lat"] - k["lat"]) * 111.0) <= 0.3:
                    k["parts"] += 1
                    if r["height"] is not None and (k["height"] is None or r["height"] > k["height"]):
                        k["height"] = r["height"]
                    break
            else:
                kept.append(r)
        out += kept
    return out


def all_records():
    recs = []
    for p in sorted(CACHE.glob("131*.csv")):
        recs += read_records(p)
    return recs


USES = ["住宅", "共同住宅", "店舗等併用住宅", "業務施設", "その他"]


def arrays():
    """The records with a height as arrays h, a (roof area, 1..1e6), lon, lat, u (index into USES), in file order.
    Cached in trial/out/records_2025.npz. The tower's order is permutation(seed 1) of these."""
    npz = HERE / "out" / "records_2025.npz"
    if not npz.exists():
        recs = [r for r in all_records() if r["height"] is not None]
        npz.parent.mkdir(parents=True, exist_ok=True)
        np.savez(npz, h=np.array([r["height"] for r in recs], np.float32),
                 a=np.array([min(max(r["area"] or 60.0, 1.0), 1e6) for r in recs], np.float32),
                 lon=np.array([r["lon"] for r in recs], np.float32), lat=np.array([r["lat"] for r in recs], np.float32),
                 u=np.array([USES.index(r["usage"]) if r["usage"] in USES[:4] else 4 for r in recs], np.int8))
    z = np.load(npz)
    return {k: z[k] for k in z.files}


def main():
    recs = all_records()
    hrec = [r for r in recs if r["height"] is not None]
    h = np.array([r["height"] for r in hrec])
    km = h.sum() / 1000
    s = {"records": len(recs), "records_with_height": len(hrec), "records_without_height": len(recs) - len(hrec),
         "parts_merged_records": sum(r["parts"] > 1 for r in recs), "total_km": round(km, 1),
         "mean_m": round(float(h.mean()), 2)}
    top = np.cumsum(h[np.random.default_rng(1).permutation(len(h))])
    reach = lambda m: int(np.searchsorted(top, m) + 1) if top[-1] >= m else None
    s["seed1"] = {"karman_100km": reach(100e3), "iss_400km": reach(400e3), "earth_diameter": reach(12_742e3),
                  "gps_20200km": reach(20_200e3)}
    s["seed_spread_karman"] = sorted(int(np.searchsorted(np.cumsum(h[np.random.default_rng(k).permutation(len(h))]),
                                                         100e3) + 1) for k in range(1, 11))
    band = np.floor(h).astype(int)
    s["per_metre"] = {str(m): int((band == m).sum()) for m in range(0, 40)}
    s["commonest_metre"] = int(np.bincount(band).argmax())
    s["max_m"] = float(h.max())
    for t in (100, 150, 200):
        s[f"ge{t}"] = {"n": int((h >= t).sum()), "km": round(float(h[h >= t].sum()) / 1000, 1)}
    s["lt10"] = {"n": int((h < 10).sum()), "km": round(float(h[h < 10].sum()) / 1000, 1),
                 "share": round(float(h[h < 10].sum()) / 1000 / km, 4)}
    hs = np.sort(h)[::-1]
    s["half_from_tallest_n"] = int(np.searchsorted(np.cumsum(hs), h.sum() / 2) + 1)
    use = defaultdict(float)
    for r in hrec:
        use[r["usage"] or "不明"] += r["height"] / 1000
    s["use_km"] = {k: round(v, 1) for k, v in sorted(use.items(), key=lambda kv: -kv[1])}
    s["use_share"] = {k: round(v / km, 4) for k, v in s["use_km"].items()}
    ward = defaultdict(lambda: [0, 0.0])
    for r in hrec:
        ward[r["city_code"]][0] += 1
        ward[r["city_code"]][1] += r["height"] / 1000
    s["wards"] = {k: {"n": v[0], "km": round(v[1], 1)} for k, v in sorted(ward.items(), key=lambda kv: -kv[1][1])}
    (HERE / "records_summary_2025.json").write_text(json.dumps(s, ensure_ascii=False, indent=1))
    print(json.dumps({k: v for k, v in s.items() if k not in ("per_metre", "wards")}, ensure_ascii=False))
    print({k: s["per_metre"][str(k)] for k in (6, 7, 8, 9, 10, 11, 30, 31, 32)})
    print(s["wards"])


if __name__ == "__main__":
    main()
