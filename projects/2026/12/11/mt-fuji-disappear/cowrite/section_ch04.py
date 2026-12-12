"""Chapter 4 (script v0.7): Tokyo is full of "Fuji" names. One shot file and its voice track.

    python cowrite/section_ch04.py [name]    # shots/<name>.json and out/<name>/<name>_voice.wav (default ch04)

Made like section_ch01.py: each cut names its narration fragments (work/narration-v0.7) and lasts as long as they do.
The dots are OSM features in Tokyo whose name contains 富士見 (work/osm-fuji-names.json, made by
analysis/osm_fuji_names.py; shop and company names left out), drawn as small hexagons through the choropleth overlay
so that each kind can pop in on its own clock: 富士見通り, 富士見町, 富士見台, 富士見橋, 富士見公園 as the narration
names them (the fragment is split by its characters), then all the rest. The last cut lights the Fuji mounds and
Sengen shrines (names with 富士塚 or 浅間, or a Fuji-named shrine), which cluster in the eastern lowland.

Colours: light blue (#4cc9f0) is a 富士見 name (as in ch6-9), yellow-green (#9dff3d) a Fuji mound or Sengen shrine; orange is the counter style.
"""
import hashlib
import importlib.util
import json
import math
import struct
import sys
from pathlib import Path

P = Path(__file__).resolve().parents[1]
HAKONE = P.parents[2] / '11/24/tokaido-hakone-video/cowrite/section_builder.py'
spec_ = importlib.util.spec_from_file_location('section_builder', HAKONE)
sb = importlib.util.module_from_spec(spec_)
spec_.loader.exec_module(sb)
sb.ROOT = P
sb.NARR = P / 'work' / 'narration-v0.7'

IRA = 'イラスト：いらすとや'
TEAL = '#4cc9f0'
PINK = '#9dff3d'
SPLIT_LON = 139.7

ALL = json.loads((P / 'work' / 'osm-fuji-names.json').read_text())
FUJIMI = [x for x in ALL if '富士見' in x['name'] and x['kind'] != 'chain' and x['lat'] > 35.4]
KINDS = ['富士見通', '富士見町', '富士見台', '富士見橋', '富士見公園']


def kind_of(x):
    return next((k for k in KINDS if k in x['name']), None)


def is_mound(x):
    n = x['name']
    if x['lat'] < 35.4 or '交番' in n or '教会' in n:
        return False
    return '富士塚' in n or '浅間' in n or (x['kind'] == 'shrine_or_mound' and '富士' in n and '神社' in n)


_seen = set()
MOUNDS = []
for x in ALL:
    key = (x['name'], round(x['lon'], 3), round(x['lat'], 3))
    if is_mound(x) and key not in _seen:
        _seen.add(key)
        MOUNDS.append(x)

WEST = sum(x['lon'] < SPLIT_LON for x in FUJIMI)
WEST_PCT = round(100 * WEST / len(FUJIMI))


def hexagons(points, r=520.0):
    feats = []
    for x in points:
        lon, lat = x['lon'], x['lat']
        dlat = r / 111320.0
        dlon = r / (111320.0 * math.cos(math.radians(lat)))
        ring = [[lon + dlon * math.cos(math.radians(a)), lat + dlat * math.sin(math.radians(a))] for a in range(0, 361, 60)]
        feats.append({'type': 'Feature', 'properties': {'v': 1}, 'geometry': {'type': 'Polygon', 'coordinates': [ring]}})
    return {'type': 'FeatureCollection', 'features': feats}


def dots(points, color, show=None, fade=0.05, opacity=0.95):
    # the hexagons go to a file under work/ (made again by this script), so the shot file stays small
    data = json.dumps(hexagons(points))
    src = f'work/ch04-dots/{hashlib.md5(data.encode()).hexdigest()[:12]}.geojson'
    (P / src).parent.mkdir(parents=True, exist_ok=True)
    (P / src).write_text(data)
    o = {'type': 'choropleth', 'src': src, 'property': 'v', 'breaks': [0, 2], 'colors': [color, color],
         'opacity': opacity, 'outline': '#ffffff', 'outlineWidth': 1.5, 'legend': False, 'fade': fade}
    if show:
        o['show'] = show
    return o


def tag(xy, text, show=None, color=None):
    o = {'type': 'label', 'screen': list(xy), 'text': text, 'style': 'tag', 'fade': 0.12}
    if show:
        o['show'] = show
    if color:
        o['color'] = color
    return o


