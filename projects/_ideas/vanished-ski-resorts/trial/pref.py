"""点の都道府県を返す。境界は jp-admin-2026-09 (アドレス・ベース・レジストリと国勢調査の小地域を加工、CC BY 4.0)。

環境変数 HF_PUBLISHED に手元の公開データの置き場を入れる。初回だけ 200 m で間引いて cache/pref.geojson に書く。
"""
import json, os
from functools import lru_cache
from pathlib import Path
from shapely.geometry import shape, Point
REPO = Path(__file__).resolve().parents[4]
C = REPO / 'tmp/.cache/vanished-ski-resorts'
_g = None


def prefs():
    global _g
    f = C / 'pref.geojson'
    if not f.exists():
        import duckdb
        c = duckdb.connect(); c.execute("LOAD spatial; SET memory_limit='4GB'")
        q = c.execute(f"select pref, ST_AsGeoJSON(ST_SimplifyPreserveTopology(geometry, 0.002)) from '{os.environ['HF_PUBLISHED']}/jp-admin-2026-09/data/prefectures.parquet'").fetchall()
        f.write_text(json.dumps(dict(type='FeatureCollection', features=[dict(type='Feature', properties=dict(pref=p), geometry=json.loads(g)) for p, g in q]), ensure_ascii=False))
    if _g is None:
        _g = [(x['properties']['pref'], shape(x['geometry'])) for x in json.loads(f.read_text())['features']]
    return _g


@lru_cache(None)
def pref_of(lat, lon):
    p = Point(lon, lat)
    return min((g.distance(p), n) for n, g in prefs())[1]
