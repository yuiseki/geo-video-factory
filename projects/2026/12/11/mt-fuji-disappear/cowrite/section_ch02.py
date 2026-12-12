"""Chapter 2 (script v0.7): why Fuji, 100 km away, can be seen from Tokyo. One shot file and its voice track.

    python cowrite/ch02_profile.py           # the profile frames and the direction sketch (work/ch02-profile/)
    python cowrite/section_ch02.py [name]    # shots/<name>.json and out/<name>/<name>_voice.wav (default ch02)

Made like section_ch01.py: each cut names its narration fragments (work/narration-v0.7) and lasts as long as they do.
The chapter's highlight, the cross-section whose ground bends with the earth until only Fuji's head stays above
Tanzawa, is a run of pre-drawn frames (ch02_profile.py) shown as fullscreen panels one after another: each new frame
fades in over 0.2 s on top of the previous one, which fades out underneath, so the bend moves without changing the
renderer. The map cuts only place Nippori, Tanzawa and Fuji.

Colours: yellow (#ffd84a) is the line along which Fuji is really seen (the sightline in the profile, the true
direction in the sketch); light blue (#6fb7ff) is the direction measured on the flat map; orange is the counter style.
"""
import importlib.util
import json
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

CARD = 0.72
IRA = 'イラスト：いらすとや'
COMMONS = {c['file']: c['credit_text'] for c in json.loads((P / 'cowrite/credits-commons.json').read_text())}
PROF = 'work/ch02-profile'
YELLOW = '#ffd84a'
MAPBLUE = '#6fb7ff'

NIPPORI = [139.767368, 35.729886]
FUJI = [138.727363, 35.360626]
TANZAWA = [139.135, 35.507]        # the highest point on the Nippori-Fuji line (ch02_profile.py, 1390 m at 62 km)

OVER = {'center': [139.25, 35.55], 'zoom': 9.0, 'pitch': 0, 'bearing': 0}
OVER2 = {'center': [139.25, 35.55], 'zoom': 9.15, 'pitch': 20, 'bearing': 0}
BEHIND0 = {'center': [139.50, 35.64], 'zoom': 9.2, 'pitch': 58, 'bearing': 247}
BEHIND1 = {'center': [139.40, 35.60], 'zoom': 9.4, 'pitch': 62, 'bearing': 247}
TANZ0 = {'center': [139.20, 35.53], 'zoom': 10.2, 'pitch': 72, 'bearing': 247}
TANZ1 = {'center': [139.13, 35.50], 'zoom': 10.5, 'pitch': 74, 'bearing': 250}


def tag(xy, text, show=None, color=None):
    o = {'type': 'label', 'screen': list(xy), 'text': text, 'style': 'tag', 'fade': 0.15}
    if show:
        o['show'] = show
    if color:
        o['color'] = color
    return o


def place(at, text, offset=(0, -80), show=None, color=None):
    o = {'type': 'label', 'at': at, 'text': text, 'style': 'tag', 'offset': list(offset), 'leader': True, 'dot': True,
         'fade': 0.15}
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
    o = {'type': 'sticker', 'src': f'assets/irasutoya/{name}.png', 'screen': list(xy), 'width': width, 'credit': IRA, 'fade': 0.15}
    if show:
        o['show'] = show
    return o


def edge_fuji(x, y=75, show=None, side='top'):
    """A small Fuji at the screen edge in the direction of the real one (owner, 2026-12-12: when the direction of
    Fuji matters, show it at the edge). x, y: the centre of the mark in the 1920x1080 design."""
    ty = y + 85 if side == 'top' else y - 85
    return [sticker('fujisan', (x, y), 120, show=show), tag((x, ty), '富士山', show=show)]


def panel(src, caption, credit, show=None, full=True, xy=None, width=None, motion='in'):
    o = {'type': 'panel', 'src': src, 'motion': motion}
    if caption:
        o['caption'] = caption
    if credit:
        o['credit'] = credit
    if full:
        o['fullscreen'] = True
    else:
        o['screen'] = list(xy)
        o['width'] = width
    if show:
        o['show'] = show
    return o


