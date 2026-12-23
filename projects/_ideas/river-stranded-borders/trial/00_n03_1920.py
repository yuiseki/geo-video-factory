"""国土数値情報 行政区域 1920 年 (大正 9 年) の 47 個の zip を、市町村ごとに溶かして 1 つの parquet にする。

再現の手順:
  - https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-N03-2015.html から N03-200101_{01..47}_GML.zip を取り、
    <キャッシュ>/n03/ に置く (使用許諾条件は「商用可」)。
  - systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=250% -- \
      python3 -I 00_n03_1920.py <キャッシュのフォルダ>
"""
import sys
import pathlib
import collections
import geopandas as gpd
import pyarrow as pa
import pyarrow.parquet as pq
import shapely

C = pathlib.Path(sys.argv[1])
rows = []
for i in range(1, 48):
    z = C / f"n03/N03-200101_{i:02d}_GML.zip"
    import zipfile
    shp = [n for n in zipfile.ZipFile(z).namelist() if n.endswith(".shp")][0]
    d = gpd.read_file(f"zip://{z}!{shp}", encoding="cp932")
    if i == 1:
        print(d.columns.tolist(), d.iloc[0].tolist()[:8], shp)
    g = collections.defaultdict(list)
    for r in d.itertuples():
        g[(r.N03_001, r.N03_003, r.N03_004, r.N03_007)].append(r.geometry)
    for (p, gun, n, code), v in g.items():
        rows.append(dict(code=str(code), pref=p, name=(gun or "") + (n or ""),
                         wkb=shapely.to_wkb(shapely.union_all(shapely.make_valid(v)))))
pq.write_table(pa.Table.from_pylist(rows), C / "n03_1920.parquet")
print(len(rows))
