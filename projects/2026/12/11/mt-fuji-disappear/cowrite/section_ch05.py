"""Chapter 5 (script v0.7): why Tokyo has so many Fujimi-zaka: the lie of the land. One shot file and its voice track.

    python cowrite/section_ch05.py [name]    # shots/<name>.json and out/<name>/<name>_voice.wav (default ch05)

Made like section_ch01.py: each cut names its narration fragments (work/narration-v0.7) and lasts as long as they do.
The star is the 3D terrain of Tokyo from the GSI elevation, heights exaggerated (said on screen): the Musashino upland
in the west, the river lowland in the east, then the edge of the upland at Nippori, where the slope runs down into the
lowland and the line to Fuji (yellow, the sightline colour of chapter 2) opens to the west. Then the two names:
Chiyoda's Fujimi by Kudan-zaka and Nerima's Fujimidai. The terrain cuts use the GSI elevation colours (relief) so the
upland and the lowland read apart; the place cuts switch back to the aerial photo with a base overlay.

The terrain-only telephoto from the top of Nippori Fujimi-zaka (work/ch02-profile/tele-dem.png, made by
ch02_profile.py) shows what "the west sky opens, and Fuji is beyond it" looks like.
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
YELLOW = '#ffd84a'
COMMONS = {c['file']: c['credit_text'] for c in json.loads((P / 'cowrite/credits-commons.json').read_text())}
YANESEN = '日暮里富士見坂を守る会「富士見坂通信」(fujimizaka.yanesen.org) より引用'
TELE_CREDIT = '計算図: 地理院タイル (標高、空中写真)、地球の丸みと大気の屈折で補正、建物は描いていない'

FUJI = [138.727363, 35.360626]
NIPPORI_SLOPE = [139.76723, 35.72984]
MUSASHINO = [139.60, 35.715]
LOWLAND = [139.84, 35.725]
KUDAN = [139.7488, 35.6957]          # Kudan-zaka (approximate)
FUJIMI_CHIYODA = [139.7445, 35.6990]  # Fujimi, Chiyoda (approximate)
FUJIMIDAI = [139.6296, 35.7358]       # Fujimidai station, Seibu Ikebukuro line (approximate)


def toward(a, b, f):
    return [a[0] + (b[0] - a[0]) * f, a[1] + (b[1] - a[1]) * f]


# ---- cameras (looking west-north-west over the 23 wards: the upland rises toward the back)
WIDE0 = {'center': [139.74, 35.70], 'zoom': 10.35, 'pitch': 58, 'bearing': 285}
WIDE1 = {'center': [139.72, 35.70], 'zoom': 10.5, 'pitch': 62, 'bearing': 275}
WIDE2 = {'center': [139.70, 35.71], 'zoom': 10.55, 'pitch': 64, 'bearing': 265}
EDGE0 = {'center': [139.772, 35.727], 'zoom': 13.6, 'pitch': 66, 'bearing': 255}
EDGE1 = {'center': [139.768, 35.729], 'zoom': 14.0, 'pitch': 70, 'bearing': 250}
WEST0 = {'center': [139.74, 35.715], 'zoom': 11.6, 'pitch': 74, 'bearing': 247}
WEST1 = {'center': [139.70, 35.70], 'zoom': 11.0, 'pitch': 76, 'bearing': 247}
KUDANV = {'center': [139.752, 35.697], 'zoom': 14.2, 'pitch': 62, 'bearing': 255}
KUDANV1 = {'center': [139.749, 35.697], 'zoom': 14.5, 'pitch': 64, 'bearing': 250}
NERIMA0 = {'center': [139.68, 35.73], 'zoom': 12.2, 'pitch': 55, 'bearing': 270}
NERIMA1 = {'center': [139.64, 35.735], 'zoom': 13.4, 'pitch': 60, 'bearing': 255}
NERIMA2 = {'center': [139.625, 35.733], 'zoom': 12.6, 'pitch': 72, 'bearing': 247}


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
    o = {'type': 'panel', 'src': src, 'caption': caption, 'credit': credit, 'motion': motion}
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


NOTE = {'type': 'note', 'text': '地形は地理院タイルの標高による。高さは強調している'}
PHOTO = {'type': 'base', 'layer': 'seamlessphoto', 'fade': 0}   # the aerial photo instead of the elevation colours

cuts = [
    {'frags': ['102'], 'chapter_start': True, 'from': WIDE0, 'to': WIDE1,
     'overlays': [{'type': 'chapter', 'text': 'なぜ、東京には富士見坂が多いのか', 'show': [0, 0.6]},
                  dict(NOTE, show=[0.6, 1])]},
    {'frags': ['103'], 'from': WIDE1, 'to': WIDE2,
     'overlays': [NOTE,
                  place(MUSASHINO, '武蔵野台地 (高い土地)', offset=(0, -120), show=[0.05, 1]),
                  place(LOWLAND, '川が運んだ土の、低い土地', offset=(0, -90), show=[0.5, 1])]},
    {'frags': ['104'], 'from': EDGE0, 'to': EDGE1,
     'overlays': [NOTE,
                  place([139.7650, 35.7275], '台地', offset=(-300, -40)),
                  place([139.7735, 35.7300], '低地', offset=(120, 40)),
                  place(NIPPORI_SLOPE, '台地の縁の坂 (日暮里富士見坂)', offset=(160, -170), show=[0.35, 1]),
                  *edge_fuji(860, 75, show=[0.35, 1])]},
    {'frags': ['105'], 'from': WEST0, 'to': WEST1,
     'overlays': [NOTE,
                  {'type': 'line', 'coords': [NIPPORI_SLOPE, toward(NIPPORI_SLOPE, FUJI, 0.5)], 'color': YELLOW, 'width': 7,
                   'draw': [0.0, 0.45], 'fade': 0},
                  tag((520, 330), '台地の縁に立つと、西の空が開ける', show=[0.05, 1]),
                  *edge_fuji(930, 75, show=[0.2, 1]),
                  panel('work/ch02-profile/tele-dem.png', 'その先に、富士山 (日暮里富士見坂の上、建物が無いとしたとき)',
                        TELE_CREDIT, full=False, xy=(1020, 330), width=860, show=[0.45, 1])]},
    {'frags': ['106'], 'from': WEST1, 'to': WEST1, 'tint': CARD,
     'overlays': [panel('assets/quote/fujimizaka-yanesen/x-slope-1990-01-01.jpg', '日暮里富士見坂から見た富士山 (1990 年 1 月 1 日)',
                        f'写真：石川正さん撮影、{YANESEN}'),
                  tag((960, 180), '坂の上から富士山が見えれば、富士見坂', show=[0.15, 1])]},
    {'frags': ['107'], 'from': KUDANV, 'to': KUDANV1,
     'overlays': [PHOTO, place(KUDAN, '九段坂', offset=(60, -90)),
                  place(FUJIMI_CHIYODA, '千代田区 富士見', offset=(-40, -130), show=[0.25, 1]),
                  commons('三番町通りより不二を望む図.jpg', '三番町通りから富士山を望む (1898 年)', show=[0.33, 1]),
                  tag((960, 960), '町の名前は、九段坂の上から富士山が見えたことから (千代田区の説明)', show=[0.45, 1])]},
    {'frags': ['108'], 'from': NERIMA0, 'to': NERIMA0, 'tint': CARD,
     'overlays': [PHOTO, sticker('edo_man', (700, 620), 360), sticker('buildings', (1250, 640), 420, show=[0.4, 1]),
                  tag((960, 220), '富士山の名前を付けたのは、江戸の人々だけではない', show=[0.1, 1])]},
    {'frags': ['109'], 'from': NERIMA0, 'to': NERIMA1,
     'overlays': [PHOTO, place(FUJIMIDAI, '練馬区 富士見台', offset=(0, -110)),
                  commons('Seibu-railway-Fujimidai-station-platform.jpg', '西武池袋線 富士見台駅', show=[0.3, 1]),
                  counter((70, 180), '昭和10年代', '', caption='新しい住宅地の名前に', show=[0.05, 1]),
                  counter((70, 430), '1939', '年', caption='駅の名前に', show=[0.45, 1]),
                  counter((70, 680), '1964', '年', caption='町の名前に', show=[0.72, 1])]},
    {'frags': ['110'], 'from': NERIMA1, 'to': NERIMA2,
     'overlays': [PHOTO, place(FUJIMIDAI, '練馬区 富士見台', offset=(0, -110)),
                  {'type': 'line', 'coords': [FUJIMIDAI, toward(FUJIMIDAI, FUJI, 0.35)], 'color': YELLOW, 'width': 7,
                   'draw': [0.1, 0.6], 'fade': 0},
                  *edge_fuji(870, 75, show=[0.3, 1]),
                  tag((960, 900), '富士山が見えることは、新しい町の魅力だった', show=[0.25, 1])]},
]
for c in cuts:
    c['duration'] = sb.cut_seconds(c)
TOTAL = sum(c['duration'] for c in cuts)

spec = {
    'width': 1920, 'height': 1080, 'fps': 30,
    'base': 'relief', 'dem': 'gsi', 'exaggeration': 6.0, 'hillshade': 0.5,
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
    name = sys.argv[1] if len(sys.argv) > 1 else 'ch05'
    (P / 'shots' / f'{name}.json').write_text(json.dumps(spec, ensure_ascii=False, indent=1))
    out = P / 'out' / name
    out.mkdir(parents=True, exist_ok=True)
    lst = out / 'voice_concat.txt'
    lst.write_text(''.join(f"file '{p}'\n" for c in cuts for p in sb.audio_parts(c)))
    wav = out / f'{name}_voice.wav'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(lst), '-c', 'copy', str(wav)], check=True)
    print(P / 'shots' / f'{name}.json', wav, round(TOTAL, 2), 's')
