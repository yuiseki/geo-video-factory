"""Chapter 6 (script v0.7): seeing and climbing, Fuji-ko and the Fuji mounds. One shot file and its voice track.

    python cowrite/section_ch06.py [name]    # shots/<name>.json and out/<name>/<name>_voice.wav (default ch06)

The ground is the aerial photo of Tokyo seen from above (no buildings). The map is used for positions only: the Fuji
mounds that OpenStreetMap knows (east), and the "Fujimi" names (west). Everything else is photos of the mounds,
Edo prints, and illustration cards over the tinted map. The stone of the Toyota shrine's mound in Edogawa is cut out
of Higa4's CC0 photo with a blue sideline to the right of 「八行講」 (measured on the original: the three characters
stand at x 2775-2860, y 1640-1930 of the 4032x3024 photo), the same make as the sign in the opening.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from section_late import (BLUE, CARD, COMMONS, GSI_PHOTO, IRA, MAPBASE, OSM, P, VOICE, commons, counter, dots,  # noqa: E402
                          panel, sticker, tag, timeline, shot, upscale, write)

MOUND_C = '#9dff3d'     # Fuji mounds (this chapter's own colour)
FUJIMI_C = '#4cc9f0'    # places named "Fujimi"

names = json.loads((P / 'work/osm-fuji-names.json').read_text())
INSIDE = lambda x: 139.15 <= x['lon'] <= 139.95 and 35.50 <= x['lat'] <= 35.90  # noqa: E731
MOUNDS = [[x['lon'], x['lat']] for x in names if x['kind'] == 'shrine_or_mound' and '富士塚' in x['name'] and INSIDE(x)]
FUJIMI = [[x['lon'], x['lat']] for x in names
          if '富士見' in x['name'] and x['kind'] not in ('chain', 'shrine_or_mound') and INSIDE(x)]

# ---- the stone with 「八行講」, cut out of the CC0 photo, plain and with a sideline (made here, kept in work/)
TOYOTA11 = 'assets/commons/Toyota-jinja_(Higashi-Mizue,_Edogawa)_11.jpg'
TOYOTA13 = 'assets/commons/Toyota-jinja_(Higashi-Mizue,_Edogawa)_13.jpg'


def stone_crops():
    from PIL import Image, ImageDraw
    d = P / 'work/ch06'
    d.mkdir(parents=True, exist_ok=True)
    box = (2380, 1330, 3220, 2050)                   # the triangular stone and its neighbours
    k = 1600 / (box[2] - box[0])
    im = Image.open(P / TOYOTA11).crop(box)
    im = im.resize((1600, round(im.height * k)), Image.LANCZOS)
    im.save(d / 'stone.jpg', quality=92)
    dr = ImageDraw.Draw(im)
    x = (2885 - box[0]) * k                          # right of the column 八 / 行 / 講
    dr.line([(x, (1632 - box[1]) * k), (x, (1935 - box[1]) * k)], fill=BLUE, width=12)
    im.save(d / 'stone-line.jpg', quality=92)
    return 'work/ch06/stone.jpg', 'work/ch06/stone-line.jpg'


STONE, STONE_LINE = stone_crops()
TAKATA = upscale('assets/commons/高田富士塚.jpg')
COMMONS[TAKATA] = COMMONS['assets/commons/高田富士塚.jpg']

PRINT = {k: next(f.name for f in (P / 'assets/commons').iterdir() if f.name.startswith(k)) for k in (
    '冨嶽三十六景_諸人登山', '不二詣諸品下山之図', '冨嶽三十六景_礫川雪の旦', '100_views_edo_024', '100_views_edo_025',
    'Fuji_Pilgrim_Kusakabe', 'Shinagawa-jinja_37', '十条富士塚', 'Senju-jinja', 'Ayase_Inari', 'NDL1303433')}

# ---- cameras: Tokyo from above, a slow drift (the map is the backdrop of every card)
TOKYO = {'center': [139.60, 35.70], 'zoom': 9.9, 'pitch': 0, 'bearing': 0}
TOKYO2 = dict(TOKYO, center=[139.62, 35.70], zoom=10.0)
EAST = {'center': [139.80, 35.71], 'zoom': 10.6, 'pitch': 0, 'bearing': 0}
EAST2 = dict(EAST, zoom=10.75)

MOUND_TAG = tag((1450, 120), '黄緑の点: 富士塚 (OpenStreetMap に登録されたもの)', color=MOUND_C)
FUJIMI_TAG = tag((480, 120), '水色の点: 「富士見」の付く名前 (同)', color=FUJIMI_C)


def card(frags, overlays, **kw):
    return dict({'frags': frags, 'from': TOKYO, 'to': TOKYO2, 'tint': CARD, 'overlays': overlays}, **kw)


def print_(key, caption, **kw):
    return commons(PRINT[key], caption, **kw)


cuts = [
    {'frags': ['111'], 'chapter_start': True, 'from': TOKYO, 'to': dict(EAST, zoom=10.3),
     'overlays': [{'type': 'chapter', 'text': '見る文化と、登る文化', 'show': [0, 0.3]},
                  dots(MOUNDS, MOUND_C, 650, show=[0.45, 1]),
                  dict(MOUND_TAG, show=[0.45, 1]),
                  tag((960, 980), '東京の東側の低い土地に、富士塚', show=[0.6, 1])]},
    card(['112'], [print_('Shinagawa-jinja_37', '品川神社の富士塚 (品川区)'),
                   tag((960, 990), '富士塚: 町の中に作られた、小さな富士山', show=[0.25, 1])]),
    card(['113'], [print_('不二詣諸品下山之図', '富士山に登った人々 (三代歌川広重「不二詣諸品下山之図」)'),
                   tag((960, 1000), '富士講: 富士山を拝む人々の集まり (江戸時代に流行)', show=[0.2, 1])]),
    card(['114'], [{'type': 'quote', 'text': '江戸八百八町に八百八講', 'source': '江戸の言い習わし', 'marks': True,
                    'width': 1100, 'screen': [600, 300]},
                   sticker('edo_man', (330, 640), 330, show=[0.2, 1]),
                   tag((1200, 700), '江戸のどの町にも、富士講があったと言われるほど', show=[0.35, 1])]),
    card(['115'], [print_('Fuji_Pilgrim_Kusakabe', '富士山に登る人 (日下部金兵衛撮影、1880 年ごろ)', full=False,
                          xy=(150, 160), width=620),
                   print_('冨嶽三十六景_諸人登山', '富士山を登る人々 (葛飾北斎「冨嶽三十六景 諸人登山」)', full=False,
                          xy=(830, 220), width=960, show=[0.35, 1]),
                   tag((1310, 960), '仲間でお金を出し合い、白い装束で', show=[0.5, 1])]),
    card(['116'], [sticker('fujisan', (520, 520), 560), sticker('walking', (1100, 600), 260, show=[0.1, 1]),
                   tag((800, 220), '富士山まで、誰もが行けるわけではない', show=[0.1, 1]),
                   print_('十条富士塚', '町の中に作った富士山 (十条富士塚、北区)', show=[0.5, 1])]),
    card(['117'], [panel(TAKATA, '高田富士 (新宿区)', COMMONS[TAKATA]),
                   tag((1500, 330), '最初の富士塚と言われる', show=[0.2, 1]),
                   tag((1500, 430), '江戸時代の中ごろ', show=[0.3, 1])]),
    card(['118'], [commons(TOYOTA13.split('/')[-1], '豊田神社の富士塚 (江戸川区)'),
                   tag((300, 560), '富士山の溶岩', show=[0.12, 1]),
                   tag((1180, 760), '登山道', show=[0.3, 1]),
                   tag((1180, 300), '頂上の祠', show=[0.45, 1]),
                   tag((960, 980), '本物の富士山に登る道のりを、小さく写す', show=[0.6, 1])]),
    card(['119'], [print_('Senju-jinja', '千住神社の富士塚 (足立区)'),
                   sticker('makimono', (320, 560), 320, show=[0.05, 1]),
                   tag((960, 990), '富士講は、幕府から禁じられたこともあった', show=[0.15, 1])]),
    {'frags': ['120'], 'from': EAST, 'to': EAST2,
     'overlays': [dots(MOUNDS, MOUND_C, 420), MOUND_TAG,
                  tag((960, 900), '明治から昭和の初め: 東京の東の農村で、たくさんの富士塚が築かれた', show=[0.15, 1]),
                  tag((960, 990), '築かれた時代の分布は 川合 2001 (地理学評論)、点は今の OpenStreetMap', show=[0.3, 1])]},
    card(['121'], [panel(STONE, '豊田神社の富士塚の石 (江戸川区)', COMMONS[TOYOTA11], motion='still'),
                   panel(STONE_LINE, '豊田神社の富士塚の石 (江戸川区)', COMMONS[TOYOTA11], motion='still', show=[0.45, 1]),
                   tag((1700, 520), '「八行講」', color=BLUE, show=[0.5, 1]),
                   tag((1700, 620), '富士講の別の名前', show=[0.6, 1])]),
    {'frags': ['122'], 'from': TOKYO, 'to': TOKYO2,
     'overlays': [dots(FUJIMI, FUJIMI_C, 600), FUJIMI_TAG,
                  dots(MOUNDS, MOUND_C, 650, show=[0.45, 1]), dict(MOUND_TAG, show=[0.45, 1])]},
    card(['123'], [sticker('kangaeru', (960, 660), 400),
                   tag((960, 230), '東からは富士山が見えないので、代わりに作った？', show=[0.1, 1])]),
    card(['124'], [print_('100_views_edo_024', '目黒新富士 (歌川広重「名所江戸百景」)', full=False, xy=(330, 110), width=560),
                   print_('100_views_edo_025', '目黒元不二 (同)', full=False, xy=(1030, 110), width=560, show=[0.3, 1]),
                   tag((960, 1010), '富士山がよく見える目黒にも、富士塚があった', show=[0.15, 1])]),
    card(['125'], [print_('Ayase_Inari', '綾瀬稲荷神社の富士塚 (足立区)'),
                   tag((960, 990), '富士塚: 眺めの代わりではなく、富士山に登る体験を身近に', show=[0.3, 1])]),
    card(['126'], [print_('冨嶽三十六景_礫川雪の旦', '坂の上から眺める (葛飾北斎「礫川雪の旦」)', full=False,
                          xy=(60, 280), width=880),
                   tag((500, 200), '見る文化', show=[0.1, 1]),
                   print_('Shinagawa-jinja_37', '富士塚に登る (品川神社)', full=False, xy=(980, 280), width=880,
                          show=[0.35, 1]),
                   tag((1420, 200), '登る文化', show=[0.4, 1])]),
]

at, TOTAL = timeline(cuts)
spec = dict(MAPBASE)
spec['credits'] = [GSI_PHOTO, f'地図の点: {OSM}', VOICE]
spec['shots'] = [shot(c) for c in cuts]

if __name__ == '__main__':
    write(sys.argv[1] if len(sys.argv) > 1 else 'ch06', spec, cuts)
