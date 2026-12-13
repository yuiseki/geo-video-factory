"""Thumbnail backgrounds for the release: six views of all 23 wards that give away no answer.

No town names, no winning chain, no ranking: the chain colours are not used, the stores are one colour, and the
3D mesh has no labels. Each thumbnail is a one-shot JSON in work/thumbs/ (and its GeoJSON), rendered still by
render.sh at STILL seconds; compose.mjs puts the words on. Run from the project directory with duckdb:
  uv run -q --with 'duckdb>=1.5.5' python -I thumbnails/release/make_shots.py
"""
import json, sys
from pathlib import Path

P = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(P / 'chapters'))
from common import ACCENT, CELLS, db, to4326, ward_parts  # noqa: E402

OUT = P / 'work' / 'thumbs'
STILL = 1.9  # seconds into each 2-second shot
WARDS_RIGHT = [139.545, 35.69]  # at zoom 10.85: the wards from about x=1000 to 1820 of 1920  # the 23 wards on the right two thirds, the words on the left
cam = lambda center, zoom, pitch=0, bearing=0: {'center': center, 'zoom': zoom, 'pitch': pitch, 'bearing': bearing}


def cells(extrude=True):
    o = {k: v for k, v in CELLS.items() if k not in ('legend', 'rise')}
    o['extrude'] = extrude
    return o


def fc(rows):
    return {'type': 'FeatureCollection', 'features': [
        {'type': 'Feature', 'properties': {'n': 1}, 'geometry': json.loads(g)} for (g,) in rows]}


def write_geojson(name, rows):
    path = OUT / f'{name}.geojson'
    json.dump(fc(rows), open(path, 'w'), separators=(',', ':'))
    return str(path.relative_to(P))


def one_colour(src, color, opacity, outline=None, width=0):
    # two equal steps: a step expression with one break is invalid and stops the page
    return {'type': 'choropleth', 'src': src, 'property': 'n', 'breaks': [0, 1], 'colors': [color, color], 'opacity': opacity,
            'outline': outline or color, 'outlineWidth': width}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    wards = "(select ST_Union_Agg(ST_Transform(g,'EPSG:4326','EPSG:6677')) u from cho)"
    stores = db().sql(f"""select ST_AsGeoJSON({to4326('ST_Buffer(s.g, 110, 3)')}) from st5 s, {wards} w
      where ST_Intersects(s.g, w.u)""").fetchall()
    reaches = db().sql(f"""select ST_AsGeoJSON({to4326('ST_SimplifyPreserveTopology(g, 15)')}) from iso
      where hash(key) % 9 = 0""").fetchall()
    print(f'{len(stores)} stores in the 23 wards, {len(reaches)} walking reaches drawn')
    st_src = write_geojson('stores', stores)
    points = db().sql(f"""select ST_AsGeoJSON({to4326('s.g')}) from st5 s, {wards} w where ST_Intersects(s.g, w.u)""").fetchall()
    pt_src = write_geojson('store-points', points)
    re_src = write_geojson('reaches', reaches)

    seen, outline, marks = set(), [], []
    for w, ring_, (x, y) in ward_parts():
        outline.append({'type': 'polygon', 'coords': ring_, 'fill': '#ffffff', 'fillOpacity': 0.06,
                        'outline': '#ffffff', 'width': 3})
        if w not in seen:  # one "？" per ward, on its biggest part
            seen.add(w)
            marks.append({'type': 'label', 'at': [x, y], 'text': '？', 'style': 'tag', 'color': '#ffffff'})

    shots = {
        # the opening's last view: the raised wards, the peaks without names
        'w1-raised-question': (cam([139.725, 35.70], 11.2, 60, -10), 0.0, [cells()]),
        # the same mesh from the west, low: the plains in front, the peaks behind
        'w2-raised-from-west': (cam([139.70, 35.70], 11.4, 72, 75), 0.0, [cells()]),
        # the mesh flat, seen from above
        'w3-flat-mesh': (cam(WARDS_RIGHT, 10.85), 0.3, [cells(False)]),
        # every store of the five chains, in the accent yellow (one colour: no chain is told apart)
        'w4-every-store': (cam(WARDS_RIGHT, 10.85), 0.15, [one_colour(st_src, ACCENT, 0.95)]),
        # the same stores as a heat map, in the same yellow
        'w4b-store-heat': (cam(WARDS_RIGHT, 10.85), 0.15, [{'type': 'heatmap', 'src': pt_src, 'radius': 8, 'intensity': 1.2,
            'opacity': 0.95, 'colors': [[0, 'rgba(255,210,63,0)'], [0.2, 'rgba(255,210,63,0.6)'], [0.5, ACCENT], [1, '#ffb000']]}]),
        # the 23 wards, each with a question mark, no chain colours
        'w5-wards-question': (cam(WARDS_RIGHT, 10.85), 0.45, outline + marks),
        # one in nine of the 8,210 walking reaches, overlapping
        'w6-walking-reaches': (cam(WARDS_RIGHT, 10.85), 0.45, [one_colour(re_src, '#7cc4c9', 0.22, '#e6fbfd', 2)]),
    }
    base = json.load(open(P / 'trial' / 'shots' / 'opening.json', encoding='utf-8'))
    for k in ('credits', 'voices', 'tts', 'shots'):
        base.pop(k, None)
    for name, (c, tint, overlays) in shots.items():
        shot = {'duration': 2.0, 'from': c, 'to': c, 'overlays': overlays}
        if tint:
            shot['tint'] = tint
        doc = dict(base, creditBar=False, subtitles=False, shots=[shot])
        json.dump(doc, open(OUT / f'{name}.json', 'w', encoding='utf-8'), ensure_ascii=False)
        print(name, len(overlays))


if __name__ == '__main__':
    main()
