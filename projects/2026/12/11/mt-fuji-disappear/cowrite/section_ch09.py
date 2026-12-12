"""Chapter 9 (script v0.7): ending on a slope, Den-en-chofu and Okamoto, then back to Nippori. Shot file and voice.

    python cowrite/section_ch09.py [name]    # shots/<name>.json and out/<name>/<name>_voice.wav (default ch09)

Needs work/okamoto-pp -> the PLATEAU++ box of the Okamoto slope (analysis/slope-boxes.txt row 3,
tmp/.cache/plateau-pp/v0.3.0/boxes/38b835728f57890f) and work/opening/manifest.json (Nippori, as chapter 1).

- Den-en-chofu is shown on the map only (its view today is not told, owner.md 2026-12-12).
- Okamoto: the eye at the top of the slope found in ai-observations.md (139.61493, 35.62547, ground 31.9 m, eyes 1.5 m
  up), looking at the summit (250.2 deg), the same 6 deg telephoto as chapter 1. Buildings as they are (not hidden, not
  see-through). After 「晴れた日には、今も、富士山が見えます」 the voice stops 4 s on this view.
- Nippori: chapter 1's eye. On 「富士山は今も、同じ場所にあります」 the 82 buildings that hide Fuji turn see-through and
  Fuji shows; on 「変わったのは、私たちの暮らす町の方です」 they come back.
- The end: the channel's call to subscribe and like (channel_touroku sticker), then the call for ideas in the comments.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from section_late import (CARD, drop_m, COMMONS, OSM, P, VOICE, YELLOW, commons, sticker, tag, timeline, shot,  # noqa: E402
                          toward, write)

base = json.loads((P / 'shots/eye-tele-focus.json').read_text())
OFF = base['plateauBuildings']['heightOffset']
OKA_TOP = [139.61493, 35.62547]
# The terrain is lowered by the earth's curvature as seen from one point per shot file; here Okamoto (the ending's
# reward, where the margin over the near mountains is 0.3 deg). Nippori is 17.9 km away, so its ground sits DROP lower
# in this scene: its eye and its buildings are lowered by the same amount (buildings are not lowered by the renderer).
DROP = round(drop_m(OKA_TOP, base['shots'][0]['eye']['at']), 2)
NIPPORI = dict(base['shots'][0]['eye'], altitude=round(base['shots'][0]['eye']['altitude'] - DROP, 2))
greedy = json.loads((P / 'work/sightline/summary.json').read_text())['greedy_removal']
HIDERS = [g['id'] for g in greedy]

OKA_BOTTOM = [139.61293, 35.62476]
OKAMOTO = {'at': OKA_TOP, 'altitude': 33.4, 'bearing': 250.2, 'pitch': 91.0}
OKAMOTO_R = dict(OKAMOTO, bearing=247.7)          # Fuji right of the middle, for the Edo print on the left
DEN_TOP, DEN_BOTTOM = [139.67098, 35.58750], [139.67013, 35.58723]

SW = {'center': [139.66, 35.61], 'zoom': 11.6, 'pitch': 0, 'bearing': 0}
DEN = {'center': [139.6695, 35.5880], 'zoom': 16.0, 'pitch': 0, 'bearing': 0}
OKA = {'center': [139.6135, 35.6252], 'zoom': 16.0, 'pitch': 0, 'bearing': 0}
SEEN_OKA = tag((560, 40), '岡本三丁目の坂の上から (計算図: 地形と 3D 都市モデル、木は入っていない)')
SEEN_NIP = tag((520, 40), '日暮里富士見坂の上から (計算図: 地形と 3D 都市モデル)')
SLOPE = 'assets/commons/Nippori-Fujimi-zaka_(Nishi-Nippori,_Arakawa)_01.jpg'
TAMAGAWA = ('冨嶽三十六景_武州玉川-Tama_River_in_Musashi_Province_(Bushū_Tamagawa),_from_the_series_Thirty-six_Views_'
            'of_Mount_Fuji_(Fugaku_sanjūrokkei)_MET_DP141090.jpg')


def place(at, text, show=None):
    o = {'type': 'label', 'text': text, 'at': at, 'style': 'tag', 'dot': True}
    if show:
        o['show'] = show
    return o


def slope_line(a, b, show=None):
    o = {'type': 'line', 'coords': [a, b], 'color': '#ffffff', 'width': 8}
    if show:
        o['show'] = show
    return o


def card(frags, overlays, eye=OKAMOTO, **kw):
    return dict({'frags': frags, 'eye': eye, 'tint': CARD, 'overlays': overlays}, **kw)


cuts = [
    {'frags': ['149'], 'chapter_start': True, 'from': SW, 'to': dict(SW, zoom=11.75), 'tint': 0.5,
     'overlays': [{'type': 'chapter', 'text': '坂で始まり、坂で終わる', 'show': [0, 0.5]}]},
    {'frags': ['150'], 'from': SW, 'to': DEN,
     'overlays': [place([139.6640, 35.5850], '多摩川', show=[0.1, 0.6]),
                  slope_line(DEN_BOTTOM, DEN_TOP, show=[0.6, 1]),
                  place(DEN_TOP, '富士見坂 (大田区田園調布)', show=[0.65, 1])]},
    {'frags': ['151'], 'from': DEN, 'to': dict(DEN, zoom=15.6),
     'overlays': [slope_line(DEN_BOTTOM, DEN_TOP), place(DEN_TOP, '富士見坂 (大田区田園調布)'),
                  {'type': 'line', 'coords': toward(DEN_TOP, 253.9, 1.2), 'color': YELLOW, 'width': 4, 'draw': [0.5, 0.75]},
                  tag((960, 120), '大正の終わりごろ、田畑を整えてできた坂', show=[0.1, 1]),
                  tag((960, 900), '当時は、ここから富士山がよく見えた', show=[0.5, 1], color=YELLOW),
                  tag((960, 990), '坂の由来は、散歩の記事 (asa-ing.co.jp、2021 年 7 月) による', show=[0.6, 1])]},
    card(['152'], [sticker('walking', (700, 620), 300), sticker('fujisan', (1250, 560), 520),
                   tag((960, 230), '新しい町の人々も、富士山の眺めに名前を付けた', show=[0.15, 1])], eye=NIPPORI),
    {'frags': ['153'], 'from': dict(SW, center=[139.63, 35.62]), 'to': OKA,
     'overlays': [slope_line(OKA_BOTTOM, OKA_TOP, show=[0.6, 1]),
                  place(OKA_TOP, '岡本三丁目の坂 (世田谷区)', show=[0.6, 1]),
                  {'type': 'line', 'coords': toward(OKA_TOP, 250.2, 1.0), 'color': YELLOW, 'width': 4, 'draw': [0.75, 0.95]}]},
    {'frags': ['154'], 'eye': OKAMOTO, 'overlays': [SEEN_OKA]},
    {'frags': ['155'], 'eye': OKAMOTO, 'pause': 4.0,
     'overlays': [SEEN_OKA, tag((960, 200), '晴れた日には、今も富士山が見える', show=[0.1, 0.35])]},
    {'frags': ['156'], 'eye': OKAMOTO,
     'overlays': [SEEN_OKA, tag((960, 990), '元日に、この坂から富士山を眺める人も (2026 年元日の投稿より)', show=[0.1, 1])]},
    {'frags': ['157'], 'eye': NIPPORI, 'overlays': [SEEN_NIP]},
    {'frags': ['158'], 'eye': NIPPORI, 'overlays': [SEEN_NIP, tag((960, 200), '富士山は、今も同じ場所に', show=[0.3, 1])]},
    {'frags': ['159'], 'eye': NIPPORI, 'overlays': [SEEN_NIP, tag((960, 990), '変わったのは、町の方', show=[0.2, 1])]},
    {'frags': ['160'], 'eye': OKAMOTO_R, 'tint': 0.15,
     'overlays': [commons(TAMAGAWA, '江戸の絵: 葛飾北斎「冨嶽三十六景 武州玉川」', full=False, xy=(50, 250), width=860),
                  tag((1430, 160), '今: 岡本三丁目の坂の上から (計算図)', show=[0.2, 1]),
                  tag((960, 990), '富士見坂の名前も、富士塚も、人々と富士山の関係を今に伝える', show=[0.4, 1])]},
    {'frags': ['161'], 'eye': OKAMOTO, 'tint': 0.6,
     'overlays': [commons(SLOPE.split('/')[-1], '日暮里富士見坂', full=False, xy=(410, 150), width=1100, motion='still'),
                  tag((960, 990), 'あなたの町にも、富士山が見える場所はありませんか？', show=[0.1, 1])]},
    card(['162'], [sticker('ojigi', (960, 600), 360),
                   tag((960, 200), '最後まで見ていただき、ありがとうございました', show=[0.1, 1])]),
    card(['163'], [sticker('channel_touroku', (960, 560), 760),
                   tag((960, 980), 'チャンネル登録と、高評価を、よろしくお願いします', show=[0.15, 1])]),
    card(['164'], [sticker('channel_touroku', (1560, 820), 420),
                   sticker('smartphone_map', (420, 620), 420, show=[0.05, 1]),
                   tag((1000, 230), 'アイデアを、コメント欄で教えてください', show=[0.05, 1]),
                   tag((1000, 360), '・富士山が見える場所', show=[0.2, 1]),
                   tag((1000, 460), '・こんな地理の調査もしてほしい', show=[0.35, 1])]),
]

at, TOTAL = timeline(cuts)
s158, d158 = at['158']
s159, d159 = at['159']
see_a, see_b = round(s158 + 0.25 * d158, 3), round(s158 + 0.55 * d158, 3)
back_a, back_b = round(s159 + 0.1 * d159, 3), round(s159 + 0.4 * d159, 3)
see_through = [[0, 1], [see_a, 1], [see_b, 0.12], [back_a, 0.12], [back_b, 1]]

spec = {k: v for k, v in base.items() if k not in ('shots', 'plateauBuildings', 'fps', 'credits')}
spec.update(fps=30, width=1920, height=1080, creditBar=True)
spec['earthCurvature'] = {'origin': OKA_TOP, 'k': 0.13}
spec['drawDistanceM'] = 400000          # the map cuts at zoom 11-12 go black within 120 km at a 6 deg lens
spec['plateauBuildings'] = [
    dict(base['plateauBuildings'], manifest='work/opening/manifest.json', heightOffset=round(OFF - DROP, 2), focus=[{'ids': HIDERS, 'opacity': see_through}]),
    {'manifest': 'work/okamoto-pp/manifest.json', 'heightOffset': OFF, 'workers': 3},
]
spec['credits'] = base['credits'] + [f'地図: 地理院タイル (シームレス空中写真)、{OSM}', VOICE]
spec['shots'] = [shot(c) for c in cuts]

if __name__ == '__main__':
    write(sys.argv[1] if len(sys.argv) > 1 else 'ch09', spec, cuts)
