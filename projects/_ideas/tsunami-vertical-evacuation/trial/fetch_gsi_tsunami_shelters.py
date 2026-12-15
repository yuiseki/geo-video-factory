"""国土地理院の指定緊急避難場所 (津波) の点を、市町村の範囲で取る。

データ: 地理院タイル「指定緊急避難場所 (津波)」skhb05 の GeoJSON タイル
  https://cyberjapandata.gsi.go.jp/xyz/skhb05/10/{x}/{y}.geojson (ズーム 10 だけ。properties に name, address,
  disaster5=1)。市町村が指定し国土地理院に届けたもの。津波避難ビル、津波避難タワー、高台の広場が混ざる。
  名前から種類を推定する (ビル・マンション・ホテル・学校の校舎などの建物か、タワーか、それ以外か)。
方法: 市町村の境界 (jp-admin-2026-09 municipalities.parquet) の bbox に掛かる z10 タイルを取り (1 秒間隔、
  CACHE/gsi_skhb05/ に保存)、住所が市町村名を含む点だけ残す。
使い方:
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with 'duckdb>=1.5.5' python -I fetch_gsi_tsunami_shelters.py 22212 22424 ...
  出力: CACHE/shelters/<city_code>.json
"""
import json
import math
import sys
import time
import urllib.request
from pathlib import Path

import duckdb

REPO = Path(__file__).resolve().parents[4]
CACHE = REPO / "tmp/.cache/tsunami-vertical-evacuation"
ADMIN = "/sata_hdd_24tb/hf_data/__published/jp-admin-2026-09/data/municipalities.parquet"


def tile(lon, lat, z=10):
    n = 2 ** z
    x = int((lon + 180) / 360 * n)
    r = math.radians(lat)
    y = int((1 - math.log(math.tan(r) + 1 / math.cos(r)) / math.pi) / 2 * n)
    return x, y


def get(x, y):
    p = CACHE / "gsi_skhb05" / f"{x}_{y}.geojson"
    if not p.exists():
        p.parent.mkdir(parents=True, exist_ok=True)
        url = f"https://cyberjapandata.gsi.go.jp/xyz/skhb05/10/{x}/{y}.geojson"
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "geo-video-factory research"}), timeout=60) as r:
                p.write_bytes(r.read())
        except urllib.error.HTTPError as e:
            if e.code == 404:
                p.write_text('{"type":"FeatureCollection","features":[]}')
            else:
                raise
        time.sleep(1)
    return json.loads(p.read_text())["features"]


def kind(name):
    n = name or ""
    if "タワー" in n or "避難台" in n or "命山" in n or "築山" in n or "マウンド" in n:
        return "tower_or_mound"
    keys = ["ビル", "マンション", "ハイツ", "コーポ", "ホテル", "旅館", "病院", "庁舎", "校舎", "会館", "センター",
            "アパート", "社宅", "住宅", "団地", "館", "棟", "屋上", "体育館", "学校", "中学", "小学", "高校", "高等学校",
            "大学", "幼稚園", "保育", "こども園", "店", "工場", "株式会社", "（株）", "㈱", "事務所", "寮", "荘", "レジデンス", "パレス"]
    return "building" if any(k in n for k in keys) else "other"


def main():
    con = duckdb.connect()
    for code in sys.argv[1:]:
        row = con.execute(f"""select pref, city, bbox.xmin, bbox.ymin, bbox.xmax, bbox.ymax from '{ADMIN}'
                   where code5 = '{code}' and ward is null""").fetchall()
        if not row:
            print(code, "no boundary")
            continue
        pref, city, w, s, e, n = row[0]
        if w is None:
            print(code, "no boundary")
            continue
        x0, y0 = tile(w, n)
        x1, y1 = tile(e, s)
        feats = []
        for x in range(x0, x1 + 1):
            for y in range(y0, y1 + 1):
                feats += get(x, y)
        mine = [f for f in feats if city and city in (f["properties"].get("address") or "")]
        out = [{"name": f["properties"].get("name"), "address": f["properties"].get("address"),
                "lon": f["geometry"]["coordinates"][0], "lat": f["geometry"]["coordinates"][1],
                "kind": kind(f["properties"].get("name"))} for f in mine]
        p = CACHE / "shelters" / f"{code}.json"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(json.dumps(out, ensure_ascii=False, indent=0))
        ks = {}
        for o in out:
            ks[o["kind"]] = ks.get(o["kind"], 0) + 1
        print(code, pref, city, len(out), ks, flush=True)


if __name__ == "__main__":
    main()