def commons(name, caption, **kw):
    src = f'assets/commons/{name}'
    return panel(src, caption, COMMONS[src], **kw)


def frames(names, a, b, dur, first_at=0.0):
    """Fullscreen panels that replace each other: the first from first_at, the others spread over [a, b] of the cut.
    Each stays 0.45 s past the next one's start, so the next fades in over it and it fades out underneath."""
    n = len(names)
    starts = [first_at] + [a + (b - a) * i / max(1, n - 2) for i in range(n - 1)] if n > 1 else [first_at]
    hold = 0.45 / dur
    out = []
    for i, nm in enumerate(names):
        end = 1 if i == n - 1 else min(1, starts[i + 1] + hold)
        out.append(panel(f'{PROF}/{nm}.png', None, None, show=[round(starts[i], 4), round(end, 4)], motion='still'))
    return out


def line(coords, color, draw=None, width=7):
    o = {'type': 'line', 'coords': coords, 'color': color, 'width': width, 'fade': 0}
    if draw:
        o['draw'] = draw
    return o


TELE_CREDIT = '計算図: 地理院タイル (標高、空中写真)、地球の丸みと大気の屈折で補正、建物は描いていない'
BEND = [f'bend_{i:02d}' for i in range(25)]
LIFT = [f'lift_{i:02d}' for i in range(17)]

cuts = [
    {'frags': ['028'], 'chapter_start': True, 'from': OVER, 'to': OVER2,
     'overlays': [{'type': 'chapter', 'text': '百キロメートル先の富士山が見える不思議', 'show': [0, 0.4]},
                  line([NIPPORI, FUJI], '#ffffff', draw=[0.45, 0.8]),
                  place(NIPPORI, '日暮里', show=[0.42, 1]),
                  place(FUJI, '富士山', show=[0.75, 1]),
                  counter((70, 140), 100, 'km', caption='日暮里から富士山まで', prefix='約', show=[0.5, 1], count=[0.5, 0.85])]},
    {'frags': ['029'], 'from': BEHIND0, 'to': BEHIND1,
     'overlays': [place(NIPPORI, '日暮里'), *edge_fuji(954, 75),
                  tag((1340, 420), '東京から富士山が見えるのは、当たり前？', show=[0.2, 1])]},
    {'frags': ['030'], 'from': TANZ0, 'to': TANZ1,
     'overlays': [place(TANZAWA, '丹沢の山々', offset=(0, -110)), place(FUJI, '富士山'),
                  tag((240, 140), '1 つ目の壁: 丹沢', show=[0.05, 1]),
                  commons('TanzawaMountainsAndLakeMiyagase.jpg', '丹沢の山並み', show=[0.4, 1])]},
    {'frags': ['031'], 'from': OVER, 'to': OVER,
     'overlays': [panel(f'{PROF}/flat.png', None, None, show=[0, 0.5], motion='still'),
                  panel(f'{PROF}/tele-dem.png', '日暮里富士見坂の上から、建物が無いとしたときの眺め', TELE_CREDIT,
                        show=[0.46, 1], motion='in'),
                  tag((1350, 300), '丹沢の稜線の上に、富士山の頭だけ', show=[0.6, 1])]},
    {'frags': ['032'], 'from': OVER, 'to': OVER, 'overlays': []},           # the bend: filled below
    {'frags': ['033'], 'from': OVER, 'to': OVER,
     'overlays': [panel(f'{PROF}/bent_arrow.png', None, None, motion='still'),
                  counter((150, 230), 700, 'm', caption='地球の丸みで、富士山が低く見える', prefix='約', show=[0.15, 1],
                          count=[0.15, 0.6]),
                  {'type': 'note', 'text': '地球の丸みで約 830 m 沈み、大気の屈折で約 110 m 戻る (計算、k=0.13)', 'show': [0.3, 1]}]},
    {'frags': ['034'], 'from': OVER, 'to': OVER, 'overlays': []},           # the made-up higher Tanzawa: filled below
    {'frags': ['035'], 'from': OVER2, 'to': OVER, 'tint': CARD,
     'overlays': [sticker('question_mark', (960, 600), 260), tag((960, 260), 'もう一つの不思議', show=[0.1, 1])]},
    {'frags': ['036'], 'from': OVER, 'to': OVER,
     'overlays': [line([NIPPORI, FUJI], MAPBLUE, draw=[0.3, 0.75], width=8),
                  place(NIPPORI, '日暮里'), place(FUJI, '富士山', offset=(0, -150)),
                  sticker('fujisan', (360, 545), 110),
                  sticker('smartphone_map', (1660, 760), 320),
                  tag((960, 140), '地図アプリで、日暮里から富士山への方角を測る', show=[0.1, 1], color=MAPBLUE)]},
    {'frags': ['037'], 'from': OVER, 'to': OVER2, 'tint': CARD,
     'overlays': [panel(f'{PROF}/direction.png', None, None, show=[0, 0.6], motion='still'),
                  sticker('earth', (560, 620), 380, show=[0.6, 1]),
                  sticker('smartphone_map', (1330, 620), 330, show=[0.66, 1]),
                  tag((960, 260), '平らな地図は、丸い地球を引き伸ばして描いている', show=[0.64, 1])]},
    {'frags': ['038'], 'from': OVER2, 'to': OVER2, 'tint': CARD,
     'overlays': [commons('Sunset_Mt.Fuji_from_Tokyo_Japan.jpg', '東京から見た夕方の富士山'),
                  tag((960, 200), '地形と地球の、ぎりぎりの奇跡', show=[0.2, 1])]},
]

