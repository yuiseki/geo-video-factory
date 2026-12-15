"""陸繋砂州の上の町を、くびれのいちばん細い所から半径 1 km に住む人の数で比べる (目安)。

データ: 国勢調査 2020 の 250 m メッシュ (T001102、JGD2000)。
方法: 各地点 (くびれの細い所の目安の点) から、メッシュの中心までの距離が 1 km 以内のメッシュの人口を足す。
      地点は地図で目で選んだ目安で、砂州の範囲を測ったものではない。海のメッシュには人がいないので、
      細い砂州ほど半径 1 km の円の多くは海になる。
使い方 (REPO で):
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with 'duckdb>=1.5.5' python -I projects/_ideas/hakodate-neck/trial/compare_tombolo.py
出力: trial/out/compare_tombolo.json
"""
import json, math
from pathlib import Path
import duckdb

HERE = Path(__file__).resolve().parent
PUB = '/sata_hdd_24tb/hf_data/__published/estat-census-mesh-250m-2020/data/parquet/T001102.parquet'
SITES = {
    '函館 (くびれの最も細い所、neck_width.py)': (140.7224, 41.7640),
    '函館 (函館駅前)': (140.7266, 41.7737),
    '串本 (潮岬の砂州、串本駅)': (135.7811, 33.4727),
    '志賀島への砂州 (海の中道駅)': (130.3600, 33.6620),
    '江の島への砂州 (片瀬江ノ島駅の南)': (139.4810, 35.3050),
}

def center(code):
    code = str(code); c8 = int(code[:8])
    p = c8 // 1000000; u = c8 // 10000 % 100; q = c8 // 1000 % 10; r = c8 // 100 % 10; s = c8 // 10 % 10; t = c8 % 10
    lat = p / 1.5 + q / 12 + s / 120; lon = u + 100 + r / 8 + t / 80
    dlat, dlon = 1 / 120, 1 / 80
    for ch in code[8:]:
        k = int(ch); dlat /= 2; dlon /= 2
        if k in (3, 4): lat += dlat
        if k in (2, 4): lon += dlon
    return lon + dlon / 2, lat + dlat / 2

def main():
    con = duckdb.connect(); out = {}
    for name, (lon, lat) in SITES.items():
        p = int(lat * 1.5); u = int(lon) - 100
        rows = con.execute(f"select KEY_CODE, T001102001 from '{PUB}' where KEY_CODE like '{p}{u}%'").fetchall()
        tot = 0
        for code, v in rows:
            if v in (None, '*'): continue
            x, y = center(code)
            d = math.hypot((x - lon) * 111320 * math.cos(math.radians(lat)), (y - lat) * 110950)
            if d <= 1000: tot += int(v)
        out[name] = tot
    print(json.dumps(out, ensure_ascii=False, indent=1))
    json.dump(out, open(HERE / 'out/compare_tombolo.json', 'w'), ensure_ascii=False, indent=1)

if __name__ == '__main__':
    main()