def place(at, text, offset=(0, -80), show=None, color=None):
    o = {'type': 'label', 'at': at, 'text': text, 'style': 'tag', 'offset': list(offset), 'leader': True, 'fade': 0.3}
    if show:
        o['show'] = show
    if color:
        o['color'] = color
    return o


def counter(xy, value, unit='', caption=None, show=None, count=None, scale=1.0, **kw):
    o = {'type': 'counter', 'screen': list(xy), 'value': value, 'unit': unit, 'scale': scale}
    if caption:
        o['caption'] = caption
    if show:
        o['show'] = show
    if count:
        o['countUp'] = count
    o.update(kw)
    return o


def sticker(name, center, width, show=None):
    with open(P / 'assets' / 'irasutoya' / f'{name}.png', 'rb') as f:
        w, h = struct.unpack('>II', f.read(24)[16:24])
    xy = (round(center[0] - width / 2), round(center[1] - width * h / w / 2))
    o = {'type': 'sticker', 'src': f'assets/irasutoya/{name}.png', 'screen': list(xy), 'width': width, 'credit': IRA, 'fade': 0.12}
    if show:
        o['show'] = show
    return o


# Representative places for the five names (OSM features of that name; the label points at one of them)
def first(sub, near):
    c = [x for x in FUJIMI if sub in x['name']]
    x = min(c, key=lambda x: (x['lon'] - near[0]) ** 2 + (x['lat'] - near[1]) ** 2)
    return [x['lon'], x['lat']]


REP = {
    '富士見通': first('富士見通り', (139.446, 35.695)),     # Kunitachi
    '富士見町': first('富士見町', (139.40, 35.70)),         # Tachikawa
    '富士見台': first('富士見台', (139.63, 35.737)),        # Nerima
    '富士見橋': first('富士見橋', (139.66, 35.66)),
    '富士見公園': first('富士見公園', (139.44, 35.69)),
}
SHOWN_NAME = {'富士見通': '富士見通り', '富士見町': '富士見町', '富士見台': '富士見台', '富士見橋': '富士見橋', '富士見公園': '富士見公園'}

TOKYO0 = {'center': [139.55, 35.70], 'zoom': 10.1, 'pitch': 0, 'bearing': 0}
TOKYO1 = {'center': [139.55, 35.69], 'zoom': 10.15, 'pitch': 25, 'bearing': 0}
TOKYO2 = {'center': [139.55, 35.69], 'zoom': 10.2, 'pitch': 32, 'bearing': 0}
EAST = {'center': [139.74, 35.71], 'zoom': 10.75, 'pitch': 40, 'bearing': 0}
CREDIT_OSM = '地図データ: © OpenStreetMap contributors (ODbL)'
NOTE_OSM = 'OpenStreetMap に登録された地物の数 (2025 年 9 月時点)。1 本の道が何本にも分かれて登録されるので、場所の数ではない'

# ---- the five names inside fragment 097, split by characters ("富士見通り。富士見町。...")
_parts = ['富士見通り。', '富士見町。', '富士見台。', '富士見橋。', '富士見公園。']
_tot = sum(len(p) for p in _parts)
_acc, WIN = 0, []
for p in _parts:
    WIN.append(round(0.02 + 0.92 * _acc / _tot, 3))
    _acc += len(p)

cuts = [
    {'frags': ['096'], 'chapter_start': True, 'from': TOKYO0, 'to': TOKYO0,
     'overlays': [{'type': 'chapter', 'text': '東京は「富士」の名前だらけ', 'show': [0, 0.55]},
                  tag((960, 860), '「富士」の名前は、坂だけではない', show=[0.6, 1])]},
    {'frags': ['097'], 'from': TOKYO0, 'to': TOKYO1, 'overlays': []},
    {'frags': ['098'], 'from': TOKYO1, 'to': TOKYO1, 'overlays': []},
    {'frags': ['099'], 'from': TOKYO1, 'to': TOKYO2, 'overlays': []},
    {'frags': ['100'], 'from': TOKYO2, 'to': TOKYO2, 'overlays': []},
    {'frags': ['101'], 'from': TOKYO2, 'to': EAST, 'overlays': []},
]
for c in cuts:
    c['duration'] = sb.cut_seconds(c)
TOTAL = sum(c['duration'] for c in cuts)
by = {c['frags'][0]: c for c in cuts}

LEGEND_FUJIMI = tag((330, 140), '● 「富士見」の付く名前', color=TEAL)
by_kind = {k: [x for x in FUJIMI if kind_of(x) == k] for k in KINDS}
rest = [x for x in FUJIMI if kind_of(x) is None]

