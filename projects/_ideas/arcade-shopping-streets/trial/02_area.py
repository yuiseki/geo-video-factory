"""01 の候補 (50 m 以上、店が 3 つ以上か名前つき) の周り 60 m の範囲を作る。osmium extract に渡す。
続けて: osmium extract -p area.geojson -s simple japan-260831.osm.pbf -o near.osm.pbf
        osmium tags-filter -o near-hw.osm.pbf near.osm.pbf w/highway w/railway=tram,rail
        osmium export near-hw.osm.pbf -f geojsonseq -x print_record_separator=false --add-unique-id=type_id -o near-hw.geojsonl
"""
from pathlib import Path
import geopandas as gpd, json
from shapely.geometry import mapping
C = Path(__file__).resolve().parents[4] / "tmp/.cache/arcade-shopping-streets"
c = gpd.read_parquet(C / "osm_clusters.parquet")
k = c[(c.len >= 50) & ((c.shops >= 3) | (c.name != ""))]
g = k.geometry.buffer(0.0006).union_all().simplify(0.0001)
json.dump({"type": "FeatureCollection", "features": [{"type": "Feature", "properties": {}, "geometry": mapping(g)}]}, open(C / "area.geojson", "w"))
print(len(k), len(g.geoms))
