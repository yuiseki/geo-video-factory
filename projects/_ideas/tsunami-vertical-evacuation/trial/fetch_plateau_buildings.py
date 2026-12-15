"""PLATEAU の建築物モデル (LOD1 の 3D Tiles) から、建物ごとの属性だけを取り出して parquet にする。

データ: PLATEAU データカタログ (https://api.plateauview.mlit.go.jp/datacatalog/plateau-datasets) の
  type_en=bldg, lod=1 の tileset。b3dm の batch table に、計測高さ (bldg:measuredHeight)、地上階数、
  構造種別、用途、建物の中心 (_x, _y)、地面の標高 (_zmin)、津波浸水想定の浸水深 (「津波浸水想定_<図名>_浸水深」)
  が入っている。形状 (glTF) は読まない。
方法: tileset.json を辿り、b3dm を全部取り (生の b3dm は CACHE/raw/ に保存)、batch table の JSON と
  binary を読んで 1 建物 1 行にする。津波の浸水深の列は図ごとに名前が違うので、名前が「津波浸水想定」で
  始まり「浸水深」で終わる列の最大値を tsunami_depth に、その図名を tsunami_src に入れる。
  階数 9999 や -9999 は不明として欠損にする。
使い方:
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    python3 -I fetch_plateau_buildings.py <city_code> [<city_code> ...]
  出力: CACHE/bldg/<city_code>.parquet (CACHE は REPO/tmp/.cache/tsunami-vertical-evacuation)
"""
import json
import struct
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urljoin

import pyarrow as pa
import pyarrow.parquet as pq

REPO = Path(__file__).resolve().parents[4]
CACHE = REPO / "tmp/.cache/tsunami-vertical-evacuation"
UA = "geo-video-factory research (PLATEAU attribute reader)"
CT = {"BYTE": ("b", 1), "UNSIGNED_BYTE": ("B", 1), "SHORT": ("h", 2), "UNSIGNED_SHORT": ("H", 2),
      "INT": ("i", 4), "UNSIGNED_INT": ("I", 4), "FLOAT": ("f", 4), "DOUBLE": ("d", 8)}


def fetch(url, dest=None):
    if dest is not None and dest.exists():
        return dest.read_bytes()
    for attempt in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=120) as r:
                data = r.read()
            break
        except Exception:
            if attempt == 3:
                raise
            time.sleep(3 * (attempt + 1))
    if dest is not None:
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
    return data


def leaf_uris(url):
    out = []

    def walk(node, base):
        c = node.get("content")
        if c:
            u = urljoin(base, c.get("uri") or c.get("url"))
            if u.endswith(".json"):
                walk(json.loads(fetch(u))["root"], u)
            else:
                out.append(u)
        for ch in node.get("children", []):
            walk(ch, base)

    walk(json.loads(fetch(url))["root"], url)
    return sorted(set(out))


def batch_rows(raw):
    if raw[:4] != b"b3dm":
        return []
    _, _, _, ftj, ftb, btj, btb = struct.unpack("<4sIIIIII", raw[:28])
    o = 28
    ft = json.loads(raw[o:o + ftj])
    n = ft["BATCH_LENGTH"]
    o += ftj + ftb
    bt = json.loads(raw[o:o + btj]) if btj else {}
    binary = raw[o + btj:o + btj + btb]
    cols = {}
    for k, v in bt.items():
        if isinstance(v, dict) and "byteOffset" in v:
            fmt, size = CT[v["componentType"]]
            cols[k] = list(struct.unpack_from("<%d%s" % (n, fmt), binary, v["byteOffset"]))
        elif isinstance(v, list):
            cols[k] = v
    return [{k: cols[k][i] for k in cols} for i in range(n)]


def num(v):
    try:
        f = float(v)
    except (TypeError, ValueError):
        return None
    return None if f in (9999, -9999) or f < 0 else f


def detail(attrs, key):
    for d in attrs.get("uro:BuildingDetailAttribute") or []:
        if key in d:
            return d[key]
    return None


def row_of(r):
    a = r.get("attributes") or {}
    if isinstance(a, str):
        a = json.loads(a)
    depth, src = None, None
    for k, v in r.items():
        if k.startswith("津波浸水想定") and k.endswith("浸水深") and v is not None:
            if depth is None or v > depth:
                depth, src = float(v), k
    return {
        "gml_id": r.get("gml_id"),
        "city_code": r.get("city_code"),
        "lon": r.get("_x"), "lat": r.get("_y"),
        "zmin": r.get("_zmin"), "zmax": r.get("_zmax"),
        "height": num(a.get("bldg:measuredHeight", r.get("bldg:measuredHeight"))),
        "storeys": num(a.get("bldg:storeysAboveGround")),
        "usage": a.get("bldg:usage"),
        "structure": detail(a, "uro:buildingStructureType"),
        "fireproof": detail(a, "uro:fireproofStructureType"),
        "floor_area": num(detail(a, "uro:totalFloorArea")),
        "footprint": num(detail(a, "uro:buildingFootprintArea")),
        "year_built": num(a.get("bldg:yearOfConstruction")),
        "tsunami_depth": depth,
        "tsunami_src": src,
    }


def main():
    catalog = json.loads((CACHE / "catalog/datasets.json").read_text())["datasets"]
    for code in sys.argv[1:]:
        sets = [d for d in catalog if d["city_code"] == code and d["type_en"] == "bldg" and d["lod"] == "1"]
        if not sets:
            print(code, "no LOD1 bldg")
            continue
        rows = []
        for d in sets:
            uris = leaf_uris(d["url"])
            print(code, d["name"], len(uris), "tiles", flush=True)
            def get(u):
                key = u.split("/assets/", 1)[1].replace("/", "_")
                return batch_rows(fetch(u, CACHE / "raw" / code / key))
            with ThreadPoolExecutor(4) as ex:
                for rs in ex.map(get, uris):
                    rows.extend(row_of(r) for r in rs)
        out = CACHE / "bldg" / f"{code}.parquet"
        out.parent.mkdir(parents=True, exist_ok=True)
        pq.write_table(pa.Table.from_pylist(rows), out)
        print(code, len(rows), "buildings ->", out, flush=True)


if __name__ == "__main__":
    main()
