"""Chapter 3 (four railway companies came down into one valley) as one shot with its narration: shots/ch3-v1.json.

    python3 make_ch3_shot.py        # needs VOICEVOX at 127.0.0.1:50021 to time the lines (voice_times.py)

The lines are OSM's (out/pointcloud/railways_osm.json), cut at RADIUS from the station, in the opening's colours.
The relief stays 3 times exaggerated. Each visual waits for the line about it:
- 「JR東日本、東急、東京メトロ、京王」: each company's lines draw in as its name is said, with its tag; then 「4社」;
- 「山手線は、谷に沿って」「銀座線は、東の台地から」「井の頭線は、西から」: each line's tag, and the photo of
  井の頭線's terminus for the last;
- 「時代とともに」: the photo of the station square in 1952 (路面電車, buses, the department store's ropeway);
- the plan that changed ([N5], 東急100年史): 田園都市線 (green) runs on toward 銀座線 as a dotted line, the quote,
  then the dots fade and 半蔵門線 (purple) draws on instead.
Photos: research/photos.json (fetch_photos.py). No count of lines on screen (it is 7 to 9 by how one counts, [F2]).
"""
import json
import math
from pathlib import Path

import voice_times

here = Path(__file__).parent
STATION = [139.7016, 35.6582]
RADIUS = 1300.0

LINES = [  # (text, speech or None, extra pause before it)
    ('3つ目の理由は、鉄道会社の数です。', None, 0),
    ('渋谷駅には、JR東日本、東急、東京メトロ、京王の、4つの鉄道会社の路線が乗り入れています。', None, 0.2),
    ('4つの会社の路線は、それぞれ別の時代に、別の方向から、渋谷の谷へ下りてきました。', None, 0.6),
    ('山手線は、谷に沿って、南北に走っています。', None, 0.5),
    ('銀座線は、東の台地から、谷へやって来ます。', None, 0.2),
    ('井の頭線は、西からやって来ます。', None, 0.2),
    ('時代とともに、鉄道の計画も変わってきました。', None, 0.8),
    ('東急の社史によると、新玉川線、いまの田園都市線は、はじめ、銀座線に乗り入れる計画でした。',
     '東急の社史によると、しんたまがわせん、いまの田園都市線は、はじめ、銀座線に乗り入れる計画でした。', 0.4),
    ('ところが、銀座線は戦前に作られた地下鉄で、トンネルも電車も小さく、多摩田園都市から都心へ向かう大勢の人は運びきれません。', None, 0.4),
    ('そこで東急は、計画を変えました。', None, 0.6),
    ('新玉川線は、新しく作る地下鉄、いまの半蔵門線に乗り入れることになりました。',
     'しんたまがわせんは、新しく作る地下鉄、いまの半蔵門線に乗り入れることになりました。', 0.2),
    ('こうして、田園都市線は、3階の銀座線ではなく、地下3階の半蔵門線とつながりました。', None, 0.4),
    ('4つの会社の路線と、変わり続けた計画が、1つの谷の底に積み重なってきたのです。', None, 0.8),
]
lines, t = [], 0.3
secs = voice_times.seconds([speech or text for text, speech, _ in LINES])
for (text, speech, gap), s in zip(LINES, secs):
    t += gap
    lines.append({'at': round(t, 2), 'text': text, **({'speech': speech} if speech else {})})
    t += s + 0.25
S = [ln['at'] for ln in lines]
E = [a + s for a, s in zip(S, secs)]
DURATION = round(E[-1] + 1.8, 2)


def at(sec):
    """The key's t that the inOut-eased shot reaches at sec (make_opening_shot.py)."""
    x = sec / DURATION
    return 4 * x ** 3 if x < 0.5 else 1 - (-2 * x + 2) ** 3 / 2


def win(a, b):
    return [round(max(a, 0) / DURATION, 4), round(min(b, DURATION) / DURATION, 4)]


def metres(p):
    return math.hypot((p[0] - STATION[0]) * 90400, (p[1] - STATION[1]) * 111000)


ways = json.loads((here / 'out/pointcloud/railways_osm.json').read_text())['elements']


def runs(names):
    """The named ways cut at RADIUS: each a list of [lon, lat], the parts inside the circle."""
    out = []
    for w in ways:
        tags = w.get('tags', {})
        name = tags.get('name') or ('京王電鉄井の頭線' if tags.get('operator') == '京王電鉄' else None)
        if name not in names or 'geometry' not in w:
            continue
        run = []
        for q in w['geometry']:
            p = [round(q['lon'], 7), round(q['lat'], 7)]
            if metres(p) <= RADIUS:
                run.append(p)
            elif run:
                out.append(run) if len(run) > 1 else None
                run = []
        if len(run) > 1:
            out.append(run)
    return out


def drawn(names, colour, a, b, until=None, width=13):
    return [{'type': 'line', 'coords': r, 'color': colour, 'width': width, 'draw': win(a, b),
             'show': win(a, until or DURATION), 'fade': 0.01} for r in runs(names)]


