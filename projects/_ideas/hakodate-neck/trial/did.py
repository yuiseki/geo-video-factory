"""函館の人口集中地区 (DID) は 1960 年から 2020 年でどれだけ広がり、形の重心はどこへ動いたか。

データ: 国土数値情報 人口集中地区 (A16) 北海道 1960、1970、1980、1990、2000、2020 年
        (https://nlftp.mlit.go.jp/ksj/gml/datalist/KsjTmplt-A16-v2_3.html、2020 は KsjTmplt-A16-2020.html)。
        zip は REPO/tmp/.cache/hakodate-neck/ksj_did/ に置き、年ごとのフォルダに展開してある。
方法: 函館市と亀田町 (1973 年に函館市へ合併) の DID のうち、函館山から函館の市街地の範囲
      (東経 140.68〜140.85、北緯 41.74〜41.86) に入るものを合わせ、面積 (km²、属性の値と図形の両方)、
      人口 (属性)、図形の重心 (面積で重みづけ) と、函館山の山頂からの距離、1960 年の重心からの移動を出す。
使い方 (REPO で):
  systemd-run --user --scope -q -p MemoryMax=5G -p MemorySwapMax=0 -p CPUQuota=200% -- \
    uv run --no-project --with pyshp --with shapely python -I projects/_ideas/hakodate-neck/trial/did.py
出力: trial/out/did.json
"""
import glob, json, math
from pathlib import Path
import shapefile
from shapely.geometry import shape, box
from shapely.ops import unary_union, transform

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[3]
LAT0 = 41.78; MX = math.cos(math.radians(LAT0)) * 111320.0; MY = 110950.0
SUMMIT = (140.7044, 41.7590)
B = box(140.68, 41.74, 140.85, 41.86)

def main():
    out = {}; c0 = None
    for y in ('60', '70', '80', '90', '00', '20'):
        f = glob.glob(str(REPO / f'tmp/.cache/hakodate-neck/ksj_did/{y}/*.shp'))[0]
        enc = 'utf-8' if y == '20' else 'cp932'  # 2020 年だけ UTF-8
        r = shapefile.Reader(f, encoding=enc, encodingErrors='replace')
        geoms = []; pop = 0; area_attr = 0.0; seen = set()  # 2000 年は 1 つの DID が部分ごとに同じ属性で並ぶ
        for sr in r.shapeRecords():
            rec = list(sr.record)
            if rec[2] not in ('函館市', '亀田町'): continue
            g = shape(sr.shape.__geo_interface__)
            if not g.intersects(B): continue
            geoms.append(g)
            if rec[0] in seen: continue
            seen.add(rec[0]); pop += int(rec[4]); area_attr += float(rec[5])
        u = unary_union(geoms)
        m = transform(lambda x, yy, z=None: ((x - SUMMIT[0]) * MX, (yy - SUMMIT[1]) * MY), u)
        c = u.centroid
        if c0 is None: c0 = (c.x, c.y)
        year = 1900 + int(y) if int(y) > 50 else 2000 + int(y)
        out[year] = {'pop': pop, 'area_km2_attr': round(area_attr, 2), 'area_km2_geom': round(m.area / 1e6, 2),
                     'density_per_km2': round(pop / area_attr), 'centroid': [round(c.x, 5), round(c.y, 5)],
                     'centroid_from_summit_km': round(math.hypot((c.x - SUMMIT[0]) * MX, (c.y - SUMMIT[1]) * MY) / 1000, 2),
                     'shift_from_1960_km': round(math.hypot((c.x - c0[0]) * MX, (c.y - c0[1]) * MY) / 1000, 2),
                     'northmost_lat': round(u.bounds[3], 4), 'eastmost_lon': round(u.bounds[2], 4)}
    print(json.dumps(out, ensure_ascii=False, indent=1))
    json.dump(out, open(HERE / 'out/did.json', 'w'), ensure_ascii=False, indent=1)

if __name__ == '__main__':
    main()
