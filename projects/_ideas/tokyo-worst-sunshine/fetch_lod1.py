"""Fetch every PLATEAU LOD1 (2025) building tile over the 23 wards into the shared raw cache (tmp/.cache/plateau-raw).

python fetch_lod1.py <items.json out>
Writes the list of leaf tiles (uri, region) to items.json, then downloads each tile once. Prints `== done ==`."""
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "packages/pipeline"))

from plateau_pp import plateau_3d as p  # noqa: E402

TILESET = "https://api.plateauview.mlit.go.jp/datacatalog/3dtiles/13-bldg-lod1-2025/tileset.json"
BBOX = [139.56, 35.52, 139.92, 35.82]   # the 23 wards with a margin


def main(out):
    fetch = p._cached_fetcher(None, None)
    items = p._leaf_items(TILESET, BBOX, fetch)
    Path(out).write_text(json.dumps({"tileset": TILESET, "bbox": BBOX, "items": items}) + "\n")
    print("tiles", len(items), flush=True)
    done = 0
    total = 0
    with ThreadPoolExecutor(max_workers=4) as pool:
        for raw in pool.map(lambda it: fetch(it["uri"]), items):
            done += 1
            total += len(raw)
            if done % 200 == 0:
                print(done, "/", len(items), f"{total / 1e6:.0f} MB", flush=True)
    print("bytes", total)
    print("== done ==")


if __name__ == "__main__":
    main(sys.argv[1])
