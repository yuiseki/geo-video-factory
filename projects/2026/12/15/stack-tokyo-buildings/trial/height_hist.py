"""How the heights of the 23 wards' buildings are spread, metre by metre: is there a step at 31 m (the old 100-shaku
limit, still the line for emergency lifts) or at 10 m and 12 m (the low-rise residential zones)?

    python3 height_hist.py     # writes height_hist_2025.json; reads <repo>/tmp/.cache/plateau-heights/2025/*.csv
"""
import csv
import json
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = next(p for p in HERE.parents if (p / "packages" / "pipeline").is_dir())
CACHE = REPO / "tmp" / ".cache" / "plateau-heights" / "2025"

hist, storeys, tall = Counter(), Counter(), []
for p in sorted(CACHE.glob("131*.csv")):
    with p.open() as f:
        for r in csv.DictReader(f):
            try:
                h = float(r["height_m"])
            except ValueError:
                continue
            if not 0 < h < 700:
                continue
            hist[int(h)] += 1
            try:
                storeys[int(float(r["storeys_above"]))] += 1
            except ValueError:
                pass
            if h >= 100:
                tall.append(h)
out = {"per_metre": {k: hist[k] for k in range(0, 120)},
       "storeys": {k: storeys[k] for k in sorted(storeys) if k < 80},
       "at_least_100m": len(tall), "at_least_100m_km": round(sum(tall) / 1000, 1),
       "at_least_150m": sum(h >= 150 for h in tall), "at_least_200m": sum(h >= 200 for h in tall)}
(HERE / "height_hist_2025.json").write_text(json.dumps(out, ensure_ascii=False, indent=1))
for k in range(5, 45):
    print(k, hist[k], "#" * (hist[k] // 4000))
print({k: v for k, v in out.items() if k.startswith("at")})