def dotted(coords, colour, a, b, until, dash=14.0, width=13):
    """A dotted line as short pieces (the renderer draws only solid lines), each coming in in turn from a to b."""
    pieces, acc, cur = [], 0.0, [coords[0]]
    for p, q in zip(coords, coords[1:]):
        n = max(int(metres([q[0] - p[0] + STATION[0], q[1] - p[1] + STATION[1]]) / 2), 1)
        for k in range(1, n + 1):
            r = [p[0] + (q[0] - p[0]) * k / n, p[1] + (q[1] - p[1]) * k / n]
            acc += metres([r[0] - cur[-1][0] + STATION[0], r[1] - cur[-1][1] + STATION[1]])
            cur.append(r)
            if acc >= dash:
                pieces.append(cur)
                cur, acc = [r], 0.0
    pieces = pieces[::2]    # every other piece: the gaps
    step = (b - a) / max(len(pieces), 1)
    return [{'type': 'line', 'coords': pc, 'color': colour, 'width': width, 'show': win(a + i * step, until), 'fade': 0.02}
            for i, pc in enumerate(pieces)]


JR = TOKYU = METRO = '#ffffff'   # the companies' tags: white, the colours belong to the lines
KEIO = '#b46ad1'
GINZA, HANZOMON, FUKUTOSHIN, DENTO = '#f39700', '#8f76d6', '#9c5e31', '#20a288'
# when each company's name is said, as a share of line 1 (measured by ear on the voice: JR東日本 early, 京王 last)
L1 = lambda share: S[1] + share * (E[1] - S[1])  # noqa: E731
CO = {'jr': L1(0.18), 'tokyu': L1(0.33), 'metro': L1(0.43), 'keio': L1(0.56)}
GINZA_STATION = [139.7030, 35.6590]          # the new platform over 明治通り
DENTO_END = [139.7008, 35.6573]               # where 田園都市線's line reaches the station in OSM, about

overlays = [
    {'type': 'label', 'screen': [1700, 34], 'style': 'tag', 'color': '#ffffff', 'text': '理由 3/7  ●●●○○○○'},
    {'type': 'label', 'screen': [180, 34], 'style': 'tag', 'color': '#ffffff', 'text': '標高方向を3倍に強調', 'enter': 'none'},
    {'type': 'label', 'text': '渋谷駅', 'at': STATION, 'dot': True},
]
overlays += drawn({'山手線'}, '#9acd32', CO['jr'], CO['jr'] + 1.5)
overlays += drawn({'山手貨物線', 'JR埼京線'}, '#00ac9a', CO['jr'] + 0.3, CO['jr'] + 1.8)
overlays += drawn({'東急東横線'}, '#da0442', CO['tokyu'], CO['tokyu'] + 1.5)   # the opening's colour for 東横線
overlays += drawn({'東急田園都市線'}, DENTO, CO['tokyu'] + 0.3, CO['tokyu'] + 1.8)
overlays += drawn({'東京メトロ銀座線'}, GINZA, CO['metro'], CO['metro'] + 1.5)
overlays += drawn({'東京メトロ副都心線'}, FUKUTOSHIN, CO['metro'] + 0.3, CO['metro'] + 1.8)
overlays += drawn({'京王電鉄井の頭線'}, KEIO, CO['keio'], CO['keio'] + 1.5)
# 半蔵門線 waits for the plan that changed
overlays += drawn({'東京メトロ半蔵門線'}, HANZOMON, S[10] + 1.0, S[10] + 3.5)
overlays += [
    {'type': 'label', 'screen': [150, 150], 'style': 'tag', 'color': JR, 'text': 'JR東日本', 'show': win(CO['jr'], S[6])},
    {'type': 'label', 'screen': [150, 210], 'style': 'tag', 'color': TOKYU, 'text': '東急', 'show': win(CO['tokyu'], S[6])},
    {'type': 'label', 'screen': [150, 270], 'style': 'tag', 'color': METRO, 'text': '東京メトロ', 'show': win(CO['metro'], S[6])},
    {'type': 'label', 'screen': [150, 330], 'style': 'tag', 'color': '#ffffff', 'text': '京王', 'show': win(CO['keio'], S[6])},
    {'type': 'counter', 'screen': [70, 400], 'caption': '乗り入れる鉄道会社', 'value': 4, 'unit': '社',
     'show': win(E[1] - 0.6, S[3])},
    {'type': 'label', 'text': 'JR山手線', 'style': 'tag', 'color': '#9acd32', 'at': [139.7020, 35.6630], 'show': win(S[3] + 0.5, S[6])},
    {'type': 'label', 'text': '東京メトロ銀座線', 'style': 'tag', 'color': GINZA, 'at': [139.7090, 35.6630],
     'show': win(S[4] + 0.5, S[6])},
    {'type': 'label', 'text': '京王井の頭線', 'style': 'tag', 'color': KEIO, 'at': [139.6930, 35.6572], 'show': win(S[5] + 0.3, S[6])},
    {'type': 'label', 'text': '東急田園都市線', 'style': 'tag', 'color': DENTO, 'at': [139.6988, 35.6567],
     'show': win(S[7] + 1.0, DURATION)},
    {'type': 'label', 'text': '東京メトロ銀座線', 'style': 'tag', 'color': GINZA, 'at': [139.7090, 35.6630],
     'show': win(S[7] + 3.0, DURATION)},
    {'type': 'label', 'text': 'はじめの計画', 'style': 'tag', 'color': DENTO, 'at': [139.7020, 35.6585], 'offset': [0, -70],
     'show': win(S[7] + 3.5, S[9] + 1.0)},
    {'type': 'quote', 'source': '東急100年史', 'screen': [70, 150], 'width': 820,
     'text': '銀座線は戦前に建設された、トンネル断面や車両が小さな地下鉄であることから、輸送力の増強には限界があり',
     'show': win(S[8], E[8] + 0.8)},
    {'type': 'label', 'text': '東京メトロ半蔵門線', 'style': 'tag', 'color': HANZOMON, 'at': [139.7110, 35.6650],
     'offset': [0, 50], 'show': win(S[10] + 2.5, DURATION)},
    {'type': 'label', 'text': '地下3階でつながる', 'style': 'tag', 'color': HANZOMON, 'at': STATION, 'offset': [0, 80],
     'show': win(S[11] + 2.0, DURATION)},
]
overlays += dotted([DENTO_END, STATION, GINZA_STATION], DENTO, S[7] + 2.0, S[7] + 4.0, S[9] + 1.0)

