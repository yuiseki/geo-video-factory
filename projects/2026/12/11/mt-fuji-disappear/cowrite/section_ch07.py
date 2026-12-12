"""Chapter 7 (script v0.7): the street that kept its view, Kunitachi's Fujimi-dori. One shot file and its voice track.

    python cowrite/section_ch07.py [name]    # shots/<name>.json and out/<name>/<name>_voice.wav (default ch07)

Needs work/kunitachi-pp -> the PLATEAU++ box of research-kunitachi.md (tmp/.cache/plateau-pp/v0.3.0/boxes/0d76426259abc1d6,
analysis/kunitachi-boxes.txt). The eye stands in the round park south of Kunitachi station (research-kunitachi.md:
139.446593, 35.698573, ground 75.2 m from the GSI 1 m DEM, eyes 1.5 m up) and looks toward the summit (240.1 deg)
through the same 6 deg telephoto as chapter 1. The condominium is not in any data; it is drawn as a grey box: the lot
outline of work/kunitachi-condo-31.geojson pushed up 31 m (a MapLibre fill-extrusion, a choropleth with extrude), named
nowhere. It grows out of the ground when it is "placed", and is gone after the demolition.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from section_late import (CARD, COMMONS, OSM, P, VOICE, YELLOW, counter, dots, sticker, tag,  # noqa: E402
                          timeline, shot, toward, panel, write)

EYE_AT = [139.446593, 35.698573]
EYE = {'at': EYE_AT, 'altitude': 76.7, 'bearing': 240.1, 'pitch': 91.2}
STREET_FROM = [139.446082, 35.698312]       # where Fujimi-dori leaves the roundabout (OSM)
STREET = toward(STREET_FROM, 239.6, 1.3)    # the street, straight, toward the OSM way 1391526741 (1.0 km out)
TO_FUJI = toward(EYE_AT, 240.1, 2.0)        # toward the summit (the bearing of research-kunitachi.md)
GREY = '#9a9a9a'                            # a building that is placed by calculation
FUJIDORI_C = '#4cc9f0'                      # places named "Fujimi" (as in chapter 6)

lot = json.loads((P / 'work/kunitachi-condo-31.geojson').read_text())
for f in lot['features']:
    f['properties'] = {'h': 31.0}


def condo(rise=None, show=None):
    o = {'type': 'choropleth', 'data': lot, 'property': 'h', 'breaks': [0, 100], 'colors': [GREY, GREY], 'opacity': 1,
         'extrude': True, 'heightScale': 1, 'legend': False}
    if rise:
        o['rise'] = rise
    if show:
        o['show'] = show
    return o


names = json.loads((P / 'work/osm-fuji-names.json').read_text())
FUJIDORI = [[x['lon'], x['lat']] for x in names if x['kind'] == 'road' and '富士見通り' in x['name']]

TAMA = {'center': [139.47, 35.70], 'zoom': 11.0, 'pitch': 0, 'bearing': 0}
TAMA2 = dict(TAMA, zoom=11.15)
TOP = {'center': [139.4425, 35.6962], 'zoom': 15.4, 'pitch': 0, 'bearing': 239.6}
TOP2 = dict(TOP, zoom=15.6)
LOT = [139.43977, 35.69547]
OBL = {'center': LOT, 'zoom': 16.8, 'pitch': 58, 'bearing': 240.1}
OBL2 = dict(OBL, zoom=17.0, pitch=60)
OBL3 = dict(OBL, zoom=17.2, pitch=62)
FUJI_LINE = {'type': 'line', 'coords': toward(EYE_AT, 240.1, 3.0), 'color': YELLOW, 'width': 6}
PLATEAU_CREDIT = '計算図: 地理院タイル (標高)、国土交通省 PLATEAU (東京都 2025)、OpenStreetMap'


def eye_still():
    """The eye view as a picture, for cut 130. In one shot file, map cuts after an eye cut lose their framing and the
    grey box (seen 2026-12-12), so the eye camera is used only at the end (139-140) and cut 130 shows this still of
    the same eye (rendered by work/ch07/eye-still.json, the credit block at the bottom cut off, enlarged to 1920)."""
    from PIL import Image
    src = P / 'out/ch07-eye/frames/00000.jpg'
    dst = P / 'work/ch07/eye-still.jpg'
    if not dst.exists():
        im = Image.open(src).crop((0, 0, 1280, 672))
        im.resize((1920, 1008), Image.LANCZOS).save(dst, quality=92)
    return 'work/ch07/eye-still.jpg'


EYE_STILL = eye_still()
SEEN = tag((560, 40), '国立駅南口の円形公園から (計算図: 地形と 3D 都市モデル)')
SHAPE = tag((960, 1000), '灰色の箱: マンションの形の概略 (敷地の外形を高さ 31 m に押し出した)')
SLOPE = 'assets/commons/Nippori-Fujimi-zaka_(Nishi-Nippori,_Arakawa)_01.jpg'


def eye(frags, overlays, **kw):
    return dict({'frags': frags, 'eye': EYE, 'overlays': overlays}, **kw)


cuts = [
    {'frags': ['127'], 'chapter_start': True, 'from': TAMA, 'to': TAMA2, 'tint': 0.5,
     'overlays': [{'type': 'chapter', 'text': '眺めを残した通り', 'show': [0, 0.35]},
                  tag((960, 500), 'でも、眺めが残った場所もある', show=[0.55, 1])]},
    {'frags': ['128'], 'from': TAMA, 'to': TAMA2,
     'overlays': [dots(FUJIDORI, FUJIDORI_C, 150),
                  tag((620, 120), '水色: 「富士見通り」という名前の道 (OpenStreetMap)', color=FUJIDORI_C),
                  tag((960, 990), '多摩地域に、富士見通りがいくつも', show=[0.2, 1])]},
    {'frags': ['129'], 'from': dict(TAMA, center=[139.45, 35.70], zoom=12.5), 'to': TOP, 'pause': 2.0,
     'overlays': [{'type': 'line', 'coords': STREET, 'color': '#ffffff', 'width': 8, 'draw': [0.35, 0.6]},
                  {'type': 'line', 'coords': TO_FUJI, 'color': YELLOW, 'width': 4, 'draw': [0.62, 0.8]},
                  {'type': 'label', 'text': '国立駅', 'at': [139.4465, 35.6995], 'style': 'tag', 'dot': True, 'show': [0.3, 1]},
                  tag((480, 150), '━ 富士見通り', show=[0.4, 1]),
                  tag((480, 250), '━ 富士山の山頂への方角', color=YELLOW, show=[0.65, 1])]},
    {'frags': ['130'], 'from': TOP2, 'to': dict(TOP2, zoom=15.7), 'tint': 0.6,
     'overlays': [panel(EYE_STILL, '国立駅南口の円形公園から (計算図: 地形と 3D 都市モデル)', PLATEAU_CREDIT, motion='in'),
                  tag((960, 990), '通りの先に、富士山', show=[0.2, 1])]},
    {'frags': ['131'], 'from': OBL2, 'to': OBL3, 'tint': CARD,
     'overlays': [counter((260, 300), '2023年', '', caption='沿道で工事が始まった', scale=1.4),
                  counter((260, 620), 10, '階建て', caption='マンション', show=[0.4, 1], scale=1.4),
                  sticker('construction', (1400, 560), 520, show=[0.15, 1])]},
    {'frags': ['132'], 'from': OBL2, 'to': OBL3, 'tint': CARD,
     'overlays': [counter((260, 300), 2, '度', caption='国立市が、高さを抑えるよう指導した', scale=1.4),
                  tag((960, 760), '建物は、法令の基準を満たしていた', show=[0.55, 1])]},
    {'frags': ['133'], 'from': OBL, 'to': OBL2,
     'overlays': [condo(rise=[0.3, 0.9]), FUJI_LINE, SHAPE, tag((560, 40), '富士見通りを、駅の側から見下ろす (計算図)')]},
    {'frags': ['134'], 'from': OBL2, 'to': OBL3,
     'overlays': [condo(), FUJI_LINE, SHAPE,
                  tag((1450, 140), '━ 富士山の山頂への方角', color=YELLOW),
                  tag((1440, 560), '駅前の広場から見ると、富士山の右側の山すそに', show=[0.15, 1]),
                  tag((1440, 660), '山頂のすぐそばまで', show=[0.45, 1])]},
    {'frags': ['135'], 'from': OBL2, 'to': OBL3, 'tint': CARD,
     'overlays': [counter((260, 330), 'およそ半分', '', caption='富士見通りから見た富士山のうち、隠れた部分', scale=1.5),
                  tag((960, 760), '東京新聞 (2024 年 6 月 12 日) による', show=[0.3, 1])]},
    {'frags': ['136'], 'from': OBL2, 'to': OBL3, 'tint': CARD,
     'overlays': [counter((260, 300), '2024年6月', '', caption='引き渡しの直前に、事業者が解体を決めた', scale=1.4),
                  sticker('demolition', (1450, 600), 560, show=[0.3, 1])]},
    {'frags': ['137'], 'from': OBL2, 'to': OBL3, 'tint': CARD,
     'overlays': [tag((960, 260), '手続きに、法令上の不備は無かった (事業者の説明)'),
                  {'type': 'quote', 'text': '富士見通りからの眺望を優先する', 'source': '事業者の文書 (2024 年 6 月 11 日)',
                   'marks': True, 'width': 1200, 'screen': [360, 420], 'show': [0.35, 1]}]},
    {'frags': ['138'], 'from': OBL3, 'to': OBL2,
     'overlays': [condo(show=[0, 0.45]), FUJI_LINE,
                  counter((70, 140), '2025年夏', '', caption='建物は、解体された', show=[0.15, 1])]},
    {'frags': ['139'], 'eye': EYE, 'tint': 0.85,
     'overlays': [panel(SLOPE, '日暮里の富士見坂: 名前は残り、富士山の眺めは失われた', COMMONS[SLOPE], full=False,
                        xy=(80, 230), width=860, motion='still')]},
    eye(['140'], [SEEN, tag((960, 990), '国立の富士見通り: 名前の通りの眺めが、残った', show=[0.1, 1])]),
]

at, TOTAL = timeline(cuts)
base = json.loads((P / 'shots/eye-tele-focus.json').read_text())
spec = {k: v for k, v in base.items() if k not in ('shots', 'plateauBuildings', 'credits')}
spec.update(fps=30, width=1920, height=1080, creditBar=True)
spec['earthCurvature'] = {'origin': EYE_AT, 'k': 0.13}
spec['drawDistanceM'] = 400000          # the map cuts at zoom 11-12 go black within 120 km at a 6 deg lens
spec['plateauBuildings'] = {'manifest': 'work/kunitachi-pp/manifest.json', 'heightOffset': base['plateauBuildings']['heightOffset'],
                            'workers': 3}
spec['credits'] = ['地形: 地理院タイル (標高、シームレス空中写真)、地球の丸みと屈折 k=0.13 で補正',
                   '建物: 国土交通省 PLATEAU (東京都 2025)、OpenStreetMap、地理院タイル', f'道の名前: {OSM}', VOICE]
spec['shots'] = [shot(c) for c in cuts]

if __name__ == '__main__':
    write(sys.argv[1] if len(sys.argv) > 1 else 'ch07', spec, cuts)