# ---- times of each cut
for c in cuts:
    c['duration'] = sb.cut_seconds(c)
TOTAL = sum(c['duration'] for c in cuts)
by = {c['frags'][0]: c for c in cuts}

# the bend: flat first, then the ground bends over 25 frames ("遠くのものほど、下に沈んで見えます")
c = by['032']
c['overlays'] = frames(['flat'] + BEND[1:], 0.35, 0.95, c['duration']) + [
    tag((1500, 210), '2 つ目の壁: 地球の丸み', show=[0.05, 1])]
# the made-up higher Tanzawa
c = by['034']
c['overlays'] = frames(LIFT, 0.2, 0.85, c['duration']) + [
    tag((1500, 210), 'もしもの話', show=[0.1, 1])]

spec = {
    'width': 1920, 'height': 1080, 'fps': 30,
    'base': 'seamlessphoto', 'dem': 'gsi', 'exaggeration': 1.6, 'hillshade': 0.3,
    'creditBar': True,
    'credits': ['声: VOICEVOX:雀松朱司'],
    'shots': [],
}
for c in cuts:
    s = {'duration': c['duration'], 'from': c['from'], 'to': c['to'], 'overlays': c['overlays']}
    if 'tint' in c:
        s['tint'] = c['tint']
    spec['shots'].append(s)

if __name__ == '__main__':
    import subprocess
    name = sys.argv[1] if len(sys.argv) > 1 else 'ch02'
    (P / 'shots' / f'{name}.json').write_text(json.dumps(spec, ensure_ascii=False, indent=1))
    out = P / 'out' / name
    out.mkdir(parents=True, exist_ok=True)
    lst = out / 'voice_concat.txt'
    lst.write_text(''.join(f"file '{p}'\n" for c in cuts for p in sb.audio_parts(c)))
    wav = out / f'{name}_voice.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(lst), '-c', 'copy', str(wav)], check=True)
    print(P / 'shots' / f'{name}.json', wav, round(TOTAL, 2), 's')