CREDITS = {r['file']: r['credit'] for r in json.loads((here.parent / 'research/photos.json').read_text())}


def photo(src, caption, a, b):
    return {'type': 'panel', 'src': f'assets/photos/{src}', 'fullscreen': True, 'caption': caption, 'credit': CREDITS[src],
            'show': win(a, b)}


overlays += [
    photo('Terminus_of_Inokashira_line_in_Shibuya_2.jpg', '京王井の頭線の渋谷駅 (いまは渋谷マークシティの2階)', S[5] + 0.8, E[5] + 1.6),
    photo('渋谷駅上空のひばり号.png', '昭和27年の渋谷駅前 (路面電車、バス、百貨店の空中ケーブル)', S[6], E[6] + 0.6),
]

VALLEY = {'center': [139.7015, 35.6585], 'zoom': 15.45, 'pitch': 60, 'bearing': 0}
keys = [
    {'t': at(0), 'center': [139.7016, 35.6582], 'zoom': 16.6, 'pitch': 66, 'bearing': -8},
    {'t': at(S[1]), **VALLEY, 'bearing': -6},
    {'t': at(S[3]), **VALLEY, 'bearing': 2},
    {'t': at(S[7]), **VALLEY, 'bearing': 6},
    {'t': at(S[7] + 2.0), 'center': [139.7020, 35.6584], 'zoom': 16.8, 'pitch': 62, 'bearing': 10},
    {'t': at(S[11]), 'center': [139.7020, 35.6584], 'zoom': 16.7, 'pitch': 62, 'bearing': 14},
    {'t': at(DURATION), **VALLEY, 'bearing': 18},
]

shot = {
    'width': 1920, 'height': 1080, 'fps': 30,
    'base': 'seamlessphoto', 'world': False, 'dem': 'gsi5a', 'exaggeration': 3, 'hillshade': 0.6,
    'colorRelief': {'stops': [[12, '#1b3a6b'], [20, '#2f7f9e'], [28, '#9fc7a0'], [36, '#e8d48a'], [44, '#c9773c']],
                    'opacity': 1},
    'plateauBuildings': {'manifest': 'out/plateau/manifest.json', 'heightOffset': -39, 'workers': 3, 'opacity': 0.1,
                         'outline': {'color': '#ffffff', 'opacity': 0.25}},
    'creditBar': True, 'subtitles': False,
    'credits': ['建物：国土交通省 PLATEAU (3D都市モデル) を加工', '鉄道の線はOpenStreetMap (地下の区間を含む)。点線は計画を示す模式図'],
    'voices': {'n': {'speaker': voice_times.SPEAKER, 'name': voice_times.NAME, 'speed': voice_times.SPEED, 'color': '#ffffff'}},
    'tts': {'url': voice_times.URL, 'padStart': 0.3, 'pause': 0.25, 'padEnd': 0.4, 'wrap': 24},
    'shots': [{'duration': DURATION, 'keys': keys, 'lines': lines, 'overlays': overlays}],
}
(here / 'shots/ch3-v1.json').write_text(json.dumps(shot, ensure_ascii=False, indent=1))
print(f'{DURATION} s;', ', '.join(f'{a:.1f}' for a in S), f'; {len(overlays)} overlays')