# 097: each name pops in with its dots and a label at one place of that name
ov = [LEGEND_FUJIMI]
for i, k in enumerate(KINDS):
    a = WIN[i]
    b = WIN[i + 1] if i + 1 < len(WIN) else 1
    ov.append(dots(by_kind[k], TEAL, show=[a, 1], fade=0.04))
    ov.append(place(REP[k], SHOWN_NAME[k], offset=(0, -90 if i % 2 == 0 else 90), show=[a, min(1, b + 0.04)], color=TEAL))
by['097']['overlays'] = ov
# 098: all the rest, and the count
kinds_all = [dots(by_kind[k], TEAL) for k in KINDS]
by['098']['overlays'] = kinds_all + [
    LEGEND_FUJIMI,
    dots(rest, TEAL, show=[0.15, 1], fade=0.1),
    counter((70, 230), 500, '件以上', caption='東京の OpenStreetMap で、「富士見」の付く名前', show=[0.2, 1], count=[0.2, 0.75]),
    {'type': 'note', 'text': NOTE_OSM, 'show': [0.3, 1]}]
everything = kinds_all + [dots(rest, TEAL)]
# 099: west and east of 139.7 E
by['099']['overlays'] = everything + [
    LEGEND_FUJIMI,
    {'type': 'line', 'coords': [[SPLIT_LON, 35.50], [SPLIT_LON, 35.92]], 'color': '#ffffff', 'width': 4, 'draw': [0.1, 0.4], 'fade': 0},
    place([SPLIT_LON - 0.2, 35.80], '西', offset=(0, 0), show=[0.35, 1]),
    place([SPLIT_LON + 0.08, 35.80], '東', offset=(0, 0), show=[0.35, 1]),
    counter((70, 230), WEST_PCT, '%', caption='「富士見」の名前のうち、東経 139.7 度より西にあるもの', show=[0.4, 1], count=[0.4, 0.85])]
# 100: why the west?
by['100']['overlays'] = everything + [
    LEGEND_FUJIMI,
    {'type': 'line', 'coords': [[SPLIT_LON, 35.50], [SPLIT_LON, 35.92]], 'color': '#ffffff', 'width': 4, 'fade': 0},
    sticker('kangaeru', (1600, 700), 360, show=[0.05, 1]),
    tag((1560, 420), 'なぜ、西側？', show=[0.1, 1])]
# 101: the Fuji mounds light up in the east
by['101']['overlays'] = [dots(FUJIMI, TEAL, opacity=0.45), LEGEND_FUJIMI,
                         tag((330, 215), '● 富士塚、浅間神社', color=PINK, show=[0.15, 1]),
                         dots(MOUNDS, PINK, show=[0.2, 1], fade=0.15),
                         tag((960, 900), '東の低い土地にも、「富士」の名前の付いた場所', show=[0.35, 1]),
                         sticker('question_mark', (1760, 330), 150, show=[0.6, 1])]

spec = {
    'width': 1920, 'height': 1080, 'fps': 30,
    'base': 'seamlessphoto', 'dem': 'gsi', 'exaggeration': 1.0, 'hillshade': 0.2, 'saturation': -0.45,
    'creditBar': True,
    'credits': [CREDIT_OSM, '声: VOICEVOX:雀松朱司'],
    'shots': [],
}
for c in cuts:
    s = {'duration': c['duration'], 'from': c['from'], 'to': c['to'], 'overlays': c['overlays']}
    if 'tint' in c:
        s['tint'] = c['tint']
    spec['shots'].append(s)

if __name__ == '__main__':
    import subprocess
    name = sys.argv[1] if len(sys.argv) > 1 else 'ch04'
    (P / 'shots' / f'{name}.json').write_text(json.dumps(spec, ensure_ascii=False, indent=1))
    out = P / 'out' / name
    out.mkdir(parents=True, exist_ok=True)
    lst = out / 'voice_concat.txt'
    lst.write_text(''.join(f"file '{p}'\n" for c in cuts for p in sb.audio_parts(c)))
    wav = out / f'{name}_voice.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(lst), '-c', 'copy', str(wav)], check=True)
    print(P / 'shots' / f'{name}.json', wav, round(TOTAL, 2), 's', 'fujimi', len(FUJIMI), 'west%', WEST_PCT,
          'mounds', len(MOUNDS), {k: len(v) for k, v in by_kind.items()})
