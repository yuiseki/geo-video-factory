"""駅データ.jp の無料版に入っていない駅を、国土数値情報 鉄道 (N02、2025 年度、CC BY 4.0) から拾う。

無料版 (2026-07-31) は新幹線だけの駅などを含まない。N02 の駅のうち、次のどちらかを拾う。
  - 新幹線の駅で、同じ名前の営業中の駅が 2 km 以内に無い物 (名前だけで照合すると、東海道新幹線の新富士が釧路の新富士に当たって漏れる)
  - ほかの駅で、営業中の駅が 500 m 以内に無く、同じ名前の駅も 2 km 以内に無い物
N02 の基準日 (2025-12-31) のあとに廃止された留萌本線と、線路が BRT に替わった日田彦山線の区間は、駅に数えない。
2026-03-14 に廃止された函館線の仁山と二股も数えない (駅データ.jp の close_ymd)。
ケーブルカーは、駅データ.jp にある 5 路線のほかは足さない (足しても、駅の無い市町村の数は変わらない)。

使い方 (リポジトリの根で。N02-25_GML.zip は tmp/.cache/lost-rail-cities/n02 に展開しておく):
  systemd-run --user --scope -q -p MemoryMax=4G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    env HF_DATA=<データの置き場> uv run --no-project --with pyarrow --with pandas --with 'numpy<2' --with shapely python <このファイル>
書く物: trial/missing_stations.csv (駅名、会社、路線、経度、緯度、いちばん近い営業中の駅までの km)
"""
import csv
import json
import os
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq
import shapely
from shapely.geometry import shape

HERE = Path(__file__).resolve().parent
ROOT = next(p for p in HERE.parents if (p / 'AGENTS.md').exists())
N02 = ROOT / 'tmp/.cache/lost-rail-cities/n02/N02-25_GML/UTF-8/N02-25_Station.geojson'
EKI = Path(os.environ['HF_DATA']) / 'ekidata-jp/data/parquet/2026-10-05/station.2026-07-31.parquet'
LIMIT_KM = 0.5
CLOSED = {'留萌線', '日田彦山線'}
CLOSED_STATIONS = {'仁山', '二股'}
CABLE = {'13', '14', '24'}  # N02_001 (鉄道区分)。鋼索鉄道など


def dist(lon, lat, st):
    lo, la, a, b = np.radians(lon), np.radians(lat), np.radians(st.lon.to_numpy(float)), np.radians(st.lat.to_numpy(float))
    h = np.sin((b - la) / 2) ** 2 + np.cos(la) * np.cos(b) * np.sin((a - lo) / 2) ** 2
    return 2 * 6371.0 * np.arcsin(np.sqrt(h))


def main():
    st = pq.read_table(EKI, columns=['station_name', 'lon', 'lat', 'e_status']).to_pandas()
    live = st[st.e_status == 0]
    found, dropped = {}, {}
    for f in json.loads(N02.read_text(encoding='utf-8'))['features']:
        p, g = f['properties'], shape(f['geometry'])
        c = g.interpolate(0.5, normalized=True) if g.geom_type == 'LineString' else g.representative_point()
        ds = dist(c.x, c.y, live)
        d = ds.min()
        if p['N02_001'] in CABLE or p['N02_005'] in set(live.station_name[ds <= 2]) or (d <= LIMIT_KM and p['N02_002'] != '1'):
            continue
        row = (p['N02_005'], p['N02_004'], p['N02_003'], round(c.x, 6), round(c.y, 6), round(float(d), 2))
        (dropped if p['N02_003'] in CLOSED or p['N02_005'] in CLOSED_STATIONS else found).setdefault((row[0], row[1]), row)
    rows = sorted(found.values(), key=lambda r: (r[1], r[2], r[4]))
    with open(HERE / 'missing_stations.csv', 'w', encoding='utf-8', newline='') as o:
        w = csv.writer(o, lineterminator='\n')
        w.writerow(['name', 'operator', 'line', 'lon', 'lat', 'nearest_live_km'])
        w.writerows(rows)
    print(len(rows), '駅')
    for r in rows:
        print(*r)
    print('数えない', [(r[0], r[2], r[5]) for r in dropped.values()])


if __name__ == '__main__':
    main()
